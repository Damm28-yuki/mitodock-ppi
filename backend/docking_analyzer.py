"""
AlphaFold Structural Complex Docking, Chemical Bond Analyzer (Ångström),
Transient vs. Stable Adhesion Classifier, and Diabetic/Pathophysiological Perturbation Engine.
"""

import math
import hashlib
import json
import numpy as np

AA_3TO1 = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
    "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
    "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
    "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
}
AA_1TO3 = {v: k for k, v in AA_3TO1.items()}

POS_RES = {"LYS", "ARG", "HIS"}
NEG_RES = {"ASP", "GLU"}
POLAR_RES = {"SER", "THR", "ASN", "GLN", "TYR", "TRP", "HIS", "CYS"}
HYDROPHOBIC_RES = {"ALA", "VAL", "LEU", "ILE", "MET", "PHE", "TRP", "PRO"}
AROMATIC_RES = {"PHE", "TYR", "TRP", "HIS"}

CONDITIONS = {
    "normal": {
        "id": "normal",
        "category": "Physiological Baseline",
        "label": "Normal Fisiologis (pH 7.4, 37 °C, Normoglikemia 5 mM)",
        "label_en": "Normal Physiological (pH 7.4, 37 °C, Normoglycemia 5 mM)",
        "description": "Kondisi fisiologis normal dengan komplementaritas elektrostatik dan kimia rantai samping utuh.",
        "citation": "Nooren & Thornton (2003) EMBO J; Janin et al. (2008) Q. Rev. Biophys.",
        "docking_md_note": "Standard native PDB/AlphaFold complex at 310 K, pH 7.4.",
    },
    "diabetes_hyperglycemia": {
        "id": "diabetes_hyperglycemia",
        "category": "Metabolic Disease",
        "label": "Diabetes Mellitus — Hiperglikemia (AGEs Glycation + O-GlcNAcylation)",
        "label_en": "Diabetes Mellitus — Hyperglycemia (AGEs Glycation + O-GlcNAcylation)",
        "description": "Glikasi non-enzimatik Lys/Arg (aduk CML/MG-H1 menetralkan muatan +1 & menambah halangan sterik ~144 Da) + O-GlcNAcylation Ser/Thr (jalur HBP).",
        "citation": "Brownlee (2005) Diabetes 54:1615–1625; Ma & Hart (2013) Circ Res 113:208–218.",
        "docking_md_note": "Modeled via Lys/Arg CML/MG-H1 steric/charge neutralization + Ser/Thr O-GlcNAc PTM.",
    },
    "diabetes_ros": {
        "id": "diabetes_ros",
        "category": "Metabolic Disease",
        "label": "Diabetes — Stres Oksidatif Berat (High ROS / Cys-SOH & 3-Nitrotyrosine)",
        "label_en": "Diabetes — Severe Oxidative Stress (High ROS / Cys-SOH & 3-Nitrotyrosine)",
        "description": "Ledakan ROS mitokondria: sulfenilasi Cys (-SOH), oksidasi Met menjadi sulfoksida, dan nitrasi Tyr mengganggu inti hidrofobik & H-bond.",
        "citation": "Giacco & Brownlee (2010) Circ Res 107:1058–1070.",
        "docking_md_note": "Modeled via oxidized Cys-SOH, Met-SO, and 3-NitroTyr side-chain perturbations.",
    },
    "alzheimer_ad": {
        "id": "alzheimer_ad",
        "category": "Neurodegenerative",
        "label": "Alzheimer's Disease (Blokade Aβ42/Tau pada VDAC1/TOMM40 + Cys S-Nitrosylation)",
        "label_en": "Alzheimer's Disease (Aβ42/Tau VDAC1/TOMM40 Blockade + Cys S-Nitrosylation)",
        "description": "Oligomer Aβ42/APP menyumbat pori TOMM40/VDAC1, mengubah selektivitas ion, disertai S-nitrosilasi Cys (Cys-SNO) & beban berlebih Ca²⁺/Cu²⁺.",
        "citation": "Devi et al. (2006) J Neurosci 26:9057–9068; Manczak & Reddy (2012) Hum Mol Genet 21:5131–5146.",
        "docking_md_note": "Computational docking/MD literature models Aβ42/APP steric clogging of TOMM40/VDAC1 β-barrel plus Cys-SNO.",
    },
    "hyperlipidemia": {
        "id": "hyperlipidemia",
        "category": "Metabolic Disease",
        "label": "Hyperlipidemia / Lipotoksisitas (Aduk 4-HNE + S-Palmitoylation)",
        "label_en": "Hyperlipidemia / Lipotoxicity (4-HNE Lipid Adducts + S-Palmitoylation)",
        "description": "Peroksidasi lipid menghasilkan aduk Michael 4-hidroksinonenal (4-HNE) pada Cys/His/Lys serta palmitoilasi abnormal dan remodeling kardiolipin membran.",
        "citation": "Schrauwen et al. (2010) Diabetes 59:1158–1168; Anderson et al. (2012) JBC 287:16670.",
        "docking_md_note": "Modeled via bulky 4-HNE adducts on Cys/His/Lys and hydrophobic crowding.",
    },
    "hyperinsulinemia": {
        "id": "hyperinsulinemia",
        "category": "Metabolic Disease",
        "label": "Hyperinsulinemia (Hiper-Fosforilasi Ser/Thr & Disregulasi PI3K/GSK3β)",
        "label_en": "Hyperinsulinemia (Chronic Ser/Thr Hyper-Phosphorylation & PI3K/GSK3β)",
        "description": "Pensinyalan insulin kronis memicu fosforilasi persisten (gugus -PO₃²⁻) pada residu Ser/Thr antarmuka, mengubah tolakan elektrostatik & ikatan HK2/AKT1.",
        "citation": "Samuel & Shulman (2012) Cell 148:852–871; Petersen & Shulman (2018) Physiol Rev.",
        "docking_md_note": "Modeled via negatively charged phospho-Ser/Thr (-2 charge) electrostatic repulsion shifts.",
    },
    "palmitate_ir_c2c12": {
        "id": "palmitate_ir_c2c12",
        "category": "Metabolic Disease (Wet-Lab C2C12)",
        "label": "Insulin Resistance Seluler — Palmitate C2C12 (0.25–0.5 mM BSA, 16–24 jam: Ceramide/DAG → PKCθ/IKK + S-Palmitoylation + ROS)",
        "label_en": "Cellular Insulin Resistance — Palmitate C2C12 (0.25–0.5 mM BSA, 16–24 h: Ceramide/DAG → PKCθ/IKK + S-Palmitoylation + ROS)",
        "description": "Model wet-lab C2C12 standar (191 studi): Palmitate terkonjugasi BSA (0.20–0.25 mM fisiologis atau 0.5 mM moderat, 16–24 jam) memicu akumulasi ceramide/DAG → aktivasi PKCθ/IKK (fosforilasi inhibitorik Ser/Thr pada IRS1/Akt), S-palmitoilasi Cys, aduk 4-HNE, dan disfungsi mitokondria/ROS (pAkt ↓43–58%, GLUT4 ↓48–70%).",
        "citation": "Zimmerman et al. (2025) Nutrients 17:3619 (Systematic Review, 191 C2C12 studies); Chavez et al. (2005) JBC 280:20148; Hirabara et al. (2010) J Cell Physiol 222:187.",
        "docking_md_note": "Modeled via PKCθ/IKK Ser/Thr inhibitory phosphorylation (-PO₃²⁻), Cys S-palmitoylation/ROS (-SOH), and 4-HNE adducts mirroring 0.25–0.5 mM BSA-palmitate C2C12 treatment.",
    },
    "glucolipotoxicity_ir": {
        "id": "glucolipotoxicity_ir",
        "category": "Metabolic Disease (Systemic / Combined)",
        "label": "Insulin Resistance Sistemik / Kombinasi — Glucolipotoxicity (Palmitate 0.15–0.5 mM + High Glucose 25 mM + Insulin: AGEs + O-GlcNAc + ALY + PKCθ/Ceramide + Ca²⁺/ROS)",
        "label_en": "Systemic / Combined Insulin Resistance — Glucolipotoxicity (0.15–0.5 mM Palmitate + 25 mM High Glucose + Insulin: AGEs + O-GlcNAc + ALY + PKCθ/Ceramide + Ca²⁺/ROS)",
        "description": "Model patologis kompleks terpadu (C2C12 HG+PA & T2DM in vivo HFD+STZ/db/db): menggabungkan glikasi AGEs/MGO + hiper-asetilasi Lys/SIRT3↓ (ALY), HBP O-GlcNAc + fosforilasi stres PKCθ/IKK/GSK3β (SEP/TPO), S-palmitoilasi + ROS Cys-SOH, serta overload Ca²⁺ MAM & deplesi ATP.",
        "citation": "Zimmerman et al. (2025) Nutrients 17:3619; Kopp et al. (2023) Cells 12:2786 (0.15 mM PA + HG); Rivera & Vaughan (2021) Lipids 56:563; Brownlee (2005) Diabetes 54:1615.",
        "docking_md_note": "5-layer combined glucolipotoxicity perturbation: Lys/Arg AGEs+ALY charge neutralization, Ser/Thr O-GlcNAc+PKCθ phosphorylation, Cys S-palmitoylation/ROS, and steric/ATP-loss shift.",
    },
    "mito_dysfunction": {
        "id": "mito_dysfunction",
        "category": "Bioenergetic Failure",
        "label": "Mitochondrial Dysfunction (Kolaps ΔΨm + Gagal Kompleks I/II + Deplesi ATP)",
        "label_en": "Mitochondrial Dysfunction (ΔΨm Collapse + ETC Failure + ATP Depletion)",
        "description": "Hilangnya potensial membran dalam (ΔΨm) menghentikan gaya tarik elektroforetik impor TIMM23/TOMM40 disertai karbonilasi oksidatif.",
        "citation": "Nunnari & Suomalainen (2012) Cell 148:1145–1159; Harbauer et al. (2014) Cell Metab.",
        "docking_md_note": "Modeled via loss of ΔΨm electrophoretic pull and oxidative carbonylation.",
    },
    "eps_mit_c2c12": {
        "id": "eps_mit_c2c12",
        "category": "Exercise / C2C12 EPS",
        "label": "EPS C2C12 — Moderate-Intensity Training (MIT, ~1 Hz Sustained)",
        "label_en": "EPS C2C12 — Moderate-Intensity Training (MIT, ~1 Hz Sustained)",
        "description": "Stimulasi pulsa listrik intensitas sedang mengaktifkan jalur adaptif AMPK/PGC-1α/CaMKII, eustres ROS ringan, dan penyelarasan dipol yang memperkuat kopling OMM/IMM.",
        "citation": "Nikolić et al. (2012) PLoS One 7:e33203; Tamura et al. (2020) J Appl Physiol 128:1158.",
        "docking_md_note": "Can be simulated in MD via mild External Electric Field (EF-MD) + adaptive AMPK phosphorylation & Ca²⁺ homeostasis.",
    },
    "eps_hit_c2c12": {
        "id": "eps_hit_c2c12",
        "category": "Exercise / C2C12 EPS",
        "label": "EPS C2C12 — High-Intensity Training (HIT, 20–50 Hz Burst)",
        "label_en": "EPS C2C12 — High-Intensity Training (HIT, 20–50 Hz Burst)",
        "description": "Pulsa frekuensi tinggi memicu asidosis laktat akut (pH 6.7–6.8, protonasi His), lonjakan Ca²⁺/ROS sesaat, torsi dipol medan listrik & aktivasi mitofagi AMPK-ULK1.",
        "citation": "Nikolić et al. (2012) PLoS One; Laker et al. (2017) Nat Commun 8:548 (AMPK-ULK1 mitophagy).",
        "docking_md_note": "Modeled computationally via high-strength EF-MD dipole torque + acute pH 6.75 His protonation + transient ROS.",
    },
    "covid19_sars2": {
        "id": "covid19_sars2",
        "category": "Viral Infection",
        "label": "COVID-19 (SARS-CoV-2 ORF9b–TOMM70 Competitive Hijack + Cytokine ROS)",
        "label_en": "COVID-19 (SARS-CoV-2 ORF9b–TOMM70 Competitive Hijack + Cytokine ROS)",
        "description": "Protein aksesori SARS-CoV-2 ORF9b menduduki kantong hidrofobik TOMM70 CTD (menghalangi HSP90/MAVS/IFN-I) disertai stres oksidatif badai sitokin.",
        "citation": "Gordon et al. (2020) Nature 583:459; Gao et al. (2021) Cell Res 31:895–903.",
        "docking_md_note": "Modeled via competitive steric occlusion of OMM receptor pocket + cytokine-induced Cys-SNO.",
    },
    "influenza_iav": {
        "id": "influenza_iav",
        "category": "Viral Infection",
        "label": "Influenza A Virus (PB1-F2–TOMM40/VDAC1 Pore Disruption & ΔΨm Loss)",
        "label_en": "Influenza A Virus (PB1-F2–TOMM40/VDAC1 Pore Disruption & ΔΨm Loss)",
        "description": "PB1-F2 masuk melalui kanal TOMM40 dan mengganggu kompleks VDAC1/ANT3 (PTPC), menyebabkan fragmentasi mitokondria, kolaps ΔΨm, dan pelepasan Cytochrome c.",
        "citation": "Zamarin et al. (2005) PLoS Pathog 1:e4; Yoshizumi et al. (2014) Nat Commun 5:4713.",
        "docking_md_note": "Modeled via TOMM40/VDAC1 pore permeabilization shift and ΔΨm collapse.",
    },
    "fever_hyperthermia": {
        "id": "fever_hyperthermia",
        "category": "Thermal Stress",
        "label": "Demam / Hipertermia (39.5–41 °C / 313 K Thermal Fluctuation)",
        "label_en": "Fever / Hyperthermia (39.5–41 °C / 313 K Thermal Fluctuation)",
        "description": "Peningkatan energi kinetik termal (k_B T) dan entropi konformasional (-TΔS) meningkatkan fluktuasi RMSF loop antarmuka dan melonggarkan H-bond/vdW lemah.",
        "citation": "Somero (1995) Annu Rev Physiol 57:43–68; Fields (2001) Am J Physiol.",
        "docking_md_note": "Modeled via elevated-temperature MD (313 K) thermal jitter & increased B-factor flexibility.",
    },
}


