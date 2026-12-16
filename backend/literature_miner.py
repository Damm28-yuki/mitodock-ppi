"""
Live Internet Literature & Structure Miner:
- Europe PMC REST API (peer-reviewed abstracts from Elsevier, Nature, Cell, JBC, PLOS, PubMed, etc.)
- RCSB Protein Data Bank (PDB) Search & Summary API
- Dual-Localization & OMM/IMM Literature Function Synthesizer
- Direct Links to UniProt, RCSB PDB, PubMed, ScienceDirect (Elsevier), ResearchGate, Thermo Fisher
"""

import html
import re
import urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import requests
from bio_apis import _cache_get, _cache_set, HEADERS


def _fetch_single_pdb_meta(pdb_id: str):
    try:
        meta = requests.get(f"https://data.rcsb.org/rest/v1/core/entry/{pdb_id}", headers=HEADERS, timeout=4)
        if meta.ok:
            mj = meta.json()
            title = mj.get("struct", {}).get("title", "")
            method = (mj.get("exptl", [{}])[0]).get("method", "")
            res_val = (mj.get("rcsb_entry_info", {}).get("resolution_combined") or [None])[0]
            return {
                "pdb_id": pdb_id,
                "title": title,
                "method": method,
                "resolution_A": round(float(res_val), 2) if res_val else None,
                "url": f"https://www.rcsb.org/structure/{pdb_id}",
            }
    except Exception:
        pass
    return None


def fetch_rcsb_pdb_structures(uniprot_id: str, gene: str, limit: int = 4) -> list:
    """Query RCSB PDB REST API for experimental 3D structures matching UniProt ID or gene."""
    if not uniprot_id or uniprot_id.startswith("CUSTOM_"):
        return []

    cache_key = f"rcsb_pdb_{uniprot_id}"
    cached = _cache_get(cache_key, max_age=86400 * 7)
    if cached is not None:
        return cached

    entries = []
    try:
        query = {
            "query": {
                "type": "terminal",
                "service": "text",
                "parameters": {
                    "attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession",
                    "operator": "exact_match",
                    "value": uniprot_id,
                },
            },
            "return_type": "entry",
            "request_options": {"paginate": {"start": 0, "rows": limit}, "sort": [{"sort_by": "score", "direction": "desc"}]},
        }
        r = requests.post("https://search.rcsb.org/rcsbsearch/v2/query", json=query, headers=HEADERS, timeout=5)
        if r.ok:
            ids = [hit["identifier"] for hit in r.json().get("result_set", [])[:limit]]
            if ids:
                with ThreadPoolExecutor(max_workers=min(4, len(ids))) as ex:
                    for item in ex.map(_fetch_single_pdb_meta, ids):
                        if item:
                            entries.append(item)
    except Exception:
        pass

    _cache_set(cache_key, entries)
    return entries


def fetch_reactome_pathways(uniprot_id: str, limit: int = 8) -> list:
    """Query Reactome Content Service for biological pathways mapped to UniProt ID."""
    if not uniprot_id or uniprot_id.startswith("CUSTOM_"):
        return []
    cache_key = f"reactome_{uniprot_id}"
    cached = _cache_get(cache_key, max_age=86400 * 7)
    if cached is not None:
        return cached
    out = []
    try:
        r = requests.get(
            f"https://reactome.org/ContentService/data/mapping/UniProt/{uniprot_id}/pathways",
            headers={"Accept": "application/json", **HEADERS},
            timeout=5,
        )
        if r.ok:
            data = r.json()
            if isinstance(data, list):
                for item in data[:limit]:
                    st_id = item.get("stId", "")
                    name = item.get("displayName", "")
                    if st_id and name:
                        out.append({
                            "id": st_id,
                            "name": name,
                            "url": f"https://reactome.org/content/detail/{st_id}",
                        })
    except Exception:
        pass
    if out:
        _cache_set(cache_key, out)
    return out


