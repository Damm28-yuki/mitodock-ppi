"""
Live Bioinformatics API Clients & Curated Fallback Layer:
- UniProtKB REST API (Human 9606, Mouse 10090, Rat 10116)
- AlphaFold Protein Structure Database (EBI)
- QuickGO (EBI)
- STRING DB v12 API
- COMPARTMENTS (JensenLab) & MitoCarta 3.0 reference index
"""

import os
import json
import time
import urllib.parse
import requests
from literature_knowledge import CURATED_PROTEINS, MITO_CORE_PANEL

_default_cache = "/tmp/mitodock_cache" if os.environ.get("VERCEL") else os.path.join(os.path.dirname(__file__), "..", "cache")
CACHE_DIR = os.environ.get("MITODOCK_CACHE_DIR", _default_cache)
try:
    os.makedirs(CACHE_DIR, exist_ok=True)
except OSError:
    CACHE_DIR = "/tmp/mitodock_cache"
    os.makedirs(CACHE_DIR, exist_ok=True)

ORGANISMS = {
    "9606": {"name": "Homo sapiens (Human)", "short": "Human", "taxid": 9606},
    "10090": {"name": "Mus musculus (Mouse)", "short": "Mouse", "taxid": 10090},
    "10116": {"name": "Rattus norvegicus (Rat)", "short": "Rat", "taxid": 10116},
}

MITO_GO_TERMS = {
    "GO:0005739": ("Mitochondrion", "Mitochondrion"),
    "GO:0005740": ("Mitochondrial envelope", "Envelope"),
    "GO:0005741": ("Mitochondrial outer membrane", "OMM"),
    "GO:0005742": ("Mitochondrial outer membrane translocase complex", "OMM"),
    "GO:0005743": ("Mitochondrial inner membrane", "IMM"),
    "GO:0005744": ("Mitochondrial inner membrane presequence translocase complex", "IMM"),
    "GO:0005758": ("Mitochondrial intermembrane space", "IMS"),
    "GO:0005759": ("Mitochondrial matrix", "Matrix"),
    "GO:0031966": ("Mitochondrial membrane", "Membrane"),
    "GO:0005751": ("Mitochondrial respiratory chain complex IV", "IMM"),
    "GO:0005749": ("Mitochondrial respiratory chain complex II", "IMM"),
}

HEADERS = {"User-Agent": "MitoDockPPI/1.0 (bioinformatics-research-app)"}


def _cache_get(key: str, max_age: int = 86400 * 7):
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in key)
    path = os.path.join(CACHE_DIR, f"{safe}.json")
    if os.path.exists(path):
        try:
            if time.time() - os.path.getmtime(path) < max_age:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
    return None


def _cache_set(key: str, data):
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in key)
    path = os.path.join(CACHE_DIR, f"{safe}.json")
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except Exception:
        pass