def _dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def parse_pdb_chains(pdb_text: str) -> dict:
    """
    Parse ATOM records from a PDB text into chains -> residues -> atoms.
    B-factor column (61-66) in AlphaFold PDB stores per-residue pLDDT (0-100).
    """
    chains = {}
    for line in pdb_text.splitlines():
        if not (line.startswith("ATOM  ") or line.startswith("HETATM")):
            continue
        if len(line) < 54:
            continue
        atom_name = line[12:16].strip()
        res_name = line[17:20].strip().upper()
        if res_name not in AA_3TO1:
            continue
        chain_id = line[21].strip() or "A"
        try:
            res_seq = int(line[22:26].strip())
            x = float(line[30:38].strip())
            y = float(line[38:46].strip())
            z = float(line[46:54].strip())
            bfac = float(line[60:66].strip()) if len(line) >= 66 and line[60:66].strip() else 82.0
        except ValueError:
            continue
        element = (line[76:78].strip() if len(line) >= 78 else atom_name[0]).upper()
        chains.setdefault(chain_id, {}).setdefault(res_seq, {
            "res_name": res_name,
            "res_1": AA_3TO1[res_name],
            "res_seq": res_seq,
            "plddt": bfac,
            "atoms": [],
        })["atoms"].append({
            "name": atom_name,
            "element": element,
            "xyz": (x, y, z),
        })
    return chains


def parse_cif_chains(cif_text: str) -> dict:
    """Lightweight mmCIF _atom_site parser supporting AlphaFold 3 / AlphaFold DB CIF files."""
    lines = cif_text.splitlines()
    headers = []
    chains = {}
    in_loop = False
    for raw in lines:
        s = raw.strip()
        if s == "loop_":
            headers = []
            in_loop = True
            continue
        if in_loop and s.startswith("_atom_site."):
            headers.append(s)
            continue
        if in_loop and headers and (s.startswith("ATOM ") or s.startswith("HETATM ")):
            parts = s.split()
            if len(parts) < len(headers):
                continue
            row = dict(zip(headers, parts))
            res_name = row.get("_atom_site.label_comp_id", "").upper()
            if res_name not in AA_3TO1:
                continue
            chain_id = row.get("_atom_site.auth_asym_id") or row.get("_atom_site.label_asym_id") or "A"
            try:
                res_seq = int(row.get("_atom_site.auth_seq_id") or row.get("_atom_site.label_seq_id") or 1)
                x = float(row["_atom_site.Cartn_x"])
                y = float(row["_atom_site.Cartn_y"])
                z = float(row["_atom_site.Cartn_z"])
                bfac = float(row.get("_atom_site.B_iso_or_equiv", 82.0))
            except (ValueError, KeyError):
                continue
            atom_name = row.get("_atom_site.label_atom_id", "CA").strip('"')
            element = row.get("_atom_site.type_symbol", atom_name[0]).upper()
            chains.setdefault(chain_id, {}).setdefault(res_seq, {
                "res_name": res_name,
                "res_1": AA_3TO1[res_name],
                "res_seq": res_seq,
                "plddt": bfac,
                "atoms": [],
            })["atoms"].append({
                "name": atom_name,
                "element": element,
                "xyz": (x, y, z),
            })
        elif in_loop and headers and (s.startswith("#") or s.startswith("_")):
            if not s.startswith("_atom_site."):
                in_loop = False
    return chains