def fetch_interpro_domains(uniprot_id: str, limit: int = 8) -> list:
    """Query EMBL-EBI InterPro REST API for protein domains, families, and active sites."""
    if not uniprot_id or uniprot_id.startswith("CUSTOM_"):
        return []
    cache_key = f"interpro_{uniprot_id}"
    cached = _cache_get(cache_key, max_age=86400 * 7)
    if cached is not None:
        return cached
    out = []
    try:
        r = requests.get(
            f"https://www.ebi.ac.uk/interpro/api/entry/interpro/protein/uniprot/{uniprot_id}",
            params={"page_size": limit},
            headers={"Accept": "application/json", **HEADERS},
            timeout=5,
        )
        if r.ok:
            for item in r.json().get("results", [])[:limit]:
                meta = item.get("metadata", {})
                acc = meta.get("accession", "")
                name = meta.get("name", "")
                etype = meta.get("type", "")
                if acc and name:
                    out.append({
                        "accession": acc,
                        "name": name,
                        "type": etype,
                        "url": f"https://www.ebi.ac.uk/interpro/entry/InterPro/{acc}/",
                    })
    except Exception:
        pass
    if out:
        _cache_set(cache_key, out)
    return out


def fetch_hpa_subcellular(gene: str) -> dict:
    """Query Human Protein Atlas (HPA) API for experimental IHC subcellular localization & tissue specificity."""
    gene_up = gene.strip().upper()
    cache_key = f"hpa_{gene_up}"
    cached = _cache_get(cache_key, max_age=86400 * 7)
    if cached is not None:
        return cached
    out = {"available": False, "main_locations": [], "additional_locations": [], "tissue_specificity": "", "url": f"https://www.proteinatlas.org/search/{urllib.parse.quote(gene_up)}"}
    try:
        r = requests.get(
            "https://www.proteinatlas.org/api/search_download.php",
            params={
                "search": gene_up,
                "format": "json",
                "columns": "g,up,scml,scal,rnatsm",
                "compress": "no",
            },
            headers=HEADERS,
            timeout=5,
        )
        if r.ok:
            arr = r.json()
            if isinstance(arr, list):
                hit = next((x for x in arr if str(x.get("Gene", "")).upper() == gene_up), None)
                if hit:
                    main_loc = hit.get("Subcellular main location") or []
                    add_loc = hit.get("Subcellular additional location") or []
                    if isinstance(main_loc, str):
                        main_loc = [x.strip() for x in main_loc.split(";") if x.strip()]
                    if isinstance(add_loc, str):
                        add_loc = [x.strip() for x in add_loc.split(";") if x.strip()]
                    out = {
                        "available": True,
                        "main_locations": main_loc,
                        "additional_locations": add_loc,
                        "tissue_specificity": hit.get("RNA tissue specificity") or "",
                        "url": f"https://www.proteinatlas.org/search/{urllib.parse.quote(gene_up)}",
                    }
    except Exception:
        pass
    if out["available"]:
        _cache_set(cache_key, out)
    return out


def _clean_text(text: str) -> str:
    """Decode double-escaped HTML entities, strip tags, and normalize whitespace."""
    if not text:
        return ""
    s = html.unescape(html.unescape(str(text)))
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _build_protein_aliases(gene: str, protein_name: str = "") -> tuple:
    """
    Build (primary_query_term, compiled_alias_regex, alias_list) for strict
    protein-focused literature retrieval & highlight matching.
    Avoids ambiguous 2-letter gene symbols like 'MB' matching 'CK-MB' or 'Mb'.
    """
    g = (gene or "").strip()
    g_up = g.upper()
    short_pname = ""
    if protein_name:
        short_pname = re.split(r"[\(,;]", protein_name)[0].strip()
        short_pname = re.sub(r"\s+isoform\s+\w+$", "", short_pname, flags=re.IGNORECASE).strip()

    aliases = []
    if short_pname and len(short_pname) >= 4:
        aliases.append(short_pname)
        # Add hyphen/space & Roman-numeral variants (e.g. Hexokinase-2 -> Hexokinase 2, Hexokinase II)
        if "-" in short_pname:
            aliases.append(short_pname.replace("-", " "))
        m_num = re.search(r"[\s\-]([1-4])$", short_pname)
        if m_num:
            roman = {"1": "I", "2": "II", "3": "III", "4": "IV"}[m_num.group(1)]
            base = short_pname[: m_num.start()].strip()
            aliases.append(f"{base} {roman}")
            aliases.append(f"{base}-{roman}")

    # Only include raw gene symbol if >= 3 chars (prevents 'MB' matching 'CK-MB' / 'MB/s')
    if len(g) >= 3:
        aliases.append(g)
        if re.match(r"^[A-Z]{2,5}[1-4]$", g_up):
            roman = {"1": "I", "2": "II", "3": "III", "4": "IV"}[g_up[-1]]
            aliases.append(f"{g_up[:-1]}-{roman}")
            aliases.append(f"{g_up[:-1]}{roman}")
    elif not aliases:
        aliases.append(g)

    # Deduplicate preserving order
    seen = set()
    uniq = []
    for a in aliases:
        al = a.lower()
        if al and al not in seen:
            seen.add(al)
            uniq.append(a)

    # Primary query term: prefer full unambiguous protein name when gene symbol is short (<=3 chars)
    if short_pname and len(short_pname) >= 4 and (len(g) <= 3 or g_up in {"MB", "HK2", "HK1", "AKT1", "CYCS"}):
        primary_term = short_pname
    else:
        primary_term = g or short_pname

    # Compile word-boundary regex for exact protein mention detection
    escaped = [re.escape(a) for a in uniq]
    # Prevent matching 'CK-MB' if 'MB' ever appears
    alias_re = re.compile(r"(?<!CK-)(?<!CK\s)\b(?:" + "|".join(escaped) + r")\b", re.IGNORECASE)
    return primary_term, alias_re, uniq


