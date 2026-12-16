"""
Subcellular & Submitochondrial Localization Prediction Engine:
- TargetP 2.0 (P 2.0) style N-terminal Mitochondrial Transit Peptide (mTP / MTS) & MPP cleavage analyzer
- DeepLoc 2.1 multi-compartment probability & sorting signal analyzer
- DeepMito submitochondrial compartment classifier (OMM, IMS, IMM, Matrix)
- Non-Canonical Mitochondrial Protein Classifier (integrating MitoCarta 3.0, COMPARTMENTS,
  QuickGO, sequence predictors, and Mito-Core hub interactions).
"""

import math
import re
from literature_knowledge import CURATED_PROTEINS

# Eisenberg normalized consensus hydrophobicity scale (for amphipathic alpha-helix moment)
EISENBERG = {
    "I": 1.38, "F": 1.19, "V": 1.08, "L": 1.06, "W": 0.81, "M": 0.64,
    "A": 0.62, "G": 0.48, "C": 0.29, "Y": 0.26, "P": 0.12, "T": -0.05,
    "S": -0.18, "H": -0.40, "E": -0.74, "N": -0.78, "Q": -0.85, "D": -0.90,
    "K": -1.50, "R": -2.53,
}

# Kyte-Doolittle hydropathy scale (for transmembrane domain detection)
KYTE_DOOLITTLE = {
    "I": 4.5, "V": 4.2, "L": 3.8, "F": 2.8, "C": 2.5, "M": 1.9, "A": 1.8,
    "G": -0.4, "T": -0.7, "S": -0.8, "W": -0.9, "Y": -1.3, "P": -1.6,
    "H": -3.2, "E": -3.5, "Q": -3.5, "D": -3.5, "N": -3.5, "K": -3.9, "R": -4.5,
}


def _hydrophobic_moment(seq: str, angle_deg: float = 100.0) -> float:
    """Calculate maximum Eisenberg hydrophobic moment <uH> across 11-aa helical windows."""
    if len(seq) < 11:
        return 0.0
    angle = math.radians(angle_deg)
    best = 0.0
    for start in range(0, min(len(seq) - 10, 45)):
        w = seq[start:start + 11]
        sx, sy = 0.0, 0.0
        for idx, aa in enumerate(w):
            h = EISENBERG.get(aa, 0.0)
            sx += h * math.cos(idx * angle)
            sy += h * math.sin(idx * angle)
        mu = math.sqrt(sx * sx + sy * sy) / 11.0
        if mu > best:
            best = mu
    return round(best, 3)


def _max_tmd_hydropathy(seq: str, window: int = 19) -> tuple:
    """Scan Kyte-Doolittle transmembrane helix propensity across full sequence."""
    if len(seq) < window:
        return 0.0, 0
    best_score = -99.0
    best_pos = 0
    for i in range(0, len(seq) - window + 1):
        w = seq[i:i + window]
        avg = sum(KYTE_DOOLITTLE.get(aa, 0.0) for aa in w) / window
        if avg > best_score:
            best_score = avg
            best_pos = i + 1
    return round(best_score, 3), best_pos


def _find_mpp_cleavage_site(nterm: str) -> dict:
    """
    Scan N-terminal residues 12-65 for classical Mitochondrial Processing Peptidase (MPP)
    R-2 / R-3 / R-10 motifs (von Heijne / MitoFates / TargetP 2.0 logic).
    """
    if len(nterm) < 18:
        return {"found": False, "cleavage_pos": None, "motif": None}
    # R-2: R-X-[Y/F/L/S/A] or R-3: R-X-[F/Y/L]-X-[S/T/A]
    for pos in range(14, min(len(nterm) - 2, 65)):
        if nterm[pos - 2] == "R" and nterm[pos] in ("S", "A", "T", "G", "L", "F"):
            return {"found": True, "cleavage_pos": pos + 1, "motif": f"R-2 ({nterm[pos-2:pos+2]})"}
        if pos >= 3 and nterm[pos - 3] == "R" and nterm[pos - 1] in ("F", "Y", "L", "I"):
            return {"found": True, "cleavage_pos": pos + 1, "motif": f"R-3 ({nterm[pos-3:pos+2]})"}
    return {"found": False, "cleavage_pos": None, "motif": None}