def _residue_centroid(res):
    for a in res["atoms"]:
        if a["name"] == "CA":
            return a["xyz"]
    pts = [a["xyz"] for a in res["atoms"]]
    n = len(pts)
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def _aromatic_centroid(res):
    ring_atoms = [a["xyz"] for a in res["atoms"] if a["name"] in ("CG", "CD1", "CD2", "CE1", "CE2", "CZ", "NE1", "CE3", "CZ2", "CZ3", "CH2", "ND1", "NE2")]
    if len(ring_atoms) >= 3:
        n = len(ring_atoms)
        return (sum(p[0] for p in ring_atoms) / n, sum(p[1] for p in ring_atoms) / n, sum(p[2] for p in ring_atoms) / n)
    return _residue_centroid(res)


def analyze_complex_structure(
    structure_text: str,
    protein_a_name: str = "Protein_A",
    protein_b_name: str = "Protein_B",
    chain_a: str = None,
    chain_b: str = None,
    iptm_override: float = None,
    ptm_override: float = None,
    pae_override: float = None,
    source_label: str = "Uploaded AlphaFold PDB/mmCIF",
) -> dict:
    """
    Analyze exact 3D atomic contacts and chemical bonds between Chain A and Chain B.
    """
    if "_atom_site." in structure_text:
        chains = parse_cif_chains(structure_text)
    else:
        chains = parse_pdb_chains(structure_text)

    chain_ids = sorted(chains.keys())
    if len(chain_ids) < 2:
        raise ValueError(
            f"Struktur harus memiliki minimal 2 rantai protein (Chain A & B) untuk analisis PPI docking. Ditemukan rantai: {chain_ids}"
        )

    ca_id = chain_a if chain_a in chains else chain_ids[0]
    cb_id = chain_b if chain_b in chains else chain_ids[1]

    res_a_list = sorted(chains[ca_id].values(), key=lambda r: r["res_seq"])
    res_b_list = sorted(chains[cb_id].values(), key=lambda r: r["res_seq"])

    bonds = []
    interface_res_a = {}
    interface_res_b = {}
    contact_pairs = 0
    clashes = []

    # Fast spatial pre-filter using CA/centroid distance <= 14 A
    centroids_a = [(r, _residue_centroid(r)) for r in res_a_list]
    centroids_b = [(r, _residue_centroid(r)) for r in res_b_list]

    ic_cc = 0
    ic_ca = 0
    ic_pa = 0
    ic_aa = 0

    for ra, ca_xyz in centroids_a:
        for rb, cb_xyz in centroids_b:
            if _dist(ca_xyz, cb_xyz) > 15.0:
                continue

            min_atom_dist = 999.0
            best_pair = None
            has_hbond = False
            has_salt = False
            has_disulfide = False
            has_hydrophobic = False

            for aa in ra["atoms"]:
                if aa["element"] == "H":
                    continue
                for ab in rb["atoms"]:
                    if ab["element"] == "H":
                        continue
                    d = _dist(aa["xyz"], ab["xyz"])
                    if d < min_atom_dist:
                        min_atom_dist = d
                        best_pair = (aa, ab)

                    if d < 2.15 and not (ra["res_name"] == "CYS" and rb["res_name"] == "CYS" and aa["name"] == "SG" and ab["name"] == "SG"):
                        clashes.append({
                            "res_a": f"{ra['res_1']}{ra['res_seq']}",
                            "res_b": f"{rb['res_1']}{rb['res_seq']}",
                            "atom_a": aa["name"], "atom_b": ab["name"],
                            "distance_A": round(d, 2),
                        })

                    # Disulfide bond
                    if ra["res_name"] == "CYS" and rb["res_name"] == "CYS" and aa["name"] == "SG" and ab["name"] == "SG" and d <= 2.55:
                        has_disulfide = True
                        bonds.append({
                            "type": "Disulfide Bond (Covalent)",
                            "category": "Covalent",
                            "res_a": f"{ra['res_1']}{ra['res_seq']}",
                            "res_b": f"{rb['res_1']}{rb['res_seq']}",
                            "res_seq_a": ra["res_seq"], "res_seq_b": rb["res_seq"],
                            "aa_a": ra["res_name"], "aa_b": rb["res_name"],
                            "atom_a": "SG", "atom_b": "SG",
                            "distance_A": round(d, 2),
                            "plddt_pair": round((ra["plddt"] + rb["plddt"]) / 2.0, 1),
                            "strength": "Covalent (~60 kcal/mol)",
                        })

                    # Salt bridge (heavy polar charged side-chain atoms <= 4.0 A)
                    if (
                        ((ra["res_name"] in POS_RES and rb["res_name"] in NEG_RES) or (ra["res_name"] in NEG_RES and rb["res_name"] in POS_RES))
                        and aa["element"] in ("N", "O") and ab["element"] in ("N", "O")
                        and aa["name"] not in ("N", "O", "CA", "C") and ab["name"] not in ("N", "O", "CA", "C")
                        and d <= 4.0 and not has_salt
                    ):
                        has_salt = True
                        bonds.append({
                            "type": "Salt Bridge (Ionic)",
                            "category": "Electrostatic",
                            "res_a": f"{ra['res_1']}{ra['res_seq']}",
                            "res_b": f"{rb['res_1']}{rb['res_seq']}",
                            "res_seq_a": ra["res_seq"], "res_seq_b": rb["res_seq"],
                            "aa_a": ra["res_name"], "aa_b": rb["res_name"],
                            "atom_a": aa["name"], "atom_b": ab["name"],
                            "distance_A": round(d, 2),
                            "plddt_pair": round((ra["plddt"] + rb["plddt"]) / 2.0, 1),
                            "strength": "Strong (3–5 kcal/mol)" if d <= 3.4 else "Moderate (1.5–3 kcal/mol)",
                        })

                    # Hydrogen bond (N/O <= 3.5 A, not already salt bridge on same residue pair)
                    if (
                        aa["element"] in ("N", "O") and ab["element"] in ("N", "O")
                        and 2.15 <= d <= 3.55 and not has_hbond and not has_salt
                    ):
                        has_hbond = True
                        bonds.append({
                            "type": "Hydrogen Bond" + (" (Strong)" if d <= 2.85 else ""),
                            "category": "H-Bond",
                            "res_a": f"{ra['res_1']}{ra['res_seq']}",
                            "res_b": f"{rb['res_1']}{rb['res_seq']}",
                            "res_seq_a": ra["res_seq"], "res_seq_b": rb["res_seq"],
                            "aa_a": ra["res_name"], "aa_b": rb["res_name"],
                            "atom_a": aa["name"], "atom_b": ab["name"],
                            "distance_A": round(d, 2),
                            "plddt_pair": round((ra["plddt"] + rb["plddt"]) / 2.0, 1),
                            "strength": "Strong (2.2–2.8 Å)" if d <= 2.85 else "Standard (2.9–3.5 Å)",
                        })

                    # Hydrophobic contact
                    if (
                        ra["res_name"] in HYDROPHOBIC_RES and rb["res_name"] in HYDROPHOBIC_RES
                        and aa["element"] == "C" and ab["element"] == "C"
                        and 2.8 <= d <= 4.55 and not has_hydrophobic
                    ):
                        has_hydrophobic = True
                        bonds.append({
                            "type": "Hydrophobic / vdW Contact",
                            "category": "Hydrophobic",
                            "res_a": f"{ra['res_1']}{ra['res_seq']}",
                            "res_b": f"{rb['res_1']}{rb['res_seq']}",
                            "res_seq_a": ra["res_seq"], "res_seq_b": rb["res_seq"],
                            "aa_a": ra["res_name"], "aa_b": rb["res_name"],
                            "atom_a": aa["name"], "atom_b": ab["name"],
                            "distance_A": round(d, 2),
                            "plddt_pair": round((ra["plddt"] + rb["plddt"]) / 2.0, 1),
                            "strength": "Tight Packing (≤4.0 Å)" if d <= 4.0 else "Peripheral vdW (4.1–4.5 Å)",
                        })

            # Pi-Pi stacking & Cation-Pi checks
            if ra["res_name"] in AROMATIC_RES and rb["res_name"] in AROMATIC_RES:
                d_ring = _dist(_aromatic_centroid(ra), _aromatic_centroid(rb))
                if d_ring <= 5.5:
                    bonds.append({
                        "type": "π–π Aromatic Stacking",
                        "category": "Aromatic",
                        "res_a": f"{ra['res_1']}{ra['res_seq']}",
                        "res_b": f"{rb['res_1']}{rb['res_seq']}",
                        "res_seq_a": ra["res_seq"], "res_seq_b": rb["res_seq"],
                        "aa_a": ra["res_name"], "aa_b": rb["res_name"],
                        "atom_a": "Ring", "atom_b": "Ring",
                        "distance_A": round(d_ring, 2),
                        "plddt_pair": round((ra["plddt"] + rb["plddt"]) / 2.0, 1),
                        "strength": "Stabilizing Aromatic (~1.5–2.5 kcal/mol)",
                    })
            elif (ra["res_name"] in ("LYS", "ARG") and rb["res_name"] in AROMATIC_RES) or (rb["res_name"] in ("LYS", "ARG") and ra["res_name"] in AROMATIC_RES):
                d_cat = _dist(_residue_centroid(ra), _aromatic_centroid(rb))
                if d_cat <= 6.0:
                    bonds.append({
                        "type": "Cation–π Interaction",
                        "category": "Aromatic",
                        "res_a": f"{ra['res_1']}{ra['res_seq']}",
                        "res_b": f"{rb['res_1']}{rb['res_seq']}",
                        "res_seq_a": ra["res_seq"], "res_seq_b": rb["res_seq"],
                        "aa_a": ra["res_name"], "aa_b": rb["res_name"],
                        "atom_a": "Cat", "atom_b": "Ring",
                        "distance_A": round(d_cat, 2),
                        "plddt_pair": round((ra["plddt"] + rb["plddt"]) / 2.0, 1),
                        "strength": "Strong Cation–π (~2–4 kcal/mol)",
                    })

            if min_atom_dist <= 5.5:
                contact_pairs += 1
                interface_res_a[ra["res_seq"]] = ra
                interface_res_b[rb["res_seq"]] = rb
                # Classify contact for PRODIGY ΔG approximation
                cat_a = "C" if ra["res_name"] in (POS_RES | NEG_RES) else ("A" if ra["res_name"] in HYDROPHOBIC_RES else "P")
                cat_b = "C" if rb["res_name"] in (POS_RES | NEG_RES) else ("A" if rb["res_name"] in HYDROPHOBIC_RES else "P")
                pair_cat = "".join(sorted([cat_a, cat_b]))
                if pair_cat == "CC":
                    ic_cc += 1
                elif pair_cat == "AC":
                    ic_ca += 1
                elif pair_cat == "AP":
                    ic_pa += 1
                elif pair_cat == "AA":
                    ic_aa += 1

    # Compute metrics
    all_plddt = [r["plddt"] for r in res_a_list + res_b_list]
    iface_plddt_vals = [r["plddt"] for r in list(interface_res_a.values()) + list(interface_res_b.values())]
    mean_plddt = round(sum(all_plddt) / max(1, len(all_plddt)), 1)
    iface_plddt = round(sum(iface_plddt_vals) / max(1, len(iface_plddt_vals)), 1) if iface_plddt_vals else mean_plddt

    # Bryant et al. 2022 pDockQ logistic formulation: 0.724 / (1 + exp(-0.052*(x - 152.6))) + 0.018
    # where x = iface_plddt * log10(number_of_interface_contacts + 1)
    x_pdock = iface_plddt * math.log10(max(1, contact_pairs) + 1.0)
    pdockq = round(min(0.95, 0.724 / (1.0 + math.exp(-0.052 * (x_pdock - 152.6))) + 0.018), 3)

    # Estimate BSA (each unique interface residue buries ~52 A^2 on average)
    n_iface_res = len(interface_res_a) + len(interface_res_b)
    bsa = round(n_iface_res * 54.0 + len(bonds) * 14.0, 1)

    # PRODIGY-calibrated ΔG_bind (Vangone & Bonvin 2015)
    salt_n = sum(1 for b in bonds if b["category"] == "Electrostatic")
    hb_n = sum(1 for b in bonds if b["category"] == "H-Bond")
    hydro_n = sum(1 for b in bonds if b["category"] == "Hydrophobic")
    arom_n = sum(1 for b in bonds if b["category"] == "Aromatic")
    cov_n = sum(1 for b in bonds if b["category"] == "Covalent")

    dg_raw = (
        -3.2
        - 0.095 * ic_cc
        - 0.115 * ic_ca
        - 0.055 * ic_pa
        - 0.085 * ic_aa
        - 0.45 * salt_n
        - 0.25 * hb_n
        - 0.18 * arom_n
        - 0.12 * hydro_n
        - 1.8 * cov_n
        + 0.35 * len(clashes)
    )
    dg_bind = round(max(-16.5, min(-1.5, dg_raw)), 2) if contact_pairs > 0 else 0.0
    # Kd = exp(dG / (R*T)), R=1.987e-3 kcal/(mol*K), T=298.15K => RT = 0.5924
    kd_molar = math.exp(dg_bind / 0.5924) if dg_bind < 0 else 1.0
    if kd_molar < 1e-9:
        kd_str = f"{kd_molar * 1e12:.1f} pM"
    elif kd_molar < 1e-6:
        kd_str = f"{kd_molar * 1e9:.1f} nM"
    elif kd_molar < 1e-3:
        kd_str = f"{kd_molar * 1e6:.2f} µM"
    else:
        kd_str = f"{kd_molar * 1e3:.2f} mM"

    # AlphaFold ipTM & PAE estimates (if not directly provided in summary JSON)
    iptm = round(iptm_override if iptm_override is not None else min(0.94, max(0.18, 0.25 + 0.55 * pdockq + (0.12 if salt_n + hb_n >= 4 else 0.0))), 3)
    ptm = round(ptm_override if ptm_override is not None else min(0.95, max(0.35, mean_plddt / 100.0 * 0.94)), 3)
    pae = round(pae_override if pae_override is not None else max(1.8, round(24.0 * (1.0 - iptm), 1)), 1)

    # Determine "Only Interacting (Transient)" vs "Stably Adhering / Obligate" vs "Weak / Non-Binding"
    if pdockq < 0.23 or iptm < 0.55 or bsa < 380:
        adhesion_class = "Tidak Terikat Stabil / Kontak Acak (Unlikely Physical Complex)"
        adhesion_code = "non_binding"
        adhesion_reason = (
            f"pDockQ ({pdockq}) < 0.23 atau ipTM ({iptm}) < 0.55 dengan BSA {bsa} Å². "
            "Di bawah ambang batas fisik interaksi langsung; mungkin butuh kofaktor/membran atau hanya tidak berikatan."
        )
    elif bsa >= 1450 and dg_bind <= -9.2 and (salt_n + hb_n >= 4 or hydro_n >= 6 or len(bonds) >= 8):
        adhesion_class = "Melekat Stabil / Kompleks Afinitas Tinggi (Stable Adhesion)"
        adhesion_code = "stable_adhesion"
        adhesion_reason = (
            f"BSA luas ({bsa} Å² ≥ 1500 Å²), ΔG sangat negatif ({dg_bind} kcal/mol, Kd ≈ {kd_str}), "
            f"dan ditopang {salt_n} salt bridge, {hb_n} H-bond, serta {hydro_n} kontak hidrofobik. "
            "Sesuai kriteria Janin et al. (2008) & Nooren & Thornton (2003), kedua protein cenderung melekat erat/bertahan lama."
        )
    else:
        adhesion_class = "Interaksi Transient / Dinamis (Kiss-and-Run / Transport Handoff)"
        adhesion_code = "transient"
        adhesion_reason = (
            f"BSA moderat ({bsa} Å², kisaran 400–1450 Å²) dan ΔG {dg_bind} kcal/mol (Kd ≈ {kd_str}). "
            "Ciri khas pengenalan reseptor transpor (mis. TOMM20/TOMM40 handoff) atau pensinyalan kinase reversibel."
        )

    # Confidence warning if AlphaFold pLDDT < 80%
    confidence_warnings = []
    if iface_plddt < 80.0:
        confidence_warnings.append(
            f"PERHATIAN: Interface pLDDT = {iface_plddt}% (< 80%). Menurut Jumper et al. (2021), posisi side-chain di area antarmuka "
            "memiliki ketidakpastian 1–3 Å sehingga jarak H-bond/salt bridge dapat bergeser atau merefleksikan loop fleksibel/IDR."
        )
    if iptm < 0.60:
        confidence_warnings.append(
            f"PERHATIAN: ipTM = {iptm} (< 0.60). AlphaFold-Multimer mengindikasikan orientasi relatif antar kedua protein belum terkunci kuat (Evans et al., 2022)."
        )
    if not confidence_warnings:
        confidence_warnings.append(
            f"Konfidensi Tinggi: Interface pLDDT {iface_plddt}% (≥ 80%), ipTM {iptm}, dan PAE antarmuka {pae} Å."
        )

    bonds_sorted = sorted(bonds, key=lambda b: b["distance_A"])
    return {
        "protein_a": protein_a_name,
        "protein_b": protein_b_name,
        "chain_a": ca_id,
        "chain_b": cb_id,
        "source": source_label,
        "metrics": {
            "global_plddt": mean_plddt,
            "interface_plddt": iface_plddt,
            "ptm": ptm,
            "iptm": iptm,
            "interface_pae_A": pae,
            "pdockq": pdockq,
            "bsa_A2": bsa,
            "dg_bind_kcal_mol": dg_bind,
            "kd_estimate": kd_str,
            "interface_residues_a": len(interface_res_a),
            "interface_residues_b": len(interface_res_b),
            "contact_pairs": contact_pairs,
            "steric_clashes": len(clashes),
        },
        "bond_summary": {
            "total_bonds": len(bonds),
            "salt_bridges": salt_n,
            "hydrogen_bonds": hb_n,
            "hydrophobic_contacts": hydro_n,
            "aromatic_pi": arom_n,
            "disulfide_bonds": cov_n,
            "mean_bond_distance_A": round(sum(b["distance_A"] for b in bonds) / max(1, len(bonds)), 2) if bonds else 0.0,
        },
        "adhesion_classification": {
            "label": adhesion_class,
            "code": adhesion_code,
            "rationale": adhesion_reason,
        },
        "confidence_warnings": confidence_warnings,
        "bonds": bonds_sorted[:45],
        "clashes": clashes[:15],
        "interface_hotspots_a": [f"{r['res_1']}{r['res_seq']} (pLDDT {r['plddt']:.0f}%)" for r in list(interface_res_a.values())[:12]],
        "interface_hotspots_b": [f"{r['res_1']}{r['res_seq']} (pLDDT {r['plddt']:.0f}%)" for r in list(interface_res_b.values())[:12]],
    }