_NOISE_TITLE_RE = re.compile(
    r"(ESC\s+Guidelines|ACC/AHA|Practice\s+Guidelines|Guidelines\s+for\s+the\s+use\s+and\s+interpretation\s+of\s+assays|"
    r"Erratum|Corrigendum|Retraction|Author\s+Correction|Publisher\s+Correction|Clinical\s+Practice\s+Guideline)",
    re.IGNORECASE,
)
_BOILERPLATE_SENT_RE = re.compile(
    r"(this\s+(review|primer|article|guideline)\s+(summariz|review|discuss|provid|outlin|recommend)|"
    r"guidelines\s+and\s+recommendations|can\s+be\s+found\s+on\s+the|http[s]?://|www\.|"
    r"copyright\s+©|all\s+rights\s+reserved|supplementary\s+information|clinicaltrials\.gov)",
    re.IGNORECASE,
)
_MITO_KW_RE = re.compile(
    r"(mitochondri|outer\s+membrane|inner\s+membrane|intermembrane|\bOMM\b|\bIMM\b|"
    r"TOMM|TOM20|TOM40|TOM70|TIMM|TIM23|VDAC|SDHA|cytochrome\s+c|\bCYCS\b|"
    r"OXPHOS|oxidative\s+phosphorylation|respirat|electron\s+transport|mitophag|apoptos|translocat|oxygen\s+(storage|transport|delivery|diffusion)|nitric\s+oxide)",
    re.IGNORECASE,
)
_ROLE_VERB_RE = re.compile(
    r"\b(binds?|binding|interacts?|interaction|regulates?|inhibits?|prevents?|promotes?|"
    r"catalyzes?|phosphorylates?|protects?|mediates?|facilitates?|modulates?|localizes?|"
    r"associates?|suppresses?|activates?|transports?|delivers?|scavenges?|maintains?|"
    r"controls?|couples?|enhances?|reduces?|impairs?|disrupts?|required\s+for|essential\s+for|plays\s+a\s+(key|critical|central|major)\s+role)\b",
    re.IGNORECASE,
)


def _is_noisy_paper(title: str, abstract: str, alias_re: re.Pattern, is_curated: bool = False) -> bool:
    """Filter out clinical guidelines, assay manuals, and off-topic papers."""
    if _NOISE_TITLE_RE.search(title or ""):
        return True
    if is_curated:
        return False
    in_title = bool(alias_re.search(title or ""))
    abs_hits = len(alias_re.findall(abstract or ""))
    # Must explicitly mention the protein in the title OR at least twice in the abstract
    if not in_title and abs_hits < 2:
        return True
    return False