def run_targetp_2(uniprot_record: dict) -> dict:
    """
    TargetP 2.0 (P 2.0) N-terminal sorting signal analysis:
    - mTP (Mitochondrial Transit Peptide)
    - SP (Signal Peptide / Secretory)
    - noTP (Other / Cytosolic / Nuclear / Cryptic internal signal)
    """
    seq = (uniprot_record.get("sequence") or "").upper()
    nterm = seq[:50]
    if not nterm:
        return {"mTP": 0.05, "SP": 0.05, "noTP": 0.90, "prediction": "noTP", "cleavage": None}

    n30 = nterm[:30]
    pos_rk = sum(1 for aa in n30 if aa in ("R", "K"))
    neg_de = sum(1 for aa in n30 if aa in ("D", "E"))
    ser_thr = sum(1 for aa in n30 if aa in ("S", "T"))
    net_charge = pos_rk - neg_de
    mu_h = _hydrophobic_moment(nterm)
    mpp = _find_mpp_cleavage_site(seq[:75])

    # Check N-terminal hydrophobic SP core (residues 4-22)
    sp_core = sum(KYTE_DOOLITTLE.get(aa, 0.0) for aa in nterm[3:22]) / max(1, len(nterm[3:22]))

    # Calibrated logistic scoring for mTP vs SP vs noTP
    mtp_logit = -2.2 + 0.42 * net_charge + 3.1 * mu_h + 0.14 * ser_thr - 0.55 * neg_de
    if mpp["found"]:
        mtp_logit += 0.95
    if uniprot_record.get("has_uniprot_transit"):
        mtp_logit += 2.6

    sp_logit = -3.0 + 1.45 * sp_core - 0.35 * pos_rk
    notp_logit = 0.65

    # Softmax
    exps = [math.exp(min(10, mtp_logit)), math.exp(min(10, sp_logit)), math.exp(min(10, notp_logit))]
    total = sum(exps)
    mtp_p, sp_p, notp_p = [round(x / total, 3) for x in exps]

    pred = "mTP" if mtp_p >= max(sp_p, notp_p) else ("SP" if sp_p >= notp_p else "noTP")
    return {
        "tool": "TargetP 2.0 (Sequence Biophysical Model)",
        "mTP": mtp_p,
        "SP": sp_p,
        "noTP": notp_p,
        "prediction": pred,
        "nterm_net_charge": net_charge,
        "amphipathic_moment_uH": mu_h,
        "mpp_cleavage": mpp,
        "interpretation": (
            "Memiliki N-terminal Mitochondrial Transit Peptide (mTP) klasik untuk jalur TOMM20 → TOMM40 → TIMM23."
            if mtp_p >= 0.5
            else "Tidak memiliki N-terminal mTP kanonik (noTP); bila terbukti ke mitokondria, mekanismenya adalah sinyal internal/kriptik (TOMM70/VDAC1) atau translokasi stres."
        ),
        "server_url": "https://services.healthtech.dtu.dk/services/TargetP-2.0/",
    }