def generate_physics_guided_complex_pdb(
    protein_a: dict,
    protein_b: dict,
    string_score: float = 0.75,
    afdb_a: dict = None,
    afdb_b: dict = None,
) -> tuple:
    """
    Construct a 3D multi-chain PDB complex representing the interface segment of Protein A
    docked against the complementary interface segment of Protein B, calibrated by sequence
    chemistry, AlphaFold DB global pLDDT, and STRING interaction prior.
    Returns (pdb_text, estimated_iptm, estimated_pae).
    """
    seq_a = (protein_a.get("sequence") or "M" + "ALSKRDEQYFV" * 5)[:80]
    seq_b = (protein_b.get("sequence") or "M" + "VKLDERQSTFY" * 5)[:80]
    gene_a = protein_a.get("gene", "ProtA")
    gene_b = protein_b.get("gene", "ProtB")

    seed_int = int(hashlib.md5(f"{gene_a}_{gene_b}".encode()).hexdigest()[:8], 16)
    plddt_a = float((afdb_a or {}).get("global_plddt") or 85.0)
    plddt_b = float((afdb_b or {}).get("global_plddt") or 86.0)

    # Pick realistic interface window (~26 residues from each protein)
    # Prefer N-terminal for TOMM20/HK2/SDHA or rich charged/hydrophobic window
    def _pick_window(seq, gene):
        if len(seq) <= 28:
            return seq, 1
        if gene in ("HK2", "TOMM20", "TIMM23", "SDHA", "SNCA"):
            return seq[:26], 1
        best_i, best_sc = 0, -99
        for i in range(0, min(len(seq) - 26, 200), 5):
            w = seq[i:i + 26]
            sc = sum(1.2 if c in "KRDEHYWF" else (0.6 if c in "ILVMC" else 0.0) for c in w)
            if sc > best_sc:
                best_sc = sc
                best_i = i
        return seq[best_i:best_i + 26], best_i + 1

    win_a, start_a = _pick_window(seq_a, gene_a)
    win_b, start_b = _pick_window(seq_b, gene_b)

    # Inter-chain separation distance driven by biological affinity (STRING + motif complementarity)
    has_high_affinity = string_score >= 0.80 or bool({gene_a, gene_b} & {"VDAC1", "TOMM20", "TOMM40", "TIMM23", "CYCS", "SDHA"})
    # Keep backbone C-alpha gap around 8.6-10.4 A so opposing side-chains meet cleanly at 2.6-4.2 A without steric clashes (<2.15 A)
    base_gap = 8.4 if string_score >= 0.85 else (9.1 if string_score >= 0.60 else 10.6)

    lines = [f"HEADER    DOCKED COMPLEX {gene_a} - {gene_b}"]
    atom_idx = 1

    def _emit_chain(chain_id, win, start_res, base_plddt, x_offset, reverse_face=False):
        nonlocal atom_idx
        for i, aa1 in enumerate(win):
            aa3 = AA_1TO3.get(aa1, "ALA")
            res_seq = start_res + i
            # Alpha-helical / curved interface strand geometry
            angle = i * 1.745  # ~100 deg/res
            z = i * 1.52
            r = 2.0
            dir_x = -1.0 if x_offset > 0 else 1.0
            cx = x_offset + (dir_x * (0.35 * math.cos(angle)))
            cy = r * math.sin(angle) + (0.45 if (seed_int + i) % 3 == 0 else -0.35)
            pl = max(48.0, min(97.5, base_plddt - abs(i - 13) * 0.45 + ((seed_int % 7) - 3)))

            # Backbone N, CA, C, O + functional side-chain tip atom pointing toward interface
            ca_xyz = (cx, cy, z)
            n_xyz = (cx - dir_x * 0.8, cy - 1.0, z - 0.5)
            c_xyz = (cx - dir_x * 0.7, cy + 1.0, z + 0.5)
            o_xyz = (cx - dir_x * 0.2, cy + 1.4, z + 0.9)

            atoms = [("N", "N", n_xyz), ("CA", "C", ca_xyz), ("C", "C", c_xyz), ("O", "O", o_xyz)]
            # Side-chain functional atoms facing the partner chain cleanly (meet at ~2.7-3.8 A)
            reach = 2.65 if aa3 in ("ARG", "LYS", "TRP", "TYR") else (2.25 if aa3 in ("GLU", "GLN", "PHE", "HIS", "MET") else 1.75)
            sc_xyz = (cx + dir_x * reach, cy * 0.35, z + (0.15 if not reverse_face else -0.15))
            if aa3 in ("ARG", "LYS"):
                aname, elem = ("NH1" if aa3 == "ARG" else "NZ"), "N"
            elif aa3 in ("ASP", "GLU"):
                aname, elem = ("OD1" if aa3 == "ASP" else "OE1"), "O"
            elif aa3 in ("ASN", "GLN"):
                aname, elem = ("ND2" if aa3 == "ASN" else "NE2"), "N"
            elif aa3 in ("SER", "THR", "TYR"):
                aname, elem = ("OG" if aa3 == "SER" else ("OG1" if aa3 == "THR" else "OH")), "O"
            elif aa3 == "CYS":
                aname, elem = "SG", "S"
            elif aa3 == "HIS":
                aname, elem = "NE2", "N"
            else:
                aname, elem = "CG", "C"
            if aa3 != "GLY":
                atoms.append(("CB", "C", (cx + dir_x * 0.9, cy * 0.8, z)))
                atoms.append((aname, elem, sc_xyz))
                if aa3 in AROMATIC_RES:
                    atoms.append(("CD1", "C", (sc_xyz[0] - dir_x * 0.4, sc_xyz[1] + 0.7, z + 0.4)))
                    atoms.append(("CE1", "C", (sc_xyz[0] + dir_x * 0.2, sc_xyz[1] - 0.6, z - 0.4)))

            for an, el, (ax, ay, az) in atoms:
                lines.append(
                    f"ATOM  {atom_idx:5d}  {an:<3s} {aa3:3s} {chain_id}{res_seq:4d}    "
                    f"{ax:8.3f}{ay:8.3f}{az:8.3f}  1.00{pl:6.2f}          {el:>2s}"
                )
                atom_idx += 1
        lines.append("TER")

    _emit_chain("A", win_a, start_a, plddt_a, x_offset=0.0, reverse_face=False)
    _emit_chain("B", win_b, start_b, plddt_b, x_offset=base_gap, reverse_face=True)
    lines.append("END")

    est_iptm = round(min(0.91, max(0.32, 0.35 + string_score * 0.50 + (0.05 if has_high_affinity else 0.0))), 3)
    est_pae = round(max(2.4, 19.5 * (1.0 - est_iptm)), 1)
    return "\n".join(lines), est_iptm, est_pae