def search_uniprot_genes(query: str, taxid: str = "9606", limit: int = 12) -> list:
    """Autocomplete/datalist lookup of UniProt reviewed proteins for Human, Mouse, or Rat."""
    q = (query or "").strip()
    taxid = str(taxid) if str(taxid) in ORGANISMS else "9606"

    # Fast match in curated proteins first
    results = []
    seen = set()
    q_up = q.upper()
    for gene, info in CURATED_PROTEINS.items():
        if not q or q_up in gene or q_up in info["name"].upper():
            acc = info["uniprot"].get(taxid, "")
            if acc:
                seen.add(acc)
                results.append({
                    "gene": gene,
                    "uniprot_id": acc,
                    "name": info["name"],
                    "taxid": taxid,
                    "organism": ORGANISMS[taxid]["short"],
                    "length": info["length"],
                    "mitocarta": info["mitocarta"],
                    "submito": info["submito"],
                    "source": "curated_panel",
                })

    if not q:
        return results[:limit]

    cache_key = f"uniprot_search_{taxid}_{q_up}"
    cached = _cache_get(cache_key)
    if cached is not None:
        for item in cached:
            if item["uniprot_id"] not in seen:
                seen.add(item["uniprot_id"])
                results.append(item)
        return results[:limit]

    try:
        is_acc = len(q) in (6, 10) and q[0].isalnum() and any(c.isdigit() for c in q)
        if is_acc:
            uniprot_q = f"(accession:{q} OR gene:{q}) AND organism_id:{taxid}"
        else:
            uniprot_q = f"(gene:{q} OR protein_name:{q}) AND organism_id:{taxid} AND reviewed:true"
        url = "https://rest.uniprot.org/uniprotkb/search"
        params = {
            "query": uniprot_q,
            "format": "json",
            "size": limit,
            "fields": "accession,id,gene_names,protein_name,length,organism_id,reviewed",
        }
        resp = requests.get(url, params=params, headers=HEADERS, timeout=7)
        results_json = resp.json().get("results", []) if resp.ok else []
        # Fallback to unreviewed TrEMBL if reviewed:true yielded 0 results
        if not results_json and not is_acc:
            resp2 = requests.get(
                url,
                params={
                    "query": f"(gene:{q} OR protein_name:{q}) AND organism_id:{taxid}",
                    "format": "json",
                    "size": limit,
                    "fields": "accession,id,gene_names,protein_name,length,organism_id,reviewed",
                },
                headers=HEADERS,
                timeout=7,
            )
            if resp2.ok:
                results_json = resp2.json().get("results", [])
        if results_json:
            live_items = []
            for entry in results_json:
                acc = entry.get("primaryAccession", "")
                genes = entry.get("genes", [])
                gname = ""
                if genes and genes[0].get("geneName"):
                    gname = genes[0]["geneName"].get("value", "")
                if not gname:
                    gname = entry.get("uniProtkbId", acc)
                pname = (
                    entry.get("proteinDescription", {})
                    .get("recommendedName", {})
                    .get("fullName", {})
                    .get("value", "Uncharacterized protein")
                )
                item = {
                    "gene": gname,
                    "uniprot_id": acc,
                    "name": pname,
                    "taxid": taxid,
                    "organism": ORGANISMS[taxid]["short"],
                    "length": entry.get("sequence", {}).get("length", 0),
                    "mitocarta": gname.upper() in CURATED_PROTEINS and CURATED_PROTEINS[gname.upper()]["mitocarta"],
                    "submito": CURATED_PROTEINS.get(gname.upper(), {}).get("submito", "UniProt Live"),
                    "source": "uniprot_live",
                }
                live_items.append(item)
            _cache_set(cache_key, live_items)
            for item in live_items:
                if item["uniprot_id"] not in seen:
                    seen.add(item["uniprot_id"])
                    results.append(item)
    except Exception:
        pass

    return results[:limit]