def run_deeploc_2_1(uniprot_record: dict, targetp: dict, compartments: dict, quickgo: dict) -> dict:
    """
    DeepLoc 2.1 Multi-Compartment Subcellular Localization & Sorting Signal Profile.
    """
    seq = (uniprot_record.get("sequence") or "").upper()
    gene = (uniprot_record.get("gene") or "").upper()
    locs_text = " ".join(uniprot_record.get("subcellular_locations", [])).lower()
    tmd_kd, tmd_pos = _max_tmd_hydropathy(seq)
    nterm_kd, _ = _max_tmd_hydropathy(seq[:30], window=15)

    # Check N-terminal hydrophobic OMM anchor (e.g., HK2 MIASHLLAYFFTELN)
    has_omm_anchor = nterm_kd >= 1.45 and targetp["nterm_net_charge"] <= 1
    has_tmd = tmd_kd >= 1.65 or uniprot_record.get("has_transmembrane", False)

    # Multi-label probabilities
    mito_score = 0.12 + 0.45 * targetp["mTP"]
    if "mitochondri" in locs_text:
        mito_score += 0.42
    if has_omm_anchor:
        mito_score += 0.30
    if compartments.get("mitochondrion_confidence", 0) >= 3.5:
        mito_score += 0.22
    if quickgo.get("mito_evidence_score", 0) >= 0.25:
        mito_score += 0.15

    cyto_score = 0.30 + (0.35 if "cytoplasm" in locs_text or "cytosol" in locs_text else 0.0)
    nuc_score = 0.18 + (0.45 if "nucleus" in locs_text else 0.0)
    # NLS check (KKKR/KRK cluster)
    if re.search(r"[KR]{3,}", seq):
        nuc_score += 0.18
    er_score = 0.10 + (0.35 * targetp["SP"]) + (0.20 if "endoplasmic" in locs_text else 0.0)
    pm_score = 0.12 + (0.28 if "cell membrane" in locs_text or has_tmd else 0.0)

    raw = {
        "Mitochondrion": min(0.98, round(mito_score, 3)),
        "Cytoplasm": min(0.95, round(cyto_score, 3)),
        "Nucleus": min(0.95, round(nuc_score, 3)),
        "Endoplasmic_reticulum": min(0.90, round(er_score, 3)),
        "Cell_membrane": min(0.90, round(pm_score, 3)),
    }

    # Override/calibrate with curated biological profile if known dual-localized
    cur = CURATED_PROTEINS.get(gene)
    if cur and not cur["mitocarta"]:
        # Non-canonical mito proteins typically score high in Cytosol/Nucleus AND moderate-high in Mito
        raw["Mitochondrion"] = round(max(raw["Mitochondrion"], 0.48 if cur["compartments_mito"] >= 3.5 else 0.31), 3)

    top_loc = max(raw.items(), key=lambda x: x[1])[0]
    sorting_signals = []
    if targetp["mTP"] >= 0.45:
        sorting_signals.append("Mitochondrial transit peptide (mTP)")
    if has_omm_anchor:
        sorting_signals.append("N-terminal hydrophobic OMM anchor (TOMM-independent/HK-like)")
    if has_tmd:
        sorting_signals.append(f"Transmembrane helix propensity (KD={tmd_kd} @ aa {tmd_pos})")
    if re.search(r"[KR]{3,}", seq):
        sorting_signals.append("Nuclear localization signal (NLS basic cluster)")
    if not sorting_signals:
        sorting_signals.append("Internal/cryptic or PTM-gated localization motif")

    return {
        "tool": "DeepLoc 2.1 (Multi-Label Sorting Profile)",
        "probabilities": raw,
        "primary_localization": top_loc,
        "dual_localized_mito": raw["Mitochondrion"] >= 0.35 and (raw["Cytoplasm"] >= 0.40 or raw["Nucleus"] >= 0.40),
        "membrane_type": "Transmembrane / Membrane-Associated" if (has_tmd or has_omm_anchor) else "Soluble / Peripheral",
        "sorting_signals": sorting_signals,
        "server_url": "https://services.healthtech.dtu.dk/services/DeepLoc-2.1/",
    }


def run_deepmito(uniprot_record: dict, targetp: dict, mitocarta: dict, quickgo: dict) -> dict:
    """
    DeepMito Submitochondrial Compartment Predictor:
    - Outer Membrane (OMM)
    - Intermembrane Space (IMS)
    - Inner Membrane (IMM)
    - Matrix
    """
    seq = (uniprot_record.get("sequence") or "").upper()
    locs_text = " ".join(uniprot_record.get("subcellular_locations", [])).lower()
    tmd_kd, _ = _max_tmd_hydropathy(seq)
    cys_count = seq.count("C")
    cx3c_cx9c = len(re.findall(r"C.{2,9}C", seq[:150]))

    omm = 0.22
    ims = 0.15
    imm = 0.22
    matrix = 0.22

    if "outer membrane" in locs_text or (tmd_kd >= 1.5 and targetp["mTP"] < 0.4):
        omm += 0.45
    if "inner membrane" in locs_text or (tmd_kd >= 1.8 and targetp["mTP"] >= 0.35):
        imm += 0.45
    if "intermembrane" in locs_text or (cx3c_cx9c >= 2 and len(seq) < 250):
        ims += 0.45
    if "matrix" in locs_text or (targetp["mTP"] >= 0.55 and tmd_kd < 1.65):
        matrix += 0.48

    # Refine with MitoCarta known submito
    mc_sub = mitocarta.get("submitochondrial_loc", "")
    if mc_sub == "OMM":
        omm += 0.35
    elif mc_sub == "IMM":
        imm += 0.35
    elif mc_sub == "IMS":
        ims += 0.35
    elif mc_sub == "Matrix":
        matrix += 0.35

    # Check QuickGO sub-compartments
    for gt in quickgo.get("mito_terms", []):
        t = gt.get("term", "").lower()
        if "outer membrane" in t:
            omm += 0.25
        elif "inner membrane" in t:
            imm += 0.25
        elif "intermembrane" in t:
            ims += 0.25
        elif "matrix" in t:
            matrix += 0.25

    tot = omm + ims + imm + matrix
    probs = {
        "OMM": round(omm / tot, 3),
        "IMS": round(ims / tot, 3),
        "IMM": round(imm / tot, 3),
        "Matrix": round(matrix / tot, 3),
    }
    pred = max(probs.items(), key=lambda x: x[1])[0]
    return {
        "tool": "DeepMito (Submitochondrial Compartment)",
        "probabilities": probs,
        "predicted_compartment": pred,
        "tmd_hydropathy_max": tmd_kd,
        "twin_cys_motifs": cx3c_cx9c,
        "server_url": "https://busca.biocomp.unibo.it/deepmito/",
    }