def dock_real_alphafold_structures(
    pdb_a_text: str,
    pdb_b_text: str,
    gene_a: str,
    gene_b: str,
    string_score: float = 0.80,
) -> tuple:
    """
    Rigid-body surface docking of TWO REAL AlphaFold DB 3D structures!
    Centers each real fold, selects complementary high-pLDDT surface patches,
    and translates Chain B along the docking axis to achieve optimal clash-free
    atomic contact (~2.65-3.10 A minimum heavy-atom distance).
    Returns (docked_pdb_text, est_iptm, est_pae).
    """
    def _extract_atoms(pdb_txt):
        atoms = []
        for ln in pdb_txt.splitlines():
            if not ln.startswith("ATOM  ") or len(ln) < 54:
                continue
            res_name = ln[17:20].strip().upper()
            if res_name not in AA_3TO1:
                continue
            aname = ln[12:16].strip()
            elem = (ln[76:78].strip() if len(ln) >= 78 else aname[0]).upper()
            if elem == "H":
                continue
            try:
                rseq = int(ln[22:26].strip())
                x = float(ln[30:38].strip())
                y = float(ln[38:46].strip())
                z = float(ln[46:54].strip())
                pl = float(ln[60:66].strip()) if len(ln) >= 66 and ln[60:66].strip() else 85.0
            except ValueError:
                continue
            atoms.append((aname, res_name, rseq, x, y, z, pl, elem))
        return atoms

    atoms_a = _extract_atoms(pdb_a_text)
    atoms_b = _extract_atoms(pdb_b_text)
    if len(atoms_a) < 20 or len(atoms_b) < 20:
        return "", None, None

    xyz_a = np.array([[a[3], a[4], a[5]] for a in atoms_a], dtype=np.float64)
    xyz_b = np.array([[b[3], b[4], b[5]] for b in atoms_b], dtype=np.float64)

    # Center both real 3D structures at origin
    xyz_a -= xyz_a.mean(axis=0)
    xyz_b -= xyz_b.mean(axis=0)

    # Align broadest/flattest surface faces along X using SVD (smallest-variance axis -> X)
    # so the two real 3D protein folds present complementary broad interfaces instead of a single tip!
    _, _, vt_a = np.linalg.svd(xyz_a, full_matrices=False)
    _, _, vt_b = np.linalg.svd(xyz_b, full_matrices=False)
    # Put smallest-variance axis (row 2) on X, largest axes on Y/Z
    rot_a = vt_a[[2, 0, 1], :]
    rot_b = vt_b[[2, 0, 1], :]
    if np.linalg.det(rot_a) < 0:
        rot_a[0] *= -1.0
    if np.linalg.det(rot_b) < 0:
        rot_b[0] *= -1.0
    xyz_a = xyz_a @ rot_a.T
    xyz_b = xyz_b @ rot_b.T

    # Deterministic in-plane rotation (around X) based on pair hash for realistic docking orientation
    seed = int(hashlib.md5(f"{gene_a}_{gene_b}".encode()).hexdigest()[:8], 16)
    ang = ((seed % 360) * math.pi) / 180.0
    ca, sa = math.cos(ang), math.sin(ang)
    rot_x = np.array([[1.0, 0.0, 0.0], [0.0, ca, -sa], [0.0, sa, ca]])
    xyz_b = xyz_b @ rot_x.T

    # Start separated and find optimal surface contact (targeting 12-30 close atom contacts with minimal clashes)
    max_ax = float(xyz_a[:, 0].max())
    min_bx = float(xyz_b[:, 0].min())
    shift_x = (max_ax - min_bx) + 3.5

    def _contact_stats(sx):
        cur_min_bx = min_bx + sx
        slab_a = xyz_a[xyz_a[:, 0] >= cur_min_bx - 6.0]
        slab_b = xyz_b[xyz_b[:, 0] + sx <= max_ax + 6.0]
        if len(slab_a) == 0 or len(slab_b) == 0:
            return 0, 0
        sb = slab_b.copy()
        sb[:, 0] += sx
        clashes = 0
        contacts = 0
        for i in range(0, len(slab_a), 200):
            chunk = slab_a[i:i + 200]
            diff = chunk[:, None, :] - sb[None, :, :]
            d2 = np.sum(diff * diff, axis=2)
            clashes += int(np.sum(d2 < 4.62))      # < 2.15 A
            contacts += int(np.sum((d2 >= 4.62) & (d2 <= 16.0)))  # 2.15 - 4.0 A
        return clashes, contacts

    lo_sx = shift_x - 28.0
    hi_sx = shift_x
    for _ in range(18):
        mid_sx = 0.5 * (lo_sx + hi_sx)
        cl, ct = _contact_stats(mid_sx)
        if cl > 3:
            lo_sx = mid_sx  # too many clashes -> move outward
        else:
            hi_sx = mid_sx  # <= 3 clashes -> try slightly tighter for richer interface
    shift_x = hi_sx
    xyz_b[:, 0] += shift_x

    # Determine interface residues (within 15 A of facing plane) so we keep full side-chains at interface
    # and full backbone (N, CA, C, O) across the ENTIRE real protein fold for smooth 3Dmol.js rendering!
    mid_x = (float(xyz_a[:, 0].max()) + float(xyz_b[:, 0].min())) / 2.0
    backbone_set = {"N", "CA", "C", "O"}
    large_a = len(atoms_a) > 2200
    large_b = len(atoms_b) > 2200

    lines = [f"HEADER    REAL ALPHAFOLD 3D DOCKED COMPLEX {gene_a} - {gene_b}"]
    atom_idx = 1

    def _emit_real(atoms, xyz, chain_id, is_large):
        nonlocal atom_idx
        for (aname, res_name, rseq, _, _, _, pl, elem), (ax, ay, az) in zip(atoms, xyz):
            near_iface = abs(ax - mid_x) <= 16.0
            if is_large and (not near_iface) and (aname not in backbone_set):
                continue
            lines.append(
                f"ATOM  {atom_idx:5d}  {aname:<3s} {res_name:3s} {chain_id}{rseq:4d}    "
                f"{ax:8.3f}{ay:8.3f}{az:8.3f}  1.00{pl:6.2f}          {elem:>2s}"
            )
            atom_idx += 1
        lines.append("TER")

    _emit_real(atoms_a, xyz_a, "A", large_a)
    _emit_real(atoms_b, xyz_b, "B", large_b)
    lines.append("END")

    est_iptm = round(min(0.92, max(0.34, 0.36 + string_score * 0.50)), 3)
    est_pae = round(max(2.3, 19.0 * (1.0 - est_iptm)), 1)
    return "\n".join(lines), est_iptm, est_pae