def _extract_focused_highlights(title: str, abstract: str, alias_re: re.Pattern) -> list:
    """
    Extract 1-2 concise, protein-specific mechanistic highlights (45-280 chars)
    describing the target protein's functional or mitochondrial role in the paper.
    """
    clean_abs = _clean_text(abstract)
    if not clean_abs:
        return []

    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\(])", clean_abs)
    scored = []
    for s in sentences:
        s = s.strip()
        if len(s) < 42 or len(s) > 320:
            continue
        if _BOILERPLATE_SENT_RE.search(s):
            continue
        # Reject abbreviation/glossary dumps (high ratio of title-case/acronym words without verbs)
        words = s.split()
        if len(words) > 48:
            continue
        cap_ratio = sum(1 for w in words if w[:1].isupper()) / max(1, len(words))
        if cap_ratio > 0.45 and len(words) > 15:
            continue

        has_protein = bool(alias_re.search(s))
        has_mito = bool(_MITO_KW_RE.search(s))
        has_role = bool(_ROLE_VERB_RE.search(s))

        score = 0
        if has_protein:
            score += 6
        if has_mito:
            score += 4
        if has_role:
            score += 3
        if has_protein and has_mito:
            score += 4
        if has_protein and has_role:
            score += 2
        if score >= 7:
            scored.append((score, len(s), s))

    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen = []
    for _, _, s in scored:
        if len(s) > 275:
            s = s[:272].rsplit(" ", 1)[0].rstrip(",;:") + "..."
        chosen.append(s)
        if len(chosen) >= 2:
            break

    # Fallback: pick the single best sentence that explicitly mentions the protein
    if not chosen:
        for s in sentences:
            s = s.strip()
            if 40 <= len(s) <= 300 and alias_re.search(s) and not _BOILERPLATE_SENT_RE.search(s):
                if len(s) > 275:
                    s = s[:272].rsplit(" ", 1)[0].rstrip(",;:") + "..."
                chosen.append(s)
                break
    return chosen


def _reconstruct_openalex_abstract(inv_idx: dict) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    words = {}
    for word, pos_list in inv_idx.items():
        for pos in pos_list:
            words[pos] = word
    return " ".join(words[k] for k in sorted(words))


def _fetch_pubmed_by_ids(pmids: list, alias_re: re.Pattern, tag: str = "PubMed") -> list:
    """Fetch full title, journal, year, DOI, and abstract from NCBI PubMed E-utilities XML."""
    clean_ids = [str(p).strip() for p in pmids if str(p).strip().isdigit()]
    if not clean_ids:
        return []
    out = []
    try:
        r = requests.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
            params={"db": "pubmed", "id": ",".join(clean_ids[:8]), "retmode": "xml"},
            headers=HEADERS,
            timeout=6,
        )
        if not r.ok or not r.text.strip().startswith("<"):
            return []
        root = ET.fromstring(r.text)
        for art in root.findall(".//PubmedArticle"):
            pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
            title_el = art.find(".//Article/ArticleTitle")
            title = _clean_text("".join(title_el.itertext())) if title_el is not None else ""
            if not title:
                continue
            abs_parts = []
            for ab in art.findall(".//Article/Abstract/AbstractText"):
                txt = _clean_text("".join(ab.itertext()))
                if txt:
                    abs_parts.append(txt)
            abstract = " ".join(abs_parts)
            journal = _clean_text(art.findtext(".//Article/Journal/Title") or art.findtext(".//Article/Journal/ISOAbbreviation") or "PubMed")
            year = (
                art.findtext(".//Article/Journal/JournalIssue/PubDate/Year")
                or art.findtext(".//Article/Journal/JournalIssue/PubDate/MedlineDate")
                or ""
            )[:4]
            doi = ""
            for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
                if aid.attrib.get("IdType") == "doi" and aid.text:
                    doi = aid.text.strip()
                    break
            is_curated = "UniProt" in tag
            if _is_noisy_paper(title, abstract, alias_re, is_curated=is_curated):
                continue
            highlights = _extract_focused_highlights(title, abstract, alias_re)
            if not highlights and not is_curated:
                continue
            out.append({
                "title": title.rstrip("."),
                "journal": journal,
                "year": year,
                "cited_by": None,
                "pmid": pmid,
                "pmcid": "",
                "doi": doi,
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else (f"https://doi.org/{doi}" if doi else ""),
                "highlights": highlights,
                "relevance_tag": tag,
                "abstract_snippet": (abstract[:280] + "...") if abstract else "",
            })
    except Exception:
        pass
    return out