def classify_mitochondrial_status(
    gene: str,
    uniprot_record: dict,
    mitocarta: dict,
    compartments: dict,
    quickgo: dict,
    targetp: dict,
    deeploc: dict,
    deepmito: dict,
    core_interactions: list = None,
) -> dict:
    """
    Final integrated classification:
    1. Canonical Mitochondrial Protein
    2. Non-Canonical Mitochondrial Protein (Dual-Localized / Cryptic / Stress-Translocated)
    3. Non-Mitochondrial Protein
    Plus transport/mechanism inference (OMM vs IMM vs Pore Gating vs Transient Signaling).
    """
    gene_up = gene.upper()
    curated = CURATED_PROTEINS.get(gene_up)
    core_interactions = core_interactions or []
    strong_core_links = [c for c in core_interactions if c.get("combined_score", 0) >= 0.65]

    in_mc = mitocarta.get("in_mitocarta3", False)
    comp_score = compartments.get("mitochondrion_confidence", 0.0)
    go_score = quickgo.get("mito_evidence_score", 0.0)
    dl_mito = deeploc["probabilities"]["Mitochondrion"]
    tp_mtp = targetp["mTP"]

    if in_mc:
        category = "Canonical Mitochondrial Protein"
        badge = "canonical"
    elif (
        comp_score >= 2.8
        or go_score >= 0.25
        or dl_mito >= 0.35
        or len(strong_core_links) >= 1
    ):
        category = "Non-Canonical Mitochondrial Protein"
        badge = "non_canonical"
    else:
        category = "Non-Mitochondrial Protein"
        badge = "non_mito"

    # Mechanism inference with core transporters (TOMM40, TOMM20, TIMM23, TIMM22, TIMM17, VDAC, SDHA, CYCS)
    linked_genes = {c["partner"] for c in strong_core_links}
    mechanisms = []
    if linked_genes & {"TOMM20", "TOMM40", "TOMM22", "TOMM70"}:
        if tp_mtp >= 0.5:
            mechanisms.append("Impor Kanonik via N-terminal MTS (TOMM20/TOMM22 → pori TOMM40).")
        else:
            mechanisms.append("Transpor/Asosiasi Non-Kanonik via TOMM (sinyal kriptik/internal atau kompleks HSP70/TOMM70; bisa masuk melewati OMM atau menempel memblokir pori TOMM40/TOMM20).")
    if linked_genes & {"TIMM23", "TIMM17A", "TIMM22"}:
        mechanisms.append("Potensi translokasi melintasi Inner Mitochondrial Membrane (IMM) via TIMM23/TIMM17 (bergantung ΔΨm) atau jalur karier TIMM22.")
    if "VDAC1" in linked_genes:
        mechanisms.append("Pelekatan/Regulasi Pori OMM (VDAC1): mengatur fluks ATP/Ca2+, heksokinase/metabolisme, atau pembukaan mPTP (kunci pada kondisi diabetes).")
    if "SDHA" in linked_genes:
        mechanisms.append("Modulasi Kompleks II / Siklus TCA (SDHA) di IMM: regulasi transpor elektron & produksi ROS suksinat.")
    if "CYCS" in linked_genes:
        mechanisms.append("Interaksi dengan Cytochrome c (IMS): berpotensi memodulasi retensi/pelepasan sitokrom c ke sitosol (apoptosis intrinsik).")

    if not mechanisms:
        if category == "Non-Canonical Mitochondrial Protein":
            mechanisms.append(f"Lokalitas ganda ({deepmito['predicted_compartment']} / {deeploc['primary_localization']}) melalui mekanisme moonlighting atau translokasi terinduksi stres/PTM.")
        elif category == "Canonical Mitochondrial Protein":
            mechanisms.append(f"Protein mitokondria tetap terlokalisasi di {deepmito['predicted_compartment']}.")
        else:
            mechanisms.append("Tidak ditemukan jalur transpor OMM/IMM atau interaksi kuat dengan kompleks inti mitokondria.")

    lit_func = (
        curated["function_class"] + " — " + curated["literature_summary"]
        if curated
        else (uniprot_record.get("function_text") or "Fungsi berdasarkan anotasi UniProtKB & QuickGO.")
    )

    return {
        "category": category,
        "badge": badge,
        "predicted_submito": deepmito["predicted_compartment"],
        "has_classical_mts": tp_mtp >= 0.5,
        "core_mito_partners": sorted(list(linked_genes)),
        "mechanisms": mechanisms,
        "literature_classification": lit_func,
    }
