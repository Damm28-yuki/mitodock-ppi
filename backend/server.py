"""
MitoDock-PPI Backend REST API & Static Web Server.
"""

import os
import sys
import json
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BACKEND_DIR, "..", "frontend"))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from literature_knowledge import get_thresholds, get_mito_core_panel, CURATED_PROTEINS
from bio_apis import (
    ORGANISMS,
    search_uniprot_genes,
    fetch_uniprot_protein,
    fetch_alphafold_db_metadata,
    fetch_alphafold_pdb_text,
    fetch_quickgo_annotations,
    fetch_compartments_jensenlab,
    fetch_mitocarta_3,
    fetch_string_network,
)
from localization_ml import (
    run_targetp_2,
    run_deeploc_2_1,
    run_deepmito,
    classify_mitochondrial_status,
)
from docking_analyzer import (
    CONDITIONS,
    generate_physics_guided_complex_pdb,
    dock_real_alphafold_structures,
    compare_normal_vs_condition,
    export_alphafold3_json,
)
from network_topology import compute_network_topology, CORE_GENES
from literature_miner import (
    fetch_rcsb_pdb_structures,
    fetch_europepmc_literature,
    fetch_reactome_pathways,
    fetch_interpro_domains,
    fetch_hpa_subcellular,
    synthesize_scientific_conclusion,
)


def _analyze_single_protein(g: str, taxid: str, edges: list) -> tuple:
    """Fetch all live databases & predictors for one protein concurrently."""
    up = fetch_uniprot_protein(g, taxid=taxid)
    gene_key = up["gene"].upper() if up.get("gene") else g
    uid = up["uniprot_id"]

    with ThreadPoolExecutor(max_workers=8) as ex:
        f_af = ex.submit(fetch_alphafold_db_metadata, uid)
        f_qgo = ex.submit(fetch_quickgo_annotations, uid, up)
        f_comp = ex.submit(fetch_compartments_jensenlab, gene_key, up)
        f_pdb = ex.submit(fetch_rcsb_pdb_structures, uid, gene_key, 4)
        f_lit = ex.submit(fetch_europepmc_literature, gene_key, up.get("name", ""), 5, up.get("function_text", ""))
        f_reac = ex.submit(fetch_reactome_pathways, uid, 6)
        f_ipr = ex.submit(fetch_interpro_domains, uid, 6)
        f_hpa = ex.submit(fetch_hpa_subcellular, gene_key)

        afdb = f_af.result()
        qgo = f_qgo.result()
        comp = f_comp.result()
        pdb_structs = f_pdb.result()
        literature = f_lit.result()
        reactome = f_reac.result()
        interpro = f_ipr.result()
        hpa = f_hpa.result()

    mc = fetch_mitocarta_3(gene_key, up)
    tp = run_targetp_2(up)
    dl = run_deeploc_2_1(up, tp, comp, qgo)
    dm = run_deepmito(up, tp, mc, qgo)

    core_links = []
    for e in edges:
        if e["source"] == gene_key and e["target"] in CORE_GENES:
            core_links.append({"partner": e["target"], **e})
        elif e["target"] == gene_key and e["source"] in CORE_GENES:
            core_links.append({"partner": e["source"], **e})
    core_links.sort(key=lambda x: -x["combined_score"])

    classification = classify_mitochondrial_status(
        gene_key, up, mc, comp, qgo, tp, dl, dm, core_interactions=core_links
    )
    conclusion = synthesize_scientific_conclusion(
        gene_key, up, classification, dl, tp, dm, comp, qgo, mc, core_links, literature, pdb_structs
    )
    verdict_map = {
        "canonical": "MitoProtein (Canonical Mitochondrial Protein)",
        "non_canonical": "Non-Canonical Mito Protein",
        "non_mito": "Non-Mito Protein",
    }
    conclusion["verdict_short"] = verdict_map.get(classification["badge"], classification["category"])
    conclusion["validation_sources_count"] = sum([
        1 if up.get("source") == "uniprot_live" else 0,
        1 if afdb.get("available") else 0,
        1 if len(pdb_structs) > 0 else 0,
        1 if len(literature.get("papers", [])) > 0 else 0,
        1 if len(reactome) > 0 else 0,
        1 if len(interpro) > 0 else 0,
        1 if hpa.get("available") else 0,
        1 if len(qgo.get("all_cc", [])) > 0 else 0,
        1,  # MitoCarta 3.0 + COMPARTMENTS + Predictors
    ])

    pdata = {
        "query": g,
        "uniprot": {k: v for k, v in up.items() if k != "sequence"} | {"sequence_preview": up["sequence"][:90], "sequence": up["sequence"]},
        "alphafold_db": afdb,
        "pdb_structures": pdb_structs,
        "reactome": reactome,
        "interpro": interpro,
        "hpa": hpa,
        "literature": literature,
        "mitocarta3": mc,
        "compartments": comp,
        "quickgo": qgo,
        "targetp_2_0": tp,
        "deeploc_2_1": dl,
        "deepmito": dm,
        "core_mito_interactions": core_links,
        "classification": classification,
        "conclusion": conclusion,
    }
    return gene_key, up, afdb, pdata