def _search_pubmed_focused(primary_term: str, gene: str, alias_re: re.Pattern, limit: int = 6) -> list:
    """Title-focused PubMed E-utilities search for protein + mitochondrial/functional studies."""
    try:
        if len(gene) >= 3 and gene.lower() != primary_term.lower():
            prot_q = f'("{primary_term}"[Title] OR "{gene}"[Title])'
        else:
            prot_q = f'"{primary_term}"[Title]'
        mito_q = '(mitochondri*[Title/Abstract] OR "outer membrane"[Title/Abstract] OR "inner membrane"[Title/Abstract] OR VDAC[Title/Abstract] OR TOMM[Title/Abstract] OR TIMM[Title/Abstract] OR "cytochrome c"[Title/Abstract] OR respiration[Title/Abstract] OR translocat*[Title/Abstract] OR apoptosis[Title/Abstract])'
        term = f'{prot_q} AND {mito_q} NOT ("practice guideline"[Publication Type] OR "guideline"[Title])'
        r = requests.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
            params={"db": "pubmed", "term": term, "retmax": limit, "sort": "relevance", "retmode": "json"},
            headers=HEADERS,
            timeout=5,
        )
        if r.ok:
            pmids = r.json().get("esearchresult", {}).get("idlist", [])
            if pmids:
                return _fetch_pubmed_by_ids(pmids, alias_re, tag="PubMed Title-Matched")
    except Exception:
        pass
    return []


def _search_openalex_focused(primary_term: str, alias_re: re.Pattern, limit: int = 6) -> list:
    """Relevance-ranked OpenAlex search requiring the target protein in the paper title."""
    papers = []
    try:
        r_oa = requests.get(
            "https://api.openalex.org/works",
            params={
                "filter": f"title.search:{primary_term},title_and_abstract.search:mitochondria|mitochondrial|VDAC|TOMM|TIMM|cytochrome|respiration|membrane,type:article",
                "per-page": limit + 4,
                "sort": "relevance_score:desc",
            },
            headers=HEADERS,
            timeout=5,
        )
        if r_oa.ok:
            for w in r_oa.json().get("results", []):
                title = _clean_text(w.get("title") or "")
                abs_txt = _clean_text(_reconstruct_openalex_abstract(w.get("abstract_inverted_index")))
                if not title or _is_noisy_paper(title, abs_txt, alias_re, is_curated=False):
                    continue
                highlights = _extract_focused_highlights(title, abs_txt, alias_re)
                if not highlights:
                    continue
                src = (w.get("primary_location") or {}).get("source") or {}
                journal = _clean_text(src.get("display_name") or "Peer-Reviewed Journal")
                doi_url = w.get("doi") or ""
                doi = doi_url.replace("https://doi.org/", "") if doi_url else ""
                pmid_url = (w.get("ids") or {}).get("pmid") or ""
                pmid = pmid_url.rstrip("/").split("/")[-1] if pmid_url else ""
                pub_url = doi_url or pmid_url or w.get("id") or ""
                papers.append({
                    "title": title.rstrip("."),
                    "journal": journal,
                    "year": str(w.get("publication_year") or ""),
                    "cited_by": w.get("cited_by_count") or 0,
                    "pmid": pmid,
                    "pmcid": "",
                    "doi": doi,
                    "url": pub_url,
                    "highlights": highlights,
                    "relevance_tag": "OpenAlex Title-Matched",
                    "abstract_snippet": (abs_txt[:280] + "...") if abs_txt else "",
                })
                if len(papers) >= limit:
                    break
    except Exception:
        pass
    return papers