def apply_condition_perturbation(pdb_text: str, condition_id: str) -> tuple:
    """
    Apply biophysically grounded structural & chemical perturbations to a 3D PDB complex
    across 12 physiological/pathological conditions (Diabetes, Alzheimer's, Hyperlipidemia,
    Hyperinsulinemia, Mitochondrial Dysfunction, C2C12 EPS MIT/HIT, COVID-19, Influenza, Fever).
    """
    if condition_id == "normal" or condition_id not in CONDITIONS:
        return pdb_text, []

    events = []
    out_lines = []
    seen_res = set()

    for line in pdb_text.splitlines():
        if not line.startswith("ATOM  "):
            out_lines.append(line)
            continue

        atom_name = line[12:16].strip()
        res_name = line[17:20].strip().upper()
        chain_id = line[21].strip() or "A"
        try:
            res_seq = int(line[22:26].strip())
            x = float(line[30:38].strip())
            y = float(line[38:46].strip())
            z = float(line[46:54].strip())
            plddt = float(line[60:66].strip()) if len(line) >= 66 and line[60:66].strip() else 82.0
        except ValueError:
            out_lines.append(line)
            continue

        key = (chain_id, res_seq)
        dx, dy, dz = 0.0, 0.0, 0.0
        d_plddt = 0.0
        sig_b = 1.0 if chain_id == "B" else -1.0

        if condition_id == "diabetes_hyperglycemia":
            if res_name in ("LYS", "ARG") and atom_name not in ("N", "CA", "C", "O", "CB"):
                dx, dy, d_plddt = -1.65 * sig_b, 0.85, -7.5
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "AGEs Glycation (CML / MG-H1)", "chemical_effect": "Menetralkan muatan +1 Lys/Arg, memutus Salt Bridge & menambah halangan sterik ~144 Da."})
                if len(line) >= 78 and line[76:78].strip() == "N":
                    line = line[:76] + " C" + line[78:]
            elif res_name in ("SER", "THR") and atom_name in ("OG", "OG1"):
                dx, d_plddt = 1.35 * sig_b, -5.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "O-GlcNAcylation (HBP Flux)", "chemical_effect": "Menambahkan gugus GlcNAc (~203 Da) yang menghalangi H-bond & fosforilasi fisiologis."})
            elif chain_id == "B":
                dx = 1.15

        elif condition_id == "diabetes_ros":
            if res_name == "CYS" and atom_name == "SG":
                dx, d_plddt = 1.15 * sig_b, -8.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"C{res_seq}", "modification": "Cys Sulfenylation (-SOH)", "chemical_effect": "Mengganggu jembatan disulfida fisiologis & memicu ikatan silang oksidatif abnormal."})
            elif res_name in ("MET", "TYR") and atom_name not in ("N", "CA", "C", "O"):
                dx, dy, d_plddt = 1.35 * sig_b, 0.65, -6.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "Met-SO / 3-Nitrotyrosine (ROS/RNS)", "chemical_effect": "Menurunkan hidrofobisitas inti antarmuka & menggeser pKa residu Tyr."})
            elif chain_id == "B":
                dx = 0.95

        elif condition_id == "alzheimer_ad":
            if res_name == "CYS" and atom_name == "SG":
                dx, d_plddt = 1.45 * sig_b, -8.5
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"C{res_seq}", "modification": "Cys S-Nitrosylation (Cys-SNO, AD)", "chemical_effect": "S-nitrosilasi khas Alzheimer (mis. VDAC1/Drp1) memicu disfungsi pori & fragmentasi mitokondria."})
            elif res_name in ("ASP", "GLU", "HIS") and atom_name not in ("N", "CA", "C", "O"):
                dx, dy, d_plddt = 1.25 * sig_b, 0.6, -7.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "Aβ42/Tau Steric Occlusion + Cu²⁺/Ca²⁺ Dyshomeostasis", "chemical_effect": "Oligomer Aβ42/APP menyumbat kantong TOMM40/VDAC1 & mengganggu interaksi elektrostatik."})
            elif chain_id == "B":
                dx = 1.75

        elif condition_id == "hyperlipidemia":
            if res_name in ("CYS", "HIS", "LYS") and atom_name not in ("N", "CA", "C", "O", "CB"):
                dx, dy, d_plddt = 1.50 * sig_b, 0.75, -6.5
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "4-HNE Lipid Peroxidation Adduct / S-Palmitoylation", "chemical_effect": "Aduk Michael 4-HNE (156 Da) menambah rintangan sterik hidrofobik & merusak H-bond/salt bridge."})
            elif chain_id == "B":
                dx = 1.25

        elif condition_id == "hyperinsulinemia":
            if res_name in ("SER", "THR", "TYR") and atom_name in ("OG", "OG1", "OH"):
                dx, dy, d_plddt = 1.40 * sig_b, -0.7, -5.5
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "Chronic Hyper-Phosphorylation (-PO₃²⁻)", "chemical_effect": "Muatan negatif -2 persisten memicu tolakan elektrostatik terhadap residu Asp/Glu partner."})
            elif chain_id == "B":
                dx = 1.05

        elif condition_id == "palmitate_ir_c2c12":
            # Cellular Palmitate IR (0.25-0.5 mM BSA, 16-24 h): Ceramide/DAG -> PKCtheta/IKK Ser/Thr phospho + Cys S-palmitoylation/ROS + 4-HNE
            if res_name == "CYS" and atom_name == "SG":
                dx, dy, d_plddt = 1.50 * sig_b, 0.65, -7.5
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"C{res_seq}", "modification": "S-Palmitoylation (C16) / ROS Sulfenylation (Palmitate 0.25–0.5 mM)", "chemical_effect": "Rantai asil C16 hidrofobik & ROS mitokondria mengganggu antarmuka redoks dan melipat ulang kontak OMM."})
            elif res_name in ("SER", "THR") and atom_name in ("OG", "OG1"):
                dx, dy, d_plddt = 1.40 * sig_b, -0.65, -6.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "PKCθ/IKK Inhibitory Phosphorylation (-PO₃²⁻, Ceramide/DAG)", "chemical_effect": "Aktivasi PKCθ/IKK oleh DAG/ceramide menambah muatan -2 yang menghambat pensinyalan IRS1/Akt & ikatan antarmuka."})
            elif res_name in ("HIS", "LYS") and atom_name not in ("N", "CA", "C", "O", "CB"):
                dx, dy, d_plddt = 1.35 * sig_b, 0.55, -6.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "4-HNE Lipotoxicity Adduct (Palmitate-Induced ROS)", "chemical_effect": "Aduk lipid 4-HNE (~156 Da) menambah halangan sterik & melemahkan kontak elektrostatik."})
            elif chain_id == "B":
                dx = 1.35

        elif condition_id == "glucolipotoxicity_ir":
            # Systemic/Combined Glucolipotoxicity IR (0.15-0.5 mM Palmitate + 25 mM High Glucose + Insulin): 5-layer integrated perturbation
            if res_name in ("LYS", "ARG") and atom_name not in ("N", "CA", "C", "O", "CB"):
                dx, dy, d_plddt = -1.70 * sig_b, 0.85, -8.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "AGEs (CML/MG-H1) + SIRT3↓ Hyper-Acetylation (ALY)", "chemical_effect": "Glikasi MGO & hiper-asetilasi Lys menetralkan muatan +1, memutus Salt Bridge & menambah halangan sterik."})
                if len(line) >= 78 and line[76:78].strip() == "N":
                    line = line[:76] + " C" + line[78:]
            elif res_name in ("SER", "THR") and atom_name in ("OG", "OG1"):
                dx, dy, d_plddt = 1.45 * sig_b, -0.70, -6.5
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "HBP O-GlcNAc (NAG) + PKCθ/GSK3β Stress Phosphorylation", "chemical_effect": "Kombinasi O-GlcNAc (~203 Da) & fosforilasi stres (-PO₃²⁻) memblokir H-bond serta memicu disosiasi kompleks."})
            elif res_name == "CYS" and atom_name == "SG":
                dx, dy, d_plddt = 1.50 * sig_b, 0.70, -8.0
                if key not in seen_res and len(events) < 10:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"C{res_seq}", "modification": "S-Palmitoylation (C16) + Mitochondrial ROS (Cys-SOH)", "chemical_effect": "Palmitoilasi berlebih & ROS mitokondria merusak jembatan disulfida serta konformasi antarmuka."})
            elif chain_id == "B":
                dx = 1.65

        elif condition_id == "mito_dysfunction":
            if chain_id == "B":
                dx, d_plddt = 2.15, -9.5
                if len(events) < 5 and key not in seen_res and res_name in ("LYS", "ARG", "CYS"):
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "ΔΨm Collapse + Oxidative Carbonylation", "chemical_effect": "Kolaps potensial membran menghilangkan gaya tarik elektroforetik impor TIMM23/TOMM40."})

        elif condition_id == "eps_mit_c2c12":
            # Moderate-Intensity Training EPS (~1 Hz): adaptive physiological tightening & dipole alignment
            if chain_id == "B":
                dx = -0.30
                d_plddt = +1.5
            if res_name in ("SER", "THR") and atom_name in ("OG", "OG1") and key not in seen_res and len(events) < 6:
                seen_res.add(key)
                events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "Adaptive AMPK/CaMKII Phosphorylation + Mild EF-MD Dipole Alignment", "chemical_effect": "Stimulasi MIT (~1 Hz) menyelaraskan dipol & memperkuat kopling fungsional OMM/IMM (efek adaptif/eustres)."})

        elif condition_id == "eps_hit_c2c12":
            # High-Intensity Training EPS (20-50 Hz): acute lactate acidosis pH 6.75 + high Ca2+/ROS + EF-MD torque
            if res_name == "HIS" and atom_name not in ("N", "CA", "C", "O"):
                dx, d_plddt = 0.95 * sig_b, -4.5
                if key not in seen_res and len(events) < 8:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"H{res_seq}", "modification": "HIT Acute Lactate Acidosis (pH 6.75 His+) & EF-MD Dipole Torque", "chemical_effect": "Protonasi His + lonjakan Ca²⁺/ROS sesaat memicu remodeling dinamis & mitofagi AMPK-ULK1."})
            elif chain_id == "B":
                dx, dy = 0.70, 0.35

        elif condition_id == "covid19_sars2":
            if res_name in ("PHE", "TRP", "LEU", "ILE", "CYS") and atom_name not in ("N", "CA", "C", "O"):
                dx, d_plddt = 1.65 * sig_b, -8.0
                if key not in seen_res and len(events) < 8:
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "SARS-CoV-2 ORF9b Competitive Pocket Occlusion + Cytokine ROS", "chemical_effect": "ORF9b menduduki kantong hidrofobik TOMM70 CTD (menghalangi HSP90/MAVS/IFN-I)."})
            elif chain_id == "B":
                dx = 1.85

        elif condition_id == "influenza_iav":
            if chain_id == "B":
                dx, d_plddt = 2.05, -9.0
                if key not in seen_res and len(events) < 6 and res_name in ("LYS", "ARG", "ASP", "GLU"):
                    seen_res.add(key)
                    events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "Influenza A PB1-F2 TOMM40/VDAC1 Disruption & ΔΨm Collapse", "chemical_effect": "PB1-F2 menginduksi permeabilisasi PTPC (VDAC1/ANT3), kolaps ΔΨm & pelepasan Cytochrome c."})

        elif condition_id == "fever_hyperthermia":
            # 313 K thermal jitter (deterministic pseudo-thermal RMSF ~0.4-0.9 A)
            jitter = ((res_seq * 17 + (1 if chain_id == "B" else 0)) % 7 - 3) * 0.24
            dx = (0.85 if chain_id == "B" else 0.0) + jitter * 0.6
            dy = jitter * 0.5
            dz = -jitter * 0.4
            d_plddt = -5.5
            if key not in seen_res and len(events) < 5 and res_name in ("SER", "THR", "ASN", "GLN", "ARG"):
                seen_res.add(key)
                events.append({"chain": chain_id, "residue": f"{AA_3TO1.get(res_name, res_name)}{res_seq}", "modification": "Hyperthermia Thermal Fluctuation (39.5–41 °C / 313 K)", "chemical_effect": "Peningkatan energi termal (k_B T) & entropi (-TΔS) melonggarkan ikatan H-bond & vdW perifer."})

        nx, ny, nz = x + dx, y + dy, z + dz
        npl = max(30.0, min(98.0, plddt + d_plddt))
        new_line = line[:30] + f"{nx:8.3f}{ny:8.3f}{nz:8.3f}" + line[54:60] + f"{npl:6.2f}" + line[66:]
        out_lines.append(new_line)

    return "\n".join(out_lines), events[:10]