def run_full_pipeline(payload: dict) -> dict:
    t0 = time.time()
    raw_genes = payload.get("genes", [])
    if isinstance(raw_genes, str):
        raw_genes = [g.strip() for g in raw_genes.replace("\n", ",").replace(";", ",").split(",") if g.strip()]
    genes = []
    seen = set()
    for g in raw_genes:
        gu = g.strip().upper()
        if gu and gu not in seen:
            seen.add(gu)
            genes.append(gu)
    if not genes:
        genes = ["HK2", "STAT3", "TP53", "AKT1", "GSK3B"]

    taxid = str(payload.get("taxid", "9606"))
    if taxid not in ORGANISMS:
        taxid = "9606"
    required_score = int(payload.get("string_score", 400))
    condition_id = payload.get("condition_id", "diabetes_hyperglycemia")

    # 1. Fetch STRING network first (fast single call), then fan out all proteins concurrently
    string_net = fetch_string_network(genes, taxid=taxid, required_score=required_score)
    edges = string_net["edges"]

    # 2. Analyze all input proteins concurrently
    proteins = {}
    up_cache = {}
    af_cache = {}
    nodes_meta = {}

    with ThreadPoolExecutor(max_workers=min(6, max(1, len(genes)))) as ex:
        results = list(ex.map(lambda g: _analyze_single_protein(g, taxid, edges), genes))

    for gene_key, up, afdb, pdata in results:
        proteins[gene_key] = pdata
        up_cache[gene_key] = up
        af_cache[gene_key] = afdb
        nodes_meta[gene_key] = {
            "is_input": True,
            "badge": pdata["classification"]["badge"],
            "category": pdata["classification"]["category"],
        }

    # Add core panel metadata to graph nodes
    for core in get_mito_core_panel():
        cg = core["gene"]
        if cg not in nodes_meta:
            nodes_meta[cg] = {
                "is_input": False,
                "badge": "canonical",
                "category": f"Core Mito ({core['compartment']})",
            }

    # 3. Graph Topological Network
    topology = compute_network_topology(nodes_meta, edges)

    # 4. Suggest & auto-dock top PPI pairs concurrently (reusing cached UniProt/AFDB)
    suggested_pairs = []
    seen_pairs = set()
    for g, pdata in proteins.items():
        for link in pdata["core_mito_interactions"][:2]:
            pair_key = (g, link["partner"])
            if pair_key not in seen_pairs:
                seen_pairs.add(pair_key)
                suggested_pairs.append({
                    "protein_a": g,
                    "protein_b": link["partner"],
                    "string_score": link["combined_score"],
                })
    suggested_pairs.sort(key=lambda x: -x["string_score"])

    if not suggested_pairs and proteins:
        first_g = next(iter(proteins.keys()))
        suggested_pairs.append({"protein_a": first_g, "protein_b": "VDAC1", "string_score": 0.45})

    top_pairs = suggested_pairs[:3]
    partners_needed = {p["protein_b"] for p in top_pairs if p["protein_b"] not in up_cache}
    if partners_needed:
        with ThreadPoolExecutor(max_workers=min(4, len(partners_needed))) as ex:
            def _fetch_partner(pg):
                up_p = fetch_uniprot_protein(pg, taxid=taxid)
                af_p = fetch_alphafold_db_metadata(up_p["uniprot_id"])
                return pg, up_p, af_p
            for pg, up_p, af_p in ex.map(_fetch_partner, partners_needed):
                up_cache[pg] = up_p
                af_cache[pg] = af_p

    auto_dockings = []
    for pair in top_pairs:
        auto_dockings.append(
            run_pair_docking({
                "protein_a": pair["protein_a"],
                "protein_b": pair["protein_b"],
                "taxid": taxid,
                "condition_id": condition_id,
                "string_score": pair["string_score"],
                "_up_a": up_cache.get(pair["protein_a"]),
                "_up_b": up_cache.get(pair["protein_b"]),
                "_af_a": af_cache.get(pair["protein_a"]),
                "_af_b": af_cache.get(pair["protein_b"]),
            })
        )

    default_docking = auto_dockings[0] if auto_dockings else None

    return {
        "organism": ORGANISMS[taxid],
        "taxid": taxid,
        "condition_id": condition_id,
        "elapsed_sec": round(time.time() - t0, 2),
        "string_source": string_net["source"],
        "proteins": list(proteins.values()),
        "topology": topology,
        "suggested_pairs": suggested_pairs[:16],
        "auto_dockings": auto_dockings,
        "default_docking": default_docking,
    }