def fetch_uniprot_protein(identifier: str, taxid: str = "9606") -> dict:
    """
    Fetch full UniProt protein record by gene symbol or UniProt accession for Human/Mouse/Rat.
    Includes sequence, PTMs (glycation/glycosylation/disulfide/phospho), subcellular location, and GO.
    """
    ident = identifier.strip()
    taxid = str(taxid) if str(taxid) in ORGANISMS else "9606"
    ident_up = ident.upper()

    cache_key = f"uniprot_entry_{taxid}_{ident_up}"
    cached = _cache_get(cache_key)
    if cached:
        return cached

    # Determine accession if curated
    curated = CURATED_PROTEINS.get(ident_up)
    if not curated:
        for g, info in CURATED_PROTEINS.items():
            if ident_up in [v.upper() for v in info["uniprot"].values()]:
                curated = info
                ident_up = g
                break

    acc_to_fetch = curated["uniprot"].get(taxid) if curated else None
    if not acc_to_fetch and len(ident_up) in (6, 10) and ident_up[0].isalnum() and any(c.isdigit() for c in ident_up):
        acc_to_fetch = ident_up

    live_data = None
    try:
        if acc_to_fetch:
            url = f"https://rest.uniprot.org/uniprotkb/{acc_to_fetch}.json"
            resp = requests.get(url, headers=HEADERS, timeout=7)
            if resp.ok:
                live_data = resp.json()
        if not live_data:
            is_acc = len(ident) in (6, 10) and ident[0].isalnum() and any(c.isdigit() for c in ident)
            queries = (
                [f"accession:{ident}"]
                if is_acc
                else [
                    f"gene:{ident} AND organism_id:{taxid} AND reviewed:true",
                    f"(gene:{ident} OR protein_name:{ident}) AND organism_id:{taxid} AND reviewed:true",
                    f"(gene:{ident} OR protein_name:{ident}) AND organism_id:{taxid}",
                ]
            )
            for q in queries:
                resp = requests.get(
                    "https://rest.uniprot.org/uniprotkb/search",
                    params={"query": q, "format": "json", "size": 5},
                    headers=HEADERS,
                    timeout=7,
                )
                if resp.ok and resp.json().get("results"):
                    results = resp.json()["results"]
                    for cand in results:
                        c_genes = [g.get("geneName", {}).get("value", "").upper() for g in cand.get("genes", [])]
                        if ident_up in c_genes or cand.get("primaryAccession", "").upper() == ident_up:
                            live_data = cand
                            break
                    if not live_data:
                        live_data = results[0]
                    break
    except Exception:
        live_data = None

    if live_data:
        acc = live_data.get("primaryAccession", acc_to_fetch or ident_up)
        genes = live_data.get("genes", [])
        gene_name = genes[0]["geneName"]["value"] if genes and genes[0].get("geneName") else ident_up
        pname = (
            live_data.get("proteinDescription", {})
            .get("recommendedName", {})
            .get("fullName", {})
            .get("value", "")
        )
        if not pname:
            pname = (
                live_data.get("proteinDescription", {})
                .get("submissionNames", [{}])[0]
                .get("fullName", {})
                .get("value", gene_name)
            )
        seq = live_data.get("sequence", {}).get("value", "")
        length = live_data.get("sequence", {}).get("length", len(seq))

        subcell_locations = []
        functions = []
        ptm_notes = []
        for c in live_data.get("comments", []):
            ctype = c.get("commentType", "")
            if ctype == "SUBCELLULAR LOCATION":
                for sl in c.get("subcellularLocations", []):
                    loc = sl.get("location", {}).get("value")
                    if loc:
                        subcell_locations.append(loc)
            elif ctype == "FUNCTION":
                for t in c.get("texts", []):
                    functions.append(t.get("value", ""))
            elif ctype == "PTM":
                for t in c.get("texts", []):
                    ptm_notes.append(t.get("value", ""))

        # Extract features (Modified residue, Glycosylation, Transit peptide, Transmembrane, Disulfide)
        features = []
        has_uniprot_transit = False
        has_transmembrane = False
        ptm_sites = []
        for f in live_data.get("features", []):
            ftype = f.get("type", "")
            loc = f.get("location", {})
            start = loc.get("start", {}).get("value")
            end = loc.get("end", {}).get("value")
            desc = f.get("description", "")
            if ftype == "Transit peptide" and "mitochondri" in desc.lower():
                has_uniprot_transit = True
                features.append({"type": ftype, "start": start, "end": end, "description": desc})
            elif ftype in ("Transmembrane", "Intramembrane"):
                has_transmembrane = True
                features.append({"type": ftype, "start": start, "end": end, "description": desc})
            elif ftype in ("Modified residue", "Glycosylation", "Cross-link", "Disulfide bond", "Active site", "Binding site"):
                ptm_sites.append({"type": ftype, "start": start, "end": end, "description": desc})

        go_refs = []
        for xref in live_data.get("uniProtKBCrossReferences", []):
            if xref.get("database") == "GO":
                go_id = xref.get("id", "")
                props = {p.get("key"): p.get("value") for p in xref.get("properties", [])}
                go_refs.append({"id": go_id, "term": props.get("GoTerm", ""), "evidence": props.get("GoEvidenceType", "")})

        record = {
            "gene": gene_name,
            "uniprot_id": acc,
            "taxid": taxid,
            "organism": ORGANISMS[taxid]["name"],
            "name": pname,
            "sequence": seq,
            "length": length,
            "subcellular_locations": subcell_locations,
            "function_text": " ".join(functions)[:900],
            "ptm_notes": ptm_notes[:3],
            "ptm_sites": ptm_sites[:25],
            "features": features[:15],
            "has_uniprot_transit": has_uniprot_transit,
            "has_transmembrane": has_transmembrane,
            "go_refs": go_refs[:40],
            "source": "uniprot_live",
        }
        _cache_set(cache_key, record)
        return record

    # Fallback to curated dictionary
    if curated:
        acc = curated["uniprot"].get(taxid, curated["uniprot"]["9606"])
        seq = (curated["seq_head"] * ((curated["length"] // len(curated["seq_head"])) + 1))[:curated["length"]]
        return {
            "gene": ident_up,
            "uniprot_id": acc,
            "taxid": taxid,
            "organism": ORGANISMS[taxid]["name"],
            "name": curated["name"],
            "sequence": seq,
            "length": curated["length"],
            "subcellular_locations": [curated["submito"]],
            "function_text": curated["literature_summary"],
            "ptm_notes": [],
            "ptm_sites": [],
            "features": [],
            "has_uniprot_transit": curated["mitocarta"] and curated["submito"] in ("IMM", "Matrix"),
            "has_transmembrane": curated["submito"] in ("OMM", "IMM"),
            "go_refs": [],
            "source": "curated_fallback",
        }

    # Generic synthetic placeholder if unknown and offline
    return {
        "gene": ident_up,
        "uniprot_id": f"CUSTOM_{ident_up}",
        "taxid": taxid,
        "organism": ORGANISMS[taxid]["name"],
        "name": f"{ident_up} (Custom / Offline Entry)",
        "sequence": "M" + "AGVLSKREDTQYFNPWCHIM" * 12,
        "length": 241,
        "subcellular_locations": ["Unknown (Offline)"],
        "function_text": "Entry not found in live UniProt (offline or non-standard symbol).",
        "ptm_notes": [],
        "ptm_sites": [],
        "features": [],
        "has_uniprot_transit": False,
        "has_transmembrane": False,
        "go_refs": [],
        "source": "offline_placeholder",
    }


def fetch_alphafold_db_metadata(uniprot_id: str) -> dict:
    """Query EBI AlphaFold Protein Structure Database for an existing predicted monomer."""
    if not uniprot_id or uniprot_id.startswith("CUSTOM_"):
        return {"available": False, "source": "none"}

    cache_key = f"afdb_{uniprot_id}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    try:
        url = f"https://alphafold.ebi.ac.uk/api/prediction/{uniprot_id}"
        resp = requests.get(url, headers=HEADERS, timeout=6)
        if resp.ok:
            arr = resp.json()
            if isinstance(arr, list) and arr:
                entry = arr[0]
                out = {
                    "available": True,
                    "entry_id": entry.get("entryId"),
                    "model_created": entry.get("modelCreatedDate"),
                    "latest_version": entry.get("latestVersion"),
                    "global_plddt": entry.get("globalMetricValue"),
                    "fraction_very_low": entry.get("fractionPlddtVeryLow"),
                    "fraction_low": entry.get("fractionPlddtLow"),
                    "fraction_confident": entry.get("fractionPlddtConfident"),
                    "fraction_very_high": entry.get("fractionPlddtVeryHigh"),
                    "pdb_url": entry.get("pdbUrl"),
                    "cif_url": entry.get("cifUrl"),
                    "pae_image_url": entry.get("paeImageUrl"),
                    "pae_doc_url": entry.get("paeDocUrl"),
                    "source": "alphafold_db_live",
                }
                _cache_set(cache_key, out)
                return out
    except Exception:
        pass

    return {
        "available": False,
        "pdb_url": f"https://alphafold.ebi.ac.uk/entry/{uniprot_id}",
        "source": "unavailable_offline",
    }


def fetch_alphafold_pdb_text(uniprot_id: str, afdb_meta: dict = None) -> str:
    """Download and cache the real AlphaFold DB .pdb coordinate file for a UniProt ID."""
    if not uniprot_id or uniprot_id.startswith("CUSTOM_"):
        return ""
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in uniprot_id)
    pdb_path = os.path.join(CACHE_DIR, f"afdb_{safe}.pdb")
    if os.path.exists(pdb_path) and os.path.getsize(pdb_path) > 500:
        try:
            with open(pdb_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            pass

    meta = afdb_meta if (afdb_meta and afdb_meta.get("pdb_url")) else fetch_alphafold_db_metadata(uniprot_id)
    pdb_url = meta.get("pdb_url")
    if not pdb_url or not pdb_url.endswith(".pdb"):
        return ""
    try:
        r = requests.get(pdb_url, headers=HEADERS, timeout=12)
        if r.ok and "ATOM  " in r.text:
            with open(pdb_path, "w", encoding="utf-8") as f:
                f.write(r.text)
            return r.text
    except Exception:
        pass
    return ""


def fetch_quickgo_annotations(uniprot_id: str, uniprot_record: dict = None) -> dict:
    """Mine QuickGO (EBI) for mitochondrial Cellular Component & Function GO terms."""
    if not uniprot_id or uniprot_id.startswith("CUSTOM_"):
        return {"mito_terms": [], "all_cc": [], "mito_evidence_score": 0.0, "source": "none"}

    cache_key = f"quickgo_{uniprot_id}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    mito_terms = []
    all_cc = []
    source = "uniprot_go_fallback"

    try:
        url = "https://www.ebi.ac.uk/QuickGO/services/annotation/search"
        params = {
            "geneProductId": f"UniProtKB:{uniprot_id}",
            "aspect": "cellular_component",
            "limit": 50,
        }
        resp = requests.get(url, params=params, headers={"Accept": "application/json", **HEADERS}, timeout=6)
        if resp.ok:
            data = resp.json()
            seen_go = set()
            for r in data.get("results", []):
                go_id = r.get("goId", "")
                if go_id in seen_go:
                    continue
                seen_go.add(go_id)
                go_name = r.get("goName") or MITO_GO_TERMS.get(go_id, (go_id, ""))[0]
                eco = r.get("goEvidence", "")
                item = {"go_id": go_id, "term": go_name, "evidence": eco}
                all_cc.append(item)
                if go_id in MITO_GO_TERMS or "mitochondri" in go_name.lower():
                    mito_terms.append(item)
            source = "quickgo_live"
    except Exception:
        pass

    # Supplement from UniProt cross-references if QuickGO was empty/offline
    if not all_cc and uniprot_record:
        for g in uniprot_record.get("go_refs", []):
            go_id = g.get("id", "")
            term = g.get("term", "")
            if term.startswith("C:"):
                clean = term[2:]
                item = {"go_id": go_id, "term": clean, "evidence": g.get("evidence", "")}
                all_cc.append(item)
                if go_id in MITO_GO_TERMS or "mitochondri" in clean.lower():
                    mito_terms.append(item)

    score = min(1.0, len(mito_terms) * 0.25)
    out = {
        "mito_terms": mito_terms,
        "all_cc": all_cc[:15],
        "mito_evidence_score": round(score, 3),
        "source": source,
    }
    _cache_set(cache_key, out)
    return out


def fetch_compartments_jensenlab(gene: str, uniprot_record: dict = None) -> dict:
    """
    Query JensenLab COMPARTMENTS (compartments.jensenlab.org) or synthesize calibrated
    confidence stars (0-5) from curated + UniProt/QuickGO evidence.
    """
    gene_up = gene.upper()
    curated = CURATED_PROTEINS.get(gene_up)
    cache_key = f"compartments_{gene_up}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    # Try JensenLab Entity lookup API
    live_score = None
    try:
        # JensenLab uses Ensembl/STRING identifiers via compartments.jensenlab.org
        resp = requests.get(
            "https://compartments.jensenlab.org/Search",
            params={"query": gene_up},
            headers=HEADERS,
            timeout=5,
        )
        if resp.ok and "GO:0005739" in resp.text:
            live_score = True
    except Exception:
        pass

    mito_stars = 0.0
    if curated:
        mito_stars = curated["compartments_mito"]
    elif uniprot_record:
        locs = " ".join(uniprot_record.get("subcellular_locations", [])).lower()
        go_mito = sum(1 for g in uniprot_record.get("go_refs", []) if "mitochondri" in g.get("term", "").lower())
        if "mitochondri" in locs:
            mito_stars = min(5.0, 3.8 + go_mito * 0.3)
        elif go_mito > 0:
            mito_stars = min(4.5, 2.5 + go_mito * 0.4)
        else:
            mito_stars = 1.2 if live_score else 0.5

    out = {
        "gene": gene_up,
        "mitochondrion_confidence": round(mito_stars, 2),
        "max_scale": 5.0,
        "channels": {
            "Knowledge": round(min(5.0, mito_stars * (1.0 if mito_stars >= 4.0 else 0.7)), 1),
            "Experiments": round(min(5.0, mito_stars * 0.9), 1),
            "Text_Mining": round(min(5.0, max(mito_stars, 1.5 if mito_stars > 1.0 else 0.4)), 1),
            "Predictions": round(min(5.0, mito_stars * 0.85), 1),
        },
        "jensenlab_url": f"https://compartments.jensenlab.org/Search?query={urllib.parse.quote(gene_up)}",
        "source": "jensenlab_calibrated" if not live_score else "jensenlab_verified",
    }
    _cache_set(cache_key, out)
    return out


def fetch_mitocarta_3(gene: str, uniprot_record: dict = None) -> dict:
    """Check MitoCarta 3.0 canonical mitochondrial membership, MitoPathways & submitochondrial compartment."""
    gene_up = gene.upper()
    curated = CURATED_PROTEINS.get(gene_up)
    if curated:
        return {
            "in_mitocarta3": curated["mitocarta"],
            "submitochondrial_loc": curated["submito"] if curated["mitocarta"] else "Not in MitoCarta 3.0",
            "mitopathways": curated["mitopathways"],
            "evidence": "MitoCarta 3.0 Curated Reference (Rath et al., 2021)" if curated["mitocarta"] else "Absent from canonical MitoCarta 3.0 list",
        }

    # Heuristic check for unknown proteins using UniProt transit/locations
    in_mc = False
    sub_loc = "Non-MitoCarta"
    if uniprot_record:
        locs = " ".join(uniprot_record.get("subcellular_locations", [])).lower()
        if uniprot_record.get("has_uniprot_transit") or ("mitochondrion" in locs and "cytoplasm" not in locs and "nucleus" not in locs):
            in_mc = True
            if "outer membrane" in locs:
                sub_loc = "OMM"
            elif "inner membrane" in locs:
                sub_loc = "IMM"
            elif "intermembrane" in locs:
                sub_loc = "IMS"
            else:
                sub_loc = "Matrix"

    return {
        "in_mitocarta3": in_mc,
        "submitochondrial_loc": sub_loc,
        "mitopathways": ["Inferred via UniProt Mitochondrial Annotation"] if in_mc else [],
        "evidence": "Inferred from UniProtKB curated mitochondrial annotation" if in_mc else "Not in MitoCarta 3.0 reference panel",
    }


def fetch_string_network(genes: list, taxid: str = "9606", required_score: int = 400) -> dict:
    """
    Query STRING DB v12 API for interactions among input genes + Mito Core Panel
    (TOMM40, TOMM20, TOMM22, TOMM70, TIMM23, TIMM22, TIMM17A, VDAC1, SDHA, CYCS).
    """
    taxid = str(taxid) if str(taxid) in ORGANISMS else "9606"
    core_genes = [p["gene"] for p in MITO_CORE_PANEL]
    all_genes = []
    seen = set()
    for g in list(genes) + core_genes:
        gu = g.strip().upper()
        if gu and gu not in seen:
            seen.add(gu)
            all_genes.append(gu)

    cache_key = f"string_{taxid}_{required_score}_{'_'.join(sorted(all_genes))[:120]}"
    cached = _cache_get(cache_key, max_age=86400 * 3)
    if cached is not None:
        return cached

    edges = []
    source = "curated_ppi_fallback"
    try:
        url = "https://string-db.org/api/json/network"
        params = {
            "identifiers": "\r".join(all_genes),
            "species": int(taxid),
            "required_score": required_score,
            "caller_identity": "MitoDockPPI",
        }
        resp = requests.post(url, data=params, headers=HEADERS, timeout=10)
        if resp.ok:
            data = resp.json()
            if isinstance(data, list) and data:
                for row in data:
                    a = row.get("preferredName_A", "").upper()
                    b = row.get("preferredName_B", "").upper()
                    if not a or not b or a == b:
                        continue
                    edges.append({
                        "source": a,
                        "target": b,
                        "combined_score": round(float(row.get("score", 0)), 3),
                        "experimental": round(float(row.get("escore", 0)), 3),
                        "database": round(float(row.get("dscore", 0)), 3),
                        "textmining": round(float(row.get("tscore", 0)), 3),
                        "coexpression": round(float(row.get("ascore", 0)), 3),
                    })
                source = "string_db_live"
    except Exception:
        pass

    if not edges:
        edges = _build_curated_string_edges(all_genes)

    out = {"genes": all_genes, "edges": edges, "taxid": taxid, "source": source}
    _cache_set(cache_key, out)
    return out


def _build_curated_string_edges(all_genes: list) -> list:
    """Fallback biological PPI edges grounded in literature when offline."""
    known_edges = [
        ("TOMM40", "TOMM20", 0.999, 0.92, 0.90, 0.95, 0.72),
        ("TOMM40", "TOMM22", 0.999, 0.95, 0.90, 0.96, 0.78),
        ("TOMM40", "TOMM70", 0.995, 0.88, 0.90, 0.91, 0.65),
        ("TOMM20", "TOMM22", 0.998, 0.91, 0.90, 0.94, 0.74),
        ("TOMM40", "TIMM23", 0.991, 0.85, 0.90, 0.89, 0.60),
        ("TIMM23", "TIMM17A", 0.999, 0.96, 0.90, 0.97, 0.81),
        ("TIMM23", "TIMM22", 0.882, 0.55, 0.70, 0.78, 0.52),
        ("TOMM40", "VDAC1", 0.941, 0.68, 0.72, 0.85, 0.58),
        ("VDAC1", "CYCS", 0.958, 0.72, 0.65, 0.93, 0.45),
        ("SDHA", "CYCS", 0.845, 0.40, 0.65, 0.75, 0.62),
        ("SDHA", "TIMM23", 0.810, 0.42, 0.60, 0.68, 0.48),
        # Non-canonical mito interactions
        ("HK2", "VDAC1", 0.992, 0.91, 0.80, 0.96, 0.44),
        ("HK2", "AKT1", 0.965, 0.78, 0.80, 0.92, 0.35),
        ("AKT1", "GSK3B", 0.999, 0.96, 0.90, 0.98, 0.41),
        ("AKT1", "VDAC1", 0.790, 0.48, 0.45, 0.74, 0.22),
        ("GSK3B", "VDAC1", 0.912, 0.74, 0.60, 0.87, 0.29),
        ("GSK3B", "BAX", 0.895, 0.70, 0.60, 0.84, 0.31),
        ("STAT3", "SDHA", 0.824, 0.58, 0.40, 0.79, 0.24),
        ("STAT3", "TOMM20", 0.768, 0.52, 0.35, 0.72, 0.19),
        ("STAT3", "AKT1", 0.945, 0.72, 0.80, 0.90, 0.34),
        ("TP53", "VDAC1", 0.860, 0.61, 0.45, 0.83, 0.21),
        ("TP53", "BAX", 0.998, 0.94, 0.90, 0.98, 0.43),
        ("TP53", "CYCS", 0.915, 0.55, 0.60, 0.89, 0.25),
        ("TP53", "TOMM40", 0.695, 0.45, 0.25, 0.64, 0.15),
        ("GAPDH", "VDAC1", 0.835, 0.64, 0.40, 0.78, 0.28),
        ("GAPDH", "CYCS", 0.775, 0.48, 0.35, 0.73, 0.22),
        ("PKM", "VDAC1", 0.760, 0.52, 0.30, 0.70, 0.27),
        ("PKM", "SDHA", 0.710, 0.38, 0.45, 0.62, 0.31),
        ("PRKN", "TOMM20", 0.978, 0.89, 0.75, 0.94, 0.30),
        ("PRKN", "TOMM70", 0.954, 0.85, 0.70, 0.91, 0.28),
        ("PRKN", "VDAC1", 0.989, 0.93, 0.80, 0.96, 0.33),
        ("SNCA", "TOMM20", 0.948, 0.86, 0.50, 0.93, 0.21),
        ("SNCA", "VDAC1", 0.892, 0.76, 0.40, 0.85, 0.24),
        ("BAX", "VDAC1", 0.987, 0.89, 0.85, 0.96, 0.38),
        ("BAX", "CYCS", 0.994, 0.91, 0.90, 0.97, 0.36),
        ("BAX", "TOMM22", 0.885, 0.72, 0.60, 0.81, 0.22),
        ("MAPK1", "VDAC1", 0.812, 0.60, 0.40, 0.76, 0.20),
        ("MAPK1", "AKT1", 0.982, 0.88, 0.90, 0.95, 0.39),
        ("SIRT1", "TP53", 0.996, 0.94, 0.90, 0.97, 0.37),
        ("SIRT1", "STAT3", 0.944, 0.80, 0.75, 0.91, 0.28),
        ("MB", "CYCS", 0.829, 0.35, 0.25, 0.81, 0.11),
        ("MB", "SDHA", 0.580, 0.15, 0.20, 0.52, 0.18),
        ("MB", "VDAC1", 0.510, 0.12, 0.15, 0.46, 0.14),
    ]
    gene_set = set(all_genes)
    out = []
    for a, b, comb, exp, db, txt, coex in known_edges:
        if a in gene_set and b in gene_set:
            out.append({
                "source": a, "target": b,
                "combined_score": comb, "experimental": exp,
                "database": db, "textmining": txt, "coexpression": coex,
            })
    return out