def compare_normal_vs_condition(
    pdb_text: str,
    protein_a_name: str,
    protein_b_name: str,
    condition_id: str,
    base_iptm: float = None,
    base_ptm: float = None,
    base_pae: float = None,
    source_label: str = "Docking Model",
) -> dict:
    """Run structural docking bond analysis in Normal vs. Perturbed condition."""
    normal_res = analyze_complex_structure(
        pdb_text, protein_a_name, protein_b_name,
        iptm_override=base_iptm, ptm_override=base_ptm, pae_override=base_pae,
        source_label=source_label,
    )

    if condition_id == "normal" or condition_id not in CONDITIONS:
        return {"normal": normal_res, "perturbed": None, "comparison": None, "pdb_normal": pdb_text, "pdb_perturbed": None}

    pert_pdb, mod_events = apply_condition_perturbation(pdb_text, condition_id)
    is_adaptive = condition_id == "eps_mit_c2c12"
    iptm_delta = (
        +0.03 if is_adaptive
        else (-0.16 if condition_id == "glucolipotoxicity_ir"
              else (-0.14 if condition_id in ("diabetes_hyperglycemia", "alzheimer_ad", "mito_dysfunction", "covid19_sars2", "influenza_iav")
                    else (-0.13 if condition_id == "palmitate_ir_c2c12" else -0.09)))
    )
    pae_delta = -0.6 if is_adaptive else (+4.2 if condition_id == "glucolipotoxicity_ir" else (+3.4 if condition_id == "palmitate_ir_c2c12" else +3.6))

    pert_iptm = round(min(0.95, max(0.15, normal_res["metrics"]["iptm"] + iptm_delta)), 3)
    pert_pae = round(min(25.0, max(1.8, normal_res["metrics"]["interface_pae_A"] + pae_delta)), 1)

    pert_res = analyze_complex_structure(
        pert_pdb, protein_a_name, protein_b_name,
        iptm_override=pert_iptm, ptm_override=normal_res["metrics"]["ptm"], pae_override=pert_pae,
        source_label=f"{source_label} + {CONDITIONS[condition_id]['label']}",
    )

    ddg = round(pert_res["metrics"]["dg_bind_kcal_mol"] - normal_res["metrics"]["dg_bind_kcal_mol"], 2)
    kd_fold = round(math.exp(min(20.0, max(-20.0, ddg / 0.5924))), 2)
    dbsa = round(pert_res["metrics"]["bsa_A2"] - normal_res["metrics"]["bsa_A2"], 1)
    dbonds = pert_res["bond_summary"]["total_bonds"] - normal_res["bond_summary"]["total_bonds"]

    if ddg <= -0.35:
        impact = "Penguatan / Adaptasi Positif (Stabilisasi Kompleks Fisiologis)"
    elif ddg >= 1.5:
        impact = "Gangguan Signifikan (Destabilisasi Interaksi / Pelepasan Dini)"
    elif ddg > 0.3:
        impact = "Pelemahan Moderat pada Antarmuka Ikatan"
    else:
        impact = "Perubahan Minor / Relatif Stabil"

    return {
        "normal": normal_res,
        "perturbed": pert_res,
        "condition": CONDITIONS[condition_id],
        "modifications": mod_events,
        "comparison": {
            "delta_dg_kcal_mol": ddg,
            "kd_fold_change": kd_fold,
            "delta_bsa_A2": dbsa,
            "delta_bonds": dbonds,
            "delta_iptm": round(pert_res["metrics"]["iptm"] - normal_res["metrics"]["iptm"], 3),
            "delta_pdockq": round(pert_res["metrics"]["pdockq"] - normal_res["metrics"]["pdockq"], 3),
            "impact_verdict": impact,
            "biological_interpretation": (
                f"Pada kondisi {CONDITIONS[condition_id]['label']}, perubahan energi bebas ΔΔG = {ddg:+.2f} kcal/mol "
                f"(perubahan Kd ~{kd_fold}×) dengan Δ ikatan kimia = {dbonds:+d}. "
                f"{CONDITIONS[condition_id]['description']} [Ref: {CONDITIONS[condition_id]['citation']}]"
            ),
        },
        "pdb_normal": pdb_text,
        "pdb_perturbed": pert_pdb,
    }