def run_pair_docking(payload: dict) -> dict:
    pa_name = (payload.get("protein_a") or "HK2").strip()
    pb_name = (payload.get("protein_b") or "VDAC1").strip()
    taxid = str(payload.get("taxid", "9606"))
    condition_id = payload.get("condition_id", "diabetes_hyperglycemia")
    uploaded_pdb = payload.get("uploaded_pdb")
    string_score = float(payload.get("string_score", 0.85))

    up_a = payload.get("_up_a") or fetch_uniprot_protein(pa_name, taxid=taxid)
    up_b = payload.get("_up_b") or fetch_uniprot_protein(pb_name, taxid=taxid)
    af_a = payload.get("_af_a") or fetch_alphafold_db_metadata(up_a["uniprot_id"])
    af_b = payload.get("_af_b") or fetch_alphafold_db_metadata(up_b["uniprot_id"])

    if uploaded_pdb and len(uploaded_pdb.strip()) > 100:
        pdb_text = uploaded_pdb
        est_iptm = payload.get("iptm")
        est_pae = payload.get("pae")
        src_label = "Uploaded AlphaFold-Multimer / AF3 Complex Structure"
    else:
        # Fetch REAL AlphaFold DB 3D PDB structures for Protein A and Protein B concurrently!
        with ThreadPoolExecutor(max_workers=2) as ex:
            f_pa = ex.submit(fetch_alphafold_pdb_text, up_a["uniprot_id"], af_a)
            f_pb = ex.submit(fetch_alphafold_pdb_text, up_b["uniprot_id"], af_b)
            real_pdb_a = f_pa.result()
            real_pdb_b = f_pb.result()

        if real_pdb_a and real_pdb_b:
            pdb_text, est_iptm, est_pae = dock_real_alphafold_structures(
                real_pdb_a, real_pdb_b, up_a["gene"], up_b["gene"], string_score=string_score
            )
            src_label = f"Real AlphaFold DB 3D Structures Docked ({up_a['uniprot_id']} × {up_b['uniprot_id']})"
        else:
            pdb_text, est_iptm, est_pae = generate_physics_guided_complex_pdb(
                up_a, up_b, string_score=string_score, afdb_a=af_a, afdb_b=af_b
            )
            src_label = "AlphaFold-DB Monomer + Physics/Motif Guided Complex Model (Offline Fallback)"

    result = compare_normal_vs_condition(
        pdb_text=pdb_text,
        protein_a_name=up_a["gene"],
        protein_b_name=up_b["gene"],
        condition_id=condition_id,
        base_iptm=est_iptm,
        base_pae=est_pae,
        source_label=src_label,
    )
    result["protein_a_meta"] = {"gene": up_a["gene"], "uniprot_id": up_a["uniprot_id"], "alphafold_db": af_a}
    result["protein_b_meta"] = {"gene": up_b["gene"], "uniprot_id": up_b["uniprot_id"], "alphafold_db": af_b}
    result["af3_export_normal"] = export_alphafold3_json(up_a, up_b, "normal")
    result["af3_export_condition"] = export_alphafold3_json(up_a, up_b, condition_id)
    return result


class MitoDockHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)

    def end_headers(self):
        if self.path.split("?")[0].endswith(("/", ".html", ".css", ".js")):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def log_message(self, format, *args):
        # Clean concise logging
        sys.stderr.write(f"[MitoDock-PPI] {self.address_string()} - {format % args}\n")

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/health":
            return self._send_json({"status": "ok", "app": "MitoDock-PPI", "organisms": ORGANISMS})

        if parsed.path == "/api/docs/methodology":
            doc_path = os.path.abspath(os.path.join(BACKEND_DIR, "..", "docs", "METHODOLOGY.md"))
            content = ""
            if os.path.exists(doc_path):
                with open(doc_path, "r", encoding="utf-8") as f:
                    content = f.read()
            return self._send_json({"markdown": content})

        if parsed.path == "/api/paper/pdf":
            qs = urllib.parse.parse_qs(parsed.query)
            lang = (qs.get("lang", ["id"])[0] or "id").lower()
            fname = "MitoDock_PPI_Paper_EN.pdf" if lang == "en" else "MitoDock_PPI_Paper_ID.pdf"
            dl_name = "MitoDock-PPI_Scientific_Paper_EN_Priambada.pdf" if lang == "en" else "MitoDock-PPI_Scientific_Paper_ID_Priambada.pdf"
            pdf_path = os.path.abspath(os.path.join(BACKEND_DIR, "..", "docs", fname))
            if not os.path.exists(pdf_path):
                pdf_path = os.path.abspath(os.path.join(BACKEND_DIR, "..", "docs", "MitoDock_PPI_Paper.pdf"))
            if not os.path.exists(pdf_path):
                return self._send_json({"error": "PDF paper not found"}, status=404)
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", f'attachment; filename="{dl_name}"')
            self.send_header("Content-Length", str(len(pdf_bytes)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(pdf_bytes)
            return

        if parsed.path == "/api/paper/docx":
            qs = urllib.parse.parse_qs(parsed.query)
            lang = (qs.get("lang", ["id"])[0] or "id").lower()
            fname = "MitoDock_PPI_Paper_EN.docx" if lang == "en" else "MitoDock_PPI_Paper_ID.docx"
            dl_name = "MitoDock-PPI_Scientific_Paper_EN_Priambada.docx" if lang == "en" else "MitoDock-PPI_Scientific_Paper_ID_Priambada.docx"
            docx_path = os.path.abspath(os.path.join(BACKEND_DIR, "..", "docs", fname))
            if not os.path.exists(docx_path):
                return self._send_json({"error": "DOCX paper not found"}, status=404)
            with open(docx_path, "rb") as f:
                docx_bytes = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
            self.send_header("Content-Disposition", f'attachment; filename="{dl_name}"')
            self.send_header("Content-Length", str(len(docx_bytes)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(docx_bytes)
            return

        if parsed.path == "/api/thresholds":
            qs = urllib.parse.parse_qs(parsed.query)
            lang = (qs.get("lang", ["id"])[0] or "id").lower()
            return self._send_json({
                "thresholds": get_thresholds(lang=lang),
                "mito_core_panel": get_mito_core_panel(),
                "conditions": list(CONDITIONS.values()),
                "organisms": ORGANISMS,
                "curated_genes": sorted(list(CURATED_PROTEINS.keys())),
            })

        if parsed.path == "/api/uniprot/search":
            qs = urllib.parse.parse_qs(parsed.query)
            q = qs.get("q", [""])[0]
            taxid = qs.get("taxid", ["9606"])[0]
            items = search_uniprot_genes(q, taxid=taxid, limit=20)
            return self._send_json({"results": items})

        if parsed.path == "/api/literature/search":
            qs = urllib.parse.parse_qs(parsed.query)
            q = qs.get("q", [""])[0]
            res = fetch_europepmc_literature(q, limit=8) if q.strip() else {"papers": [], "portals": {}}
            return self._send_json(res)

        if parsed.path == "/":
            self.path = "/index.html"
        if parsed.path in ("/app", "/dashboard"):
            self.path = "/app.html"
        if parsed.path in ("/docs", "/paper"):
            self.path = "/paper_en.html"

        # Support HTTP Range requests for smooth MP4 streaming/looping
        if parsed.path.lower().endswith(".mp4"):
            rel = parsed.path.lstrip("/").replace("/", os.sep)
            file_path = os.path.abspath(os.path.join(FRONTEND_DIR, rel))
            if file_path.startswith(os.path.abspath(FRONTEND_DIR)) and os.path.isfile(file_path):
                return self._serve_mp4_with_range(file_path)

        return super().do_GET()

    def _serve_mp4_with_range(self, file_path: str):
        file_size = os.path.getsize(file_path)
        range_header = self.headers.get("Range", "")
        start, end = 0, file_size - 1
        status = 200
        if range_header.startswith("bytes="):
            try:
                spec = range_header.split("=", 1)[1].split(",", 1)[0].strip()
                parts = spec.split("-", 1)
                if parts[0]:
                    start = int(parts[0])
                if len(parts) > 1 and parts[1]:
                    end = min(int(parts[1]), file_size - 1)
                if start >= file_size or start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.end_headers()
                    return
                status = 206
            except ValueError:
                start, end = 0, file_size - 1
                status = 200

        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.send_header("Cache-Control", "public, max-age=3600")
        self.end_headers()
        with open(file_path, "rb") as f:
            f.seek(start)
            remaining = length
            while remaining > 0:
                chunk = f.read(min(65536, remaining))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    break
                remaining -= len(chunk)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            return self._send_json({"error": f"Invalid JSON: {exc}"}, status=400)

        try:
            if parsed.path == "/api/analyze_pipeline":
                res = run_full_pipeline(payload)
                return self._send_json(res)
            if parsed.path == "/api/dock_pair":
                res = run_pair_docking(payload)
                return self._send_json(res)
            return self._send_json({"error": "Endpoint not found"}, status=404)
        except Exception as exc:
            return self._send_json({"error": str(exc)}, status=500)


def main():
    port = int(os.environ.get("MITODOCK_PORT", "8765"))
    server = ThreadingHTTPServer(("127.0.0.1", port), MitoDockHandler)
    print(f"MitoDock-PPI running at http://127.0.0.1:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