def fetch_europepmc_literature(gene: str, protein_name: str = "", limit: int = 5, function_text: str = "") -> dict:
    """
    Precision 3-tier protein-focused literature miner:
      1. UniProt-curated PubMed IDs from Swiss-Prot function annotations (gold standard)
      2. PubMed E-utilities title-matched mitochondrial/functional studies (relevance sorted)
      3. OpenAlex title-matched studies (relevance sorted, excluding clinical/assay guidelines)
    Every highlight is strictly filtered to mention the target protein and its mechanistic role.
    """
    gene_clean = gene.strip()
    cache_key = f"lit_v2_{gene_clean.upper()}"
    cached = _cache_get(cache_key, max_age=86400 * 5)
    if cached is not None and cached.get("papers"):
        return cached

    primary_term, alias_re, _ = _build_protein_aliases(gene_clean, protein_name)
    uniprot_pmids = list(dict.fromkeys(re.findall(r"PubMed:(\d{6,9})", function_text or "")))[:4]

    # Run all 3 precision tiers concurrently
    with ThreadPoolExecutor(max_workers=3) as ex:
        f_up = ex.submit(_fetch_pubmed_by_ids, uniprot_pmids, alias_re, "UniProt-Curated Function") if uniprot_pmids else None
        f_pm = ex.submit(_search_pubmed_focused, primary_term, gene_clean, alias_re, limit + 2)
        f_oa = ex.submit(_search_openalex_focused, primary_term, alias_re, limit + 2)

        up_papers = f_up.result() if f_up else []
        pm_papers = f_pm.result()
        oa_papers = f_oa.result()

    # Merge & deduplicate (by PMID, DOI, or normalized title) prioritizing PubMed Title-Matched -> OpenAlex Title-Matched -> UniProt-Curated
    # Score papers that mention BOTH the protein and mitochondrial terms in highlights highest
    merged = []
    seen_keys = set()
    for p in pm_papers + oa_papers + up_papers:
        k_pmid = f"pmid:{p['pmid']}" if p.get("pmid") else ""
        k_doi = f"doi:{p['doi'].lower()}" if p.get("doi") else ""
        k_title = f"t:{re.sub(r'[^a-z0-9]', '', p['title'].lower())[:60]}"
        if (k_pmid and k_pmid in seen_keys) or (k_doi and k_doi in seen_keys) or (k_title in seen_keys):
            continue
        if k_pmid:
            seen_keys.add(k_pmid)
        if k_doi:
            seen_keys.add(k_doi)
        seen_keys.add(k_title)

        hl_joined = " ".join(p.get("highlights", []))
        rank = 0
        if alias_re.search(p["title"]):
            rank += 5
        if _MITO_KW_RE.search(p["title"]):
            rank += 4
        if _MITO_KW_RE.search(hl_joined):
            rank += 3
        if p.get("relevance_tag") == "UniProt-Curated Function":
            rank += 2
        if p.get("highlights"):
            rank += 2
        merged.append((rank, p))

    merged.sort(key=lambda x: -x[0])
    papers = [p for _, p in merged[:limit]]
    source = "pubmed_openalex_focused" if papers else "offline_links_only"

    q_enc = urllib.parse.quote(f'"{primary_term}" mitochondria')
    q_plain = urllib.parse.quote(primary_term)
    external_portals = {
        "uniprot_search": f"https://www.uniprot.org/uniprotkb?query={q_plain}",
        "rcsb_pdb": f"https://www.rcsb.org/search?request=%7B%22query%22%3A%7B%22type%22%3A%22terminal%22%2C%22service%22%3A%22full_text%22%2C%22parameters%22%3A%7B%22value%22%3A%22{q_plain}%22%7D%7D%7D",
        "sciencedirect_elsevier": f"https://www.sciencedirect.com/search?qs={q_enc}",
        "pubmed": f"https://pubmed.ncbi.nlm.nih.gov/?term={q_enc}",
        "researchgate": f"https://www.researchgate.net/search/publication?q={q_enc}",
        "thermofisher": f"https://www.thermofisher.com/search/results?query={q_plain}",
        "europepmc": f"https://europepmc.org/search?query={q_enc}",
    }

    out = {
        "gene": gene_clean,
        "query_term": primary_term,
        "papers": papers,
        "source": source,
        "portals": external_portals,
    }
    if papers:
        _cache_set(cache_key, out)
    return out