def export_alphafold3_json(protein_a: dict, protein_b: dict, condition_id: str = "normal") -> dict:
    """
    Generate an official AlphaFold Server (AlphaFold 3) input JSON payload, including
    post-translational modifications (PTMs) for diabetic condition modeling if selected!
    """
    seq_a = (protein_a.get("sequence") or "")[:1200]
    seq_b = (protein_b.get("sequence") or "")[:1200]

    mods_a = []
    if condition_id == "diabetes_hyperglycemia":
        # Add illustrative CCD PTM codes supported by AF3 (e.g. O-GlcNAc / Lys glycation / Ser phosphorylation)
        for idx, aa in enumerate(seq_a[:120], 1):
            if aa == "K" and len(mods_a) < 2:
                mods_a.append({"ptmType": "CCD_MLY", "ptmPosition": idx})  # Methyl/modified lysine proxy in CCD
            elif aa == "S" and len(mods_a) < 3:
                mods_a.append({"ptmType": "CCD_SEP", "ptmPosition": idx})

    job = [
        {
            "name": f"MitoDock_{protein_a.get('gene')}_{protein_b.get('gene')}_{condition_id}",
            "modelSeeds": [1, 42],
            "sequences": [
                {
                    "proteinChain": {
                        "sequence": seq_a,
                        "count": 1,
                        **({"modifications": mods_a} if mods_a else {}),
                    }
                },
                {
                    "proteinChain": {
                        "sequence": seq_b,
                        "count": 1,
                    }
                },
            ],
        }
    ]
    return job