def synthesize_scientific_conclusion(
    gene: str,
    uniprot_record: dict,
    classification: dict,
    deeploc: dict,
    targetp: dict,
    deepmito: dict,
    compartments: dict,
    quickgo: dict,
    mitocarta: dict,
    core_links: list,
    literature: dict,
    pdb_structures: list,
) -> dict:
    """
    Produce an explicit structured conclusion answering:
    1. Is it a Non-Canonical Mitochondrial Protein, Canonical, or Non-Mitochondrial?
    2. Does it have Dual Localization (Mitochondria + another compartment)?
    3. What is its General Function (UniProt + PDB)?
    4. Does literature show an OMM or IMM mitochondrial role/mechanism?
    """
    cat = classification["category"]
    badge = classification["badge"]
    dl_probs = deeploc.get("probabilities", {})
    mito_prob = dl_probs.get("Mitochondrion", 0.0)
    other_locs = [(k.replace("_", " "), v) for k, v in dl_probs.items() if k != "Mitochondrion" and v >= 0.25]
    other_locs.sort(key=lambda x: -x[1])

    # Dual localization judgment
    uniprot_locs = uniprot_record.get("subcellular_locations", [])
    uniprot_locs_l = " ".join(uniprot_locs).lower()
    has_other_loc = bool(other_locs) or any(
        w in uniprot_locs_l for w in ("cytoplasm", "cytosol", "nucleus", "sarcoplasm", "cell membrane", "endoplasmic", "secreted")
    )
    lit_mentions_mito = any(
        "mitochondri" in h.lower() or "outer membrane" in h.lower() or "inner membrane" in h.lower()
        for p in literature.get("papers", [])
        for h in p.get("highlights", [])
    )
    has_mito_evidence = (
        mitocarta.get("in_mitocarta3")
        or "mitochondri" in uniprot_locs_l
        or compartments.get("mitochondrion_confidence", 0) >= 2.5
        or quickgo.get("mito_evidence_score", 0) >= 0.25
        or mito_prob >= 0.30
        or len(core_links) > 0
        or lit_mentions_mito
    )

    if badge == "canonical" and not has_other_loc:
        dual_status = "Tidak (Khusus Mitokondria Kanonik)"
        dual_detail = f"Terlokalisasi primer di mitokondria ({deepmito['predicted_compartment']}) tanpa bukti kuat residensi di kompartemen lain."
    elif has_mito_evidence and has_other_loc:
        top_other = ", ".join(f"{k} ({v:.2f})" for k, v in other_locs[:2]) or ", ".join(uniprot_locs[:2])
        dual_status = "Ya — Berpeluang Kuat Dual-Localization (Mitokondria + Kompartemen Lain)"
        dual_detail = (
            f"Memiliki lokalisasi primer/sekunder di {top_other} (UniProt: {', '.join(uniprot_locs[:3]) or 'Cytosol/Nucleus'}), "
            f"namun berasosiasi/bertranslokasi ke mitokondria ({deepmito['predicted_compartment']}) melalui mekanisme non-kanonik/stres "
            f"(TargetP mTP = {targetp['mTP']}, DeepLoc Mito = {mito_prob:.2f}, COMPARTMENTS = {compartments['mitochondrion_confidence']}/5)."
        )
    else:
        dual_status = "Tidak Terbukti Dual-Localization ke Mitokondria"
        dual_detail = f"Dominan berada di {deeploc['primary_localization']} tanpa sinyal target mitokondria atau interaksi inti mitokondria yang signifikan."

    # OMM vs IMM working requirement based on literature & core partners
    partner_names = {c["partner"] for c in core_links}
    lit_text_all = " ".join(
        [uniprot_record.get("function_text", ""), uniprot_locs_l]
        + [h for p in literature.get("papers", []) for h in p.get("highlights", [])]
    ).lower()

    omm_signals = []
    imm_signals = []
    if partner_names & {"TOMM40", "TOMM20", "TOMM22", "TOMM70", "VDAC1"} or "outer membrane" in lit_text_all or "omm" in lit_text_all or "vdac" in lit_text_all:
        omm_signals.append(
            f"Outer Mitochondrial Membrane (OMM): berinteraksi/bekerja pada antarmuka OMM (partner: {', '.join(sorted(partner_names & {'TOMM40','TOMM20','TOMM22','TOMM70','VDAC1'})) or 'antarmuka membran luar berdasarkan literatur'})."
        )
    if partner_names & {"TIMM23", "TIMM22", "TIMM17A", "SDHA", "CYCS"} or "inner membrane" in lit_text_all or "imm" in lit_text_all or "respiratory" in lit_text_all or "cytochrome c" in lit_text_all:
        imm_signals.append(
            f"Inner Mitochondrial Membrane (IMM) / IMS: terlibat dengan kompleks IMM/IMS (partner: {', '.join(sorted(partner_names & {'TIMM23','TIMM22','TIMM17A','SDHA','CYCS'})) or 'rantai respirasi/matriks berdasarkan literatur'})."
        )

    if omm_signals or imm_signals:
        membrane_role = " ".join(omm_signals + imm_signals)
    else:
        membrane_role = (
            f"Belum ada bukti kuat keharusan kerja di OMM/IMM; prediksi DeepMito mengarah ke {deepmito['predicted_compartment']} dengan skor rendah."
        )

    general_func = uniprot_record.get("function_text") or classification.get("literature_classification") or "Lihat entri UniProtKB terkait."

    return {
        "protein": gene,
        "uniprot_id": uniprot_record.get("uniprot_id"),
        "final_classification": cat,
        "badge": badge,
        "dual_localization_status": dual_status,
        "dual_localization_detail": dual_detail,
        "general_function": general_func,
        "omm_imm_requirement": membrane_role,
        "pdb_count": len(pdb_structures),
        "paper_count": len(literature.get("papers", [])),
    }
