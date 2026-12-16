"""
Literature Knowledge Base, Parameter Thresholds, and Non-Canonical Mitochondrial
Protein Classification Reference Engine.
All thresholds and citations reflect peer-reviewed structural biology and
mitochondrial proteomics literature.
"""

MITO_CORE_PANEL = [
    {
        "gene": "TOMM40",
        "uniprot_human": "O96008",
        "uniprot_mouse": "Q9QYA2",
        "uniprot_rat": "Q75Q40",
        "role": "OMM Translocase Pore (β-barrel)",
        "compartment": "Outer Mitochondrial Membrane (OMM)",
        "mechanism": "Main protein-conducting channel of the TOM complex; mediates import of cytosolic precursors across the OMM.",
    },
    {
        "gene": "TOMM20",
        "uniprot_human": "Q15388",
        "uniprot_mouse": "Q9DCC8",
        "uniprot_rat": "Q62760",
        "role": "OMM Presequence Receptor",
        "compartment": "Outer Mitochondrial Membrane (OMM)",
        "mechanism": "Recognizes N-terminal amphipathic mitochondrial targeting sequences (MTS) via hydrophobic groove and hands off to TOMM40.",
    },
    {
        "gene": "TOMM22",
        "uniprot_human": "Q9NS69",
        "uniprot_mouse": "Q9CPQ3",
        "uniprot_rat": "Q75Q41",
        "role": "OMM Central TOM Receptor",
        "compartment": "Outer Mitochondrial Membrane (OMM)",
        "mechanism": "Bridges TOMM20/TOMM70 to TOMM40 pore and coordinates IMS handoff to TIMM23.",
    },
    {
        "gene": "TOMM70",
        "uniprot_human": "O94826",
        "uniprot_mouse": "Q9CZW5",
        "uniprot_rat": "Q75Q39",
        "role": "OMM Internal-Signal & Chaperone Receptor",
        "compartment": "Outer Mitochondrial Membrane (OMM)",
        "mechanism": "Recognizes non-canonical / internal hydrophobic targeting signals and HSP70/HSP90-bound cytosolic proteins.",
    },
    {
        "gene": "TIMM23",
        "uniprot_human": "O14925",
        "uniprot_mouse": "Q9WTQ8",
        "uniprot_rat": "O35093",
        "role": "IMM Presequence Translocase Channel",
        "compartment": "Inner Mitochondrial Membrane (IMM)",
        "mechanism": "ΔΨm-dependent inner membrane pore importing matrix and IMM proteins via PAM motor (HSPA9/mtHSP70).",
    },
    {
        "gene": "TIMM22",
        "uniprot_human": "Q9Y584",
        "uniprot_mouse": "Q9CQ85",
        "uniprot_rat": "Q99595",
        "role": "IMM Carrier Translocase",
        "compartment": "Inner Mitochondrial Membrane (IMM)",
        "mechanism": "Inserts multi-pass hydrophobic metabolite carriers (SLC25 family) into the IMM independently of N-terminal MTS.",
    },
    {
        "gene": "TIMM17A",
        "uniprot_human": "Q99595",
        "uniprot_mouse": "Q9Z0V8",
        "uniprot_rat": "O35094",
        "role": "IMM TIM23 Core Subunit (TIMM17)",
        "compartment": "Inner Mitochondrial Membrane (IMM)",
        "mechanism": "Forms the structural/voltage-gating partner with TIMM23 regulating lateral release vs matrix translocation.",
    },
    {
        "gene": "VDAC1",
        "uniprot_human": "P21796",
        "uniprot_mouse": "Q60932",
        "uniprot_rat": "Q9Z2L0",
        "role": "OMM Voltage-Dependent Anion Channel (VDAC)",
        "compartment": "Outer Mitochondrial Membrane (OMM)",
        "mechanism": "Major OMM metabolite/ATP/Ca2+ porin; docking hub for Hexokinase-2 (HK2), BCL2/BAX, and cytosolic signaling kinases in metabolism & diabetes.",
    },
    {
        "gene": "SDHA",
        "uniprot_human": "P31040",
        "uniprot_mouse": "Q8K2B3",
        "uniprot_rat": "Q920L2",
        "role": "Complex II Flavoprotein Subunit",
        "compartment": "Inner Mitochondrial Membrane / Matrix Face",
        "mechanism": "Links TCA cycle (succinate oxidation) to ETC; sensitive to diabetic ROS/succinate accumulation and pseudohypoxia.",
    },
    {
        "gene": "CYCS",
        "uniprot_human": "P99999",
        "uniprot_mouse": "P62897",
        "uniprot_rat": "P62898",
        "role": "Cytochrome c Electron Carrier",
        "compartment": "Intermembrane Space (IMS)",
        "mechanism": "Transfers electrons Complex III -> IV; release into cytosol triggers Apaf-1 apoptosome activation.",
    },
]

PARAMETER_THRESHOLDS = [
    {
        "id": "plddt",
        "category": "AlphaFold Confidence",
        "name": "pLDDT (Predicted Local Distance Difference Test)",
        "unit": "0–100 (%)",
        "thresholds": [
            {"range": ">= 90%", "meaning": "Sangat Tinggi (Very High) — backbone dan orientasi rantai samping sangat akurat; cocok untuk analisis ikatan atomik detail.", "status": "optimal"},
            {"range": "80% – 89.9%", "meaning": "Tinggi / Konfiden — lipatan lokal akurat; ikatan residu antarmuka dapat dipercaya.", "status": "good"},
            {"range": "70% – 79.9%", "meaning": "Sedang-Baik (Perlu Kehati-hatian) — jika <80% di area antarmuka, orientasi side-chain bisa bergeser 1–2 Å; wajib verifikasi dengan PAE & jenis ikatan.", "status": "warning"},
            {"range": "50% – 69.9%", "meaning": "Rendah (Low Confidence) — struktur loop fleksibel atau conformationally dynamic; jangan simpulkan ikatan kaku.", "status": "caution"},
            {"range": "< 50%", "meaning": "Sangat Rendah / Intrinsically Disordered Region (IDR) — dalam isolasi tidak terlipat, namun bisa mengalami 'coupled folding upon binding' saat bertemu reseptor (mis. TOMM20).", "status": "danger"},
        ],
        "interpretation_under_80": "Jika kepercayaan AlphaFold (pLDDT) < 80% pada residu antarmuka, artinya posisi rantai samping (side-chain rotamer) memiliki ketidakpastian koordinat yang dapat mengubah jarak donor-akseptor sebesar ±1–3 Å. Untuk ikatan hidrogen (≤3.5 Å) atau salt bridge (≤4.0 Å), pLDDT < 80% menandakan interaksi masih mungkin terjadi secara dinamis (transient/fuzzy complex atau IDR), tetapi belum cukup kuat sebagai bukti ikatan kaku tanpa konfirmasi ipTM/PAE atau eksperimen (Co-IP/cross-linking).",
        "citation": "Jumper et al. (2021) Nature 596:583–589; Tunyasuvunakool et al. (2021) Nature 596:590–596."
    },
    {
        "id": "iptm",
        "category": "AlphaFold-Multimer Confidence",
        "name": "ipTM (Interface Predicted TM-score)",
        "unit": "0.00 – 1.00",
        "thresholds": [
            {"range": ">= 0.80", "meaning": "Antarmuka Kompleks Sangat Konfiden — geometri docking dua protein sangat konsisten antar model; bukti kuat interaksi/pelekatan fisik.", "status": "optimal"},
            {"range": "0.60 – 0.79", "meaning": "Twilight Zone / Moderat — interaksi lemah, transient, atau antarmuka kecil (<800 Å²); perlu didukung ikatan kimia spesifik & bukti STRING/biologi.", "status": "warning"},
            {"range": "< 0.60", "meaning": "Kemungkinan Tidak Berikatan / Posisi Relatif Tidak Terkunci — AlphaFold tidak yakin kedua protein membentuk kompleks stabil, atau hanya kontak tidak spesifik.", "status": "danger"},
        ],
        "interpretation_under_80": "ipTM < 0.80 (terutama < 0.60) menunjukkan bahwa meskipun monomer terlipat baik (pTM tinggi), antarmuka docking antar rantai masih ambigu atau berafinitas rendah.",
        "citation": "Evans et al. (2022) bioRxiv / AlphaFold-Multimer; O'Reilly et al. (2023) Nature Communications."
    },
    {
        "id": "pdockq",
        "category": "Docking Quality",
        "name": "pDockQ (Predicted DockQ Score)",
        "unit": "0.00 – 1.00",
        "thresholds": [
            {"range": ">= 0.50", "meaning": "High-Quality True PPI — akurasi struktur kompleks tinggi dan berpeluang besar benar-benar terjadi secara biologis.", "status": "optimal"},
            {"range": "0.23 – 0.49", "meaning": "Acceptable DockQ (CAPRI Threshold) — kompleks valid secara struktural; biasanya interaksi transient atau kompleks dengan antarmuka sedang.", "status": "good"},
            {"range": "< 0.23", "meaning": "Di Bawah Ambang Interaksi Valid — risiko false-positive tinggi; kemungkinan tidak berinteraksi langsung (atau butuh kofaktor/membran/PTM).", "status": "danger"},
        ],
        "citation": "Bryant, Pozzati & Elofsson (2022) Nature Communications 13:1265."
    },
    {
        "id": "pae",
        "category": "AlphaFold Alignment Error",
        "name": "Interface PAE (Predicted Aligned Error)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "< 5.0 Å", "meaning": "Sangat Ketat — posisi relatif Domain A terhadap Domain B sangat presisi; indikasi ikatan stabil/kuat.", "status": "optimal"},
            {"range": "5.0 – 12.0 Å", "meaning": "Moderat / Fleksibel — terjadi kontak namun ada kelenturan engsel atau transient encounter complex.", "status": "warning"},
            {"range": "> 15.0 Å", "meaning": "Tidak Terkunci — orientasi antar dua protein acak/tidak berinteraksi stabil.", "status": "danger"},
        ],
        "citation": "Jumper et al. (2021) Nature; Varadi et al. (2022) Nucleic Acids Res (AlphaFold DB)."
    },
    {
        "id": "hbond_dist",
        "category": "Chemical Bond Geometry",
        "name": "Jarak Ikatan Hidrogen (Donor–Akseptor N/O)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "2.2 – 2.8 Å", "meaning": "Ikatan Hidrogen Kuat (Strong/Charge-assisted H-bond) — kontribusi energi besar (~2–5 kcal/mol).", "status": "optimal"},
            {"range": "2.8 – 3.5 Å", "meaning": "Ikatan Hidrogen Standar — spesifisitas pengenalan antarmuka protein-protein (~0.5–2.0 kcal/mol).", "status": "good"},
            {"range": "> 3.5 Å", "meaning": "Terlalu Jauh untuk H-bond Langsung — hanya interaksi dipol lemah atau dijembatani molekul air (water-mediated).", "status": "warning"},
        ],
        "citation": "Baker & Hubbard (1984) Prog. Biophys. Mol. Biol. 44:97–179; McDonald & Thornton (1994) J. Mol. Biol. 238:777–793."
    },
    {
        "id": "salt_bridge",
        "category": "Chemical Bond Geometry",
        "name": "Salt Bridge / Ikatan Ionik (Lys/Arg/His+ ↔ Asp/Glu−)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "<= 4.0 Å", "meaning": "Salt Bridge Sejati (True Salt Bridge) — gaya elektrostatik + H-bond sangat kuat, mengunci spesifisitas pengenalan atau pelekatan.", "status": "optimal"},
            {"range": "4.0 – 6.0 Å", "meaning": "Long-Range Electrostatic Steering — membantu menarik dua protein berdekatan sebelum docking (encounter complex), namun bukan salt bridge kontak rapat.", "status": "warning"},
        ],
        "citation": "Barlow & Thornton (1983) J. Mol. Biol. 168:867–885; Kumar & Nussinov (2002) ChemBioChem 3:604–617."
    },
    {
        "id": "hydrophobic",
        "category": "Chemical Bond Geometry",
        "name": "Kontak Hidrofobik & Van der Waals (Nonpolar Heavy Atoms)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "3.4 – 4.5 Å", "meaning": "Inti Hidrofobik Rapat (Tight Hydrophobic Packing) — pendorong utama stabilitas termodinamika (hydrophobic effect) agar protein melekat.", "status": "optimal"},
            {"range": "4.5 – 5.5 Å", "meaning": "Kontak Van der Waals Lemah / Perifer — mendukung komplementaritas bentuk permukaan.", "status": "good"},
            {"range": "< 2.5 Å (non-covalent)", "meaning": "Steric Clash! — atom saling bertabrakan secara tidak fisik; menandakan artefak docking atau gangguan mutasi/PTM (mis. glikasi diabetes).", "status": "danger"},
        ],
        "citation": "Chothia & Janin (1975) Nature 256:705–708; Janin, Bahadur & Chakrabarti (2008) Q. Rev. Biophys. 41:133–180."
    },
    {
        "id": "bsa",
        "category": "Transient vs Stable Adhesion",
        "name": "Buried Surface Area (BSA / Interface Area)",
        "unit": "Å²",
        "thresholds": [
            {"range": ">= 1500 Å²", "meaning": "Pelekatan Stabil / Kompleks Obligat (Permanent/High-Affinity Adhesion) — luas kontak sangat besar; ciri kompleks tetap seperti sub-unit respirasi atau porin terikat erat.", "status": "optimal"},
            {"range": "800 – 1499 Å²", "meaning": "Kompleks Non-Obligat Moderat — bisa melekat stabil atau beralih konformasi tergantung ligan/fosforilasi/ΔΨm.", "status": "good"},
            {"range": "400 – 799 Å²", "meaning": "Interaksi Transient (Kiss-and-Run / Signaling / Transport Handoff) — ciri khas pengenalan MTS oleh TOMM20 (~500–750 Å²) atau fosforilasi kinase sementara.", "status": "warning"},
            {"range": "< 400 Å²", "meaning": "Kontak Kristal / Non-Spesifik — terlalu kecil untuk interaksi biologis yang bermakna kecuali didukung bukti kuat.", "status": "danger"},
        ],
        "citation": "Nooren & Thornton (2003) EMBO J. 22:3486–3492; Bahadur et al. (2004) J. Mol. Biol. 336:943–955."
    },
    {
        "id": "dg_kd",
        "category": "Thermodynamics & Affinity",
        "name": "Energi Bebas Ikatan (ΔG_bind) & Konstanta Disosiasi (Kd)",
        "unit": "kcal/mol & M",
        "thresholds": [
            {"range": "ΔG <= -10.0 kcal/mol (Kd < 50 nM)", "meaning": "Afinitas Sangat Tinggi / Melekat Erat — kompleks berumur panjang (half-life menit–jam).", "status": "optimal"},
            {"range": "-10.0 < ΔG <= -7.0 kcal/mol (Kd 50 nM – 10 µM)", "meaning": "Afinitas Sedang / Kompleks Dinamis — dapat melekat erat namun tetap responsif terhadap regulasi seluler/diabetes.", "status": "good"},
            {"range": "-7.0 < ΔG <= -4.5 kcal/mol (Kd 10 µM – 500 µM)", "meaning": "Interaksi Transient / Sementara — khas transfer protein ke TOMM40/TIMM23 atau interaksi sinyal sesaat.", "status": "warning"},
            {"range": "ΔG > -4.5 kcal/mol (Kd > 1 mM)", "meaning": "Sangat Lemah / Tidak Stabil — tidak membentuk ikatan bermakna secara fisiologis.", "status": "danger"},
        ],
        "citation": "Vangone & Bonvin (2015) eLife 4:e07454 (PRODIGY); Nooren & Thornton (2003) J. Mol. Biol. 325:991–1018."
    },
    {
        "id": "localization_tools",
        "category": "Mitochondrial Classification Tools",
        "name": "MitoCarta 3.0, COMPARTMENTS, DeepLoc 2.1, TargetP 2.0, DeepMito",
        "unit": "Probabilitas / Skor 0–1 atau 0–5",
        "thresholds": [
            {"range": "MitoCarta 3.0 = Yes", "meaning": "Protein Mitokondria Kanonik Terkurasi (1.136 gen manusia / 1.140 mencit dengan bukti MS/MS, GFP, dan literatur).", "status": "optimal"},
            {"range": "COMPARTMENTS >= 4.0 / 5.0", "meaning": "Bukti Kuat Lokalitas Mitokondria lintas Knowledge + Experiments + Text Mining (JensenLab).", "status": "good"},
            {"range": "DeepLoc 2.1 Mito >= 0.50 & TargetP 2.0 mTP >= 0.50", "meaning": "Memiliki Sinyal Target N-Terminal Klasik (MTS) untuk jalur impor kanonik TOMM20 → TOMM40 → TIMM23.", "status": "good"},
            {"range": "MitoCarta = No, tetapi TargetP mTP < 0.30 & Interaksi Kuat dengan TOMM/VDAC/TIMM", "meaning": "Kandidat Kuat Non-Canonical Mitochondrial Protein (Dual-Localized / Internal Signal / Moonlighting / Stress-Translocated)!", "status": "warning"},
        ],
        "citation": "Rath et al. (2021) Nucleic Acids Res (MitoCarta 3.0); Binder et al. (2014) Database (COMPARTMENTS); Thumuluri et al. (2022) Nucleic Acids Res (DeepLoc 2); Almagro Armenteros et al. (2019) Life Sci Alliance (TargetP 2.0); Savojardo et al. (2020) Bioinformatics (DeepMito)."
    },
]

# Curated rich database for fast offline fallback & accurate scientific annotation
# Includes canonical mitochondrial proteins + well-studied non-canonical mitochondrial proteins
# across Human (9606), Mouse (10090), and Rat (10116)
CURATED_PROTEINS = {
    "TOMM40": {
        "name": "Mitochondrial import receptor subunit TOM40 homolog",
        "mitocarta": True, "mitopathways": ["Protein import, sorting and homeostasis -> TOM complex"],
        "submito": "OMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "O96008", "10090": "Q9QYA2", "10116": "Q75Q40"},
        "length": 361, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial OMM Translocase Pore",
        "literature_summary": "Beta-barrel channel forming the central translocation pore of the TOM complex in the outer mitochondrial membrane.",
        "seq_head": "MGNVLAASSPPAGPPPPPAPALVGLPPPPPSPPGFTLPPLGGSLGAGTSTSRSSERTPGA"
    },
    "TOMM20": {
        "name": "Mitochondrial import receptor subunit TOM20 homolog",
        "mitocarta": True, "mitopathways": ["Protein import, sorting and homeostasis -> TOM complex"],
        "submito": "OMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "Q15388", "10090": "Q9DCC8", "10116": "Q62760"},
        "length": 145, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial OMM Presequence Receptor",
        "literature_summary": "Cytosolic-facing receptor with hydrophobic pocket recognizing amphipathic N-terminal MTS helices.",
        "seq_head": "MVGRNSAIAAGVCGALFIGYCIYFDRKRRSDPNFKNRLRERRKKQKLAKERAGLSKLPDL"
    },
    "TOMM22": {
        "name": "Mitochondrial import receptor subunit TOM22 homolog",
        "mitocarta": True, "mitopathways": ["Protein import, sorting and homeostasis -> TOM complex"],
        "submito": "OMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "Q9NS69", "10090": "Q9CPQ3", "10116": "Q75Q41"},
        "length": 142, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial OMM Central Receptor",
        "literature_summary": "Acts as a receptor and structural organizer linking TOMM20/TOMM70 to TOMM40 and IMS TIMM23.",
        "seq_head": "MAAAVAAAGAGEPQSPDELLPKGDAEKPEEELEEDDDEELDETLSERLWGLTEMFPERVR"
    },
    "TOMM70": {
        "name": "Mitochondrial import receptor subunit TOM70",
        "mitocarta": True, "mitopathways": ["Protein import, sorting and homeostasis -> TOM complex"],
        "submito": "OMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "O94826", "10090": "Q9CZW5", "10116": "Q75Q39"},
        "length": 608, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial OMM Chaperone/Internal-Signal Receptor",
        "literature_summary": "TPR-domain receptor that binds HSP70/HSP90 and non-canonical or hydrophobic carrier precursors.",
        "seq_head": "MAASKPVEAAVVAAAVPSSGSGVGGGGTAGPGTGGLPRWQLALAVGAPLLLGAGAIYLWS"
    },
    "TIMM23": {
        "name": "Mitochondrial import inner membrane translocase subunit Tim23",
        "mitocarta": True, "mitopathways": ["Protein import, sorting and homeostasis -> TIM23 complex"],
        "submito": "IMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "O14925", "10090": "Q9WTQ8", "10116": "O35093"},
        "length": 209, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial IMM Presequence Channel",
        "literature_summary": "Voltage-gated inner membrane channel driving matrix import via ΔΨm and PAM motor.",
        "seq_head": "MEGGGGGGDFGGSGSGGGVTGLRGSWRRGGVGLGGGLGSAGVPGPGPGPSGPASLLGVLF"
    },
    "TIMM22": {
        "name": "Mitochondrial import inner membrane translocase subunit Tim22",
        "mitocarta": True, "mitopathways": ["Protein import, sorting and homeostasis -> TIM22 complex"],
        "submito": "IMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "Q9Y584", "10090": "Q9CQ85", "10116": "Q99595"},
        "length": 194, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial IMM Carrier Translocase",
        "literature_summary": "Inserts multi-pass metabolite carriers lacking N-terminal MTS into the inner membrane.",
        "seq_head": "MAATAAAPAGAGGEPGGPGGPGGPGGPGGPGVGGGGGGGGAGGGGGPRGGGRGGGRRRLR"
    },
    "TIMM17A": {
        "name": "Mitochondrial import inner membrane translocase subunit Tim17-A",
        "mitocarta": True, "mitopathways": ["Protein import, sorting and homeostasis -> TIM23 complex"],
        "submito": "IMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "Q99595", "10090": "Q9Z0V8", "10116": "O35094"},
        "length": 171, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial IMM TIM23 Core Partner",
        "literature_summary": "Essential partner of TIMM23 regulating gating and lateral insertion into the IMM.",
        "seq_head": "MEEYAREPCPWRIVDDCGGAFTMGTIGGGIFQAIKGFRNSPVGVNHRLRGSLTAIKTRTP"
    },
    "VDAC1": {
        "name": "Voltage-dependent anion-selective channel protein 1",
        "mitocarta": True, "mitopathways": ["Metabolite transport -> OMM porin", "Apoptosis"],
        "submito": "OMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "P21796", "10090": "Q60932", "10116": "Q9Z2L0"},
        "length": 283, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial OMM Metabolic Porin & Docking Hub",
        "literature_summary": "19-stranded beta-barrel mediating ATP/metabolite flux and docking HK2, BCL2, and signaling kinases; dysregulated in diabetic cardiomyopathy and β-cell glucotoxicity.",
        "seq_head": "MAVPPTYADLGKSARDVFTKGYGFGLIKLDLKTKSENGLEFTSSGSANTETTKVTGSLET"
    },
    "SDHA": {
        "name": "Succinate dehydrogenase [ubiquinone] flavoprotein subunit",
        "mitocarta": True, "mitopathways": ["OXPHOS -> Complex II", "Metabolism -> TCA cycle"],
        "submito": "IMM", "compartments_mito": 5.0,
        "uniprot": {"9606": "P31040", "10090": "Q8K2B3", "10116": "Q920L2"},
        "length": 664, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial Complex II / TCA Enzyme",
        "literature_summary": "Nuclear-encoded matrix-facing IMM subunit carrying an N-terminal MTS; central hub for succinate oxidation and diabetic ROS reverse electron transport.",
        "seq_head": "MSGVRGLSRLLSARRLALAKAWPTVLQTGTRGFHFTVDGNKRASAKVSDSISAQYPVVDH"
    },
    "CYCS": {
        "name": "Cytochrome c",
        "mitocarta": True, "mitopathways": ["OXPHOS -> Cytochrome c", "Apoptosis -> Intrinsic pathway"],
        "submito": "IMS", "compartments_mito": 5.0,
        "uniprot": {"9606": "P99999", "10090": "P62897", "10116": "P62898"},
        "length": 105, "is_canonical_mito": True,
        "function_class": "Canonical Mitochondrial IMS Electron Carrier & Apoptotic Trigger",
        "literature_summary": "Heme protein in the IMS lacking classical cleavable MTS (imported via MIA40/apocytochrome route); acts as electron shuttle and apoptotic trigger.",
        "seq_head": "MGDVEKGKKIFIMKCSQCHTVEKGGKHKTGPNLHGLFGRKTGQAPGYSYTAANKNKGIIW"
    },
    # Well-characterized Non-Canonical Mitochondrial Proteins (Dual-localized / Cryptic / Moonlighting)
    "STAT3": {
        "name": "Signal transducer and activator of transcription 3",
        "mitocarta": False, "mitopathways": [],
        "submito": "Dual (Cytosol/Nucleus/IMM-Matrix)", "compartments_mito": 3.8,
        "uniprot": {"9606": "P40763", "10090": "P42227", "10116": "P52631"},
        "length": 770, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Moonlighting Transcription Factor / OXPHOS Regulator)",
        "literature_summary": "Lacks classical MTS; Ser727-phosphorylated STAT3 interacts with GRIM-19/TOMM20/HSP70 to enter mitochondria, supporting Complex I/II (SDHA) activity and limiting ROS; impaired in diabetic insulin resistance (Wegrzyn et al., Science 2009; Tammineni et al., JBC 2013).",
        "seq_head": "MAQWNQLQQLDTRYLEQLHQLYSDSFPMELRQFLAPWIESQDWAYAASKESHATLVFHNL"
    },
    "HK2": {
        "name": "Hexokinase-2",
        "mitocarta": False, "mitopathways": [],
        "submito": "OMM (Cytosol-OMM tethered)", "compartments_mito": 4.2,
        "uniprot": {"9606": "P52789", "10090": "O08528", "10116": "P27881"},
        "length": 917, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (OMM-Tethered Metabolic Sensor)",
        "literature_summary": "Uses an N-terminal hydrophobic 15-aa OMM anchor (not a matrix MTS) to bind directly to VDAC1, coupling mitochondrial ATP to glycolysis and blocking BAX/Cytochrome c release; dissociates from VDAC1 during diabetes/hyperglycemia (Pastorino et al., JBC 2002; Robey & Hay, Oncogene 2006).",
        "seq_head": "MIASHLLAYFFTELNHDQVQKVDQYLYHMRLSDETLLEISKRFRKEMEKGLGATTHPTAA"
    },
    "AKT1": {
        "name": "RAC-alpha serine/threonine-protein kinase (PKB)",
        "mitocarta": False, "mitopathways": [],
        "submito": "Cytosol / OMM / IMM-transient", "compartments_mito": 3.3,
        "uniprot": {"9606": "P31749", "10090": "P31750", "10116": "P47196"},
        "length": 480, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Insulin-Signaling Kinase Translocator)",
        "literature_summary": "Translocates to OMM/IMS upon insulin/PI3K activation to phosphorylate HK2, GSK3B, and ATP synthase beta; suppressed or O-GlcNAcylated in diabetic insulin resistance (Bijur & Jope, J Neurochem 2003; Miyamoto et al., Circ Res 2008).",
        "seq_head": "MSDVAIVKEGWLHKRGEYIKTWRPRYFLLKNDGTFIGYKERPQDVDQREAPLNNFSVAQC"
    },
    "TP53": {
        "name": "Cellular tumor antigen p53",
        "mitocarta": False, "mitopathways": [],
        "submito": "Nucleus / OMM / Matrix (stress)", "compartments_mito": 3.7,
        "uniprot": {"9606": "P04637", "10090": "P02340", "10116": "P10361"},
        "length": 393, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Stress-Induced OMM/Matrix Translocator)",
        "literature_summary": "Rapidly translocates to OMM under oxidative/diabetic stress without an MTS, binding BCL2/VDAC1 and entering matrix via mtHSP70/TOMM40 to regulate mtDNA and Cytochrome c release (Marchenko et al., JBC 2000; Vaseva et al., Cell 2012).",
        "seq_head": "MEEPQSDPSVEPPLSQETFSDLWKLLPENNVLSPLPSQAMDDLMLSPDDIEQWFTEDPGP"
    },
    "GSK3B": {
        "name": "Glycogen synthase kinase-3 beta",
        "mitocarta": False, "mitopathways": [],
        "submito": "Cytosol / OMM / Matrix", "compartments_mito": 3.6,
        "uniprot": {"9606": "P49841", "10090": "Q9WV60", "10116": "P18266"},
        "length": 420, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Cryptic N-Terminal Domain / VDAC1 & mPTP Regulator)",
        "literature_summary": "Contains an internal/cryptic N-terminal targeting motif allowing TOMM20/TIMM23-assisted entry or OMM VDAC1 phosphorylation; hyperactive in diabetes promoting mPTP opening and Cytochrome c release (King et al., JBC 2008; Tanno et al., Cardiovasc Res 2014).",
        "seq_head": "MSGRPRTTSFAESCKPVQQPSAFGSMKVSRDKDGSKVTTVVATPGQGPDRPQEVSYTDTK"
    },
    "GAPDH": {
        "name": "Glyceraldehyde-3-phosphate dehydrogenase",
        "mitocarta": False, "mitopathways": [],
        "submito": "Cytosol / OMM / IMS-Matrix (stress/diabetes)", "compartments_mito": 3.5,
        "uniprot": {"9606": "P04406", "10090": "P16858", "10116": "P04797"},
        "length": 335, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Moonlighting Glycolytic-Apoptotic Switch)",
        "literature_summary": "Associates with VDAC1 and undergoes S-nitrosylation/oxidative modification in hyperglycemia/diabetes, promoting mitochondrial accumulation, mitophagy impairment, and Cytochrome c release (Tarze et al., Oncogene 2007;Yogalingam et al., JBC 2013).",
        "seq_head": "MGKVKVGVNGFGRIGRLVTRAAFNSGKVDIVAINDPFIDLNYMVYMFQYDSTHGKFHGTV"
    },
    "PKM": {
        "name": "Pyruvate kinase PKM (PKM2)",
        "mitocarta": False, "mitopathways": [],
        "submito": "Cytosol / OMM (stress)", "compartments_mito": 3.1,
        "uniprot": {"9606": "P14618", "10090": "P52480", "10116": "P11980"},
        "length": 531, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Metabolic Stress OMM Protector)",
        "literature_summary": "Translocates to OMM under oxidative stress via HSP90/TOMM20 axis to phosphorylate BCL2/VDAC3 and prevent Cytochrome c release; downregulated in diabetic nephropathy (Liang et al., Nat Cell Biol 2017; Qi et al., Nat Med 2017).",
        "seq_head": "MSKPHSEAGTAFIQTQQLHAAMADTFLEHMCRLDIDSPPITARNTGIICTIGPASRSVET"
    },
    "PRKN": {
        "name": "E3 ubiquitin-protein ligase parkin",
        "mitocarta": False, "mitopathways": [],
        "submito": "Cytosol -> OMM (mitophagy)", "compartments_mito": 4.4,
        "uniprot": {"9606": "O60260", "10090": "Q9WVS6", "10116": "Q9JK66"},
        "length": 465, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (PINK1-Recruited OMM Quality-Control Ligase)",
        "literature_summary": "Cytosolic E3 ligase recruited specifically to damaged OMM (TOMM20/VDAC1) by PINK1 when ΔΨm collapses; disrupted in diabetic cardiomyopathy and neurodegeneration (Narendra et al., JCB 2008).",
        "seq_head": "MIVFVRFNSSHGFPVEVDSDTSIFQLKEVVAKRQGVPADQLRVIFAGKELRNDWTVQNCD"
    },
    "SNCA": {
        "name": "Alpha-synuclein",
        "mitocarta": False, "mitopathways": [],
        "submito": "Cytosol / OMM (TOMM20) / IMS", "compartments_mito": 3.9,
        "uniprot": {"9606": "P37840", "10090": "O55042", "10116": "P37377"},
        "length": 140, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Cryptic N-Terminal Lipid-Binding / TOMM20 Blocker)",
        "literature_summary": "Lacks canonical MPP cleavage site but its N-terminal amphipathic helix binds directly to TOMM20 and VDAC1, blocking TOMM20-TOMM22 import of respiratory proteins and impairing Complex I/II (Di Maio et al., Sci Transl Med 2016).",
        "seq_head": "MDVFMKGLSKAKEGVVAAAEKTKQGVAEAAGKTKEGVLYVGSKTKEGVVHGVATVAEKTK"
    },
    "BAX": {
        "name": "Apoptosis regulator BAX",
        "mitocarta": True, "mitopathways": ["Apoptosis -> BCL2 family"],
        "submito": "Cytosol -> OMM (regulated)", "compartments_mito": 4.8,
        "uniprot": {"9606": "Q07812", "10090": "Q07813", "10116": "Q63690"},
        "length": 192, "is_canonical_mito": True,
        "function_class": "Dual-Localized Canonical Mitochondrial OMM Pore-Forming Pro-Apoptotic Protein",
        "literature_summary": "Cycles between cytosol and OMM via TOMM22/VDAC2; oligomerizes in OMM upon stress to release Cytochrome c.",
        "seq_head": "MDGSGEQPRGGGPTSSEQIMKTGALLLQGFIQDRAGRMGGEAPELALDPVPQDASTKKLS"
    },
    "MAPK1": {
        "name": "Mitogen-activated protein kinase 1 (ERK2)",
        "mitocarta": False, "mitopathways": [],
        "submito": "Cytosol / Nucleus / OMM-IMS", "compartments_mito": 2.9,
        "uniprot": {"9606": "P28482", "10090": "P63085", "10116": "P63086"},
        "length": 360, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Protein (Signaling Kinase Docked via VDAC1/TOMM)",
        "literature_summary": "Interacts transiently with VDAC1 and StAR/TOMM complexes in OMM/IMS to regulate mitochondrial dynamics (DRP1) and steroidogenesis (Galli et al., PLoS One 2009).",
        "seq_head": "MAAAAAAGAGPEMVRGQVFDVGPRYTNLSYIGEGAYGMVCSAYDNVNKVRVAIKKISPFE"
    },
    "SIRT1": {
        "name": "NAD-dependent protein deacetylase sirtuin-1",
        "mitocarta": False, "mitopathways": [],
        "submito": "Nucleus / Cytosol (Indirect Mito Regulator)", "compartments_mito": 2.1,
        "uniprot": {"9606": "Q96EB6", "10090": "Q923E4", "10116": "A0A0G2K7B8"},
        "length": 747, "is_canonical_mito": False,
        "function_class": "Non-Mitochondrial Nuclear/Cytosolic Metabolic Regulator (PGC-1α Axis)",
        "literature_summary": "Primarily nuclear/cytosolic deacetylase regulating mitochondrial biogenesis transcriptionally via PGC-1α rather than direct TOMM/TIMM translocation.",
        "seq_head": "MADEAALALQPGGSPSAAGADREAASSSAGEPLRKRPRRDGPGLERSPGEPGGAAPEREV"
    },
    "MB": {
        "name": "Myoglobin",
        "mitocarta": False, "mitopathways": [],
        "submito": "Sarcoplasm / Extrinsic-Mito Interface (CYCS)", "compartments_mito": 2.9,
        "uniprot": {"9606": "P02144", "10090": "P04247", "10116": "Q9QZ76"},
        "length": 154, "is_canonical_mito": False,
        "function_class": "Non-Canonical Mitochondrial Interactor (Heme O2/NO Carrier & Cytochrome c Redox Partner)",
        "literature_summary": "Sarcoplasmic monomeric heme protein lacking an N-terminal MTS; regulates mitochondrial respiration via O2 delivery, nitrite reductase NO scavenging, and redox/peroxidase interaction with Cytochrome c (CYCS); susceptible to diabetic AGE glycation on surface lysines (PubMed:30918256, 32891753, 34679218).",
        "seq_head": "MGLSDGEWQLVLNVWGKVEADIPGHGQEVLIRLFKGHPETLEKFDKFKHLKSEDEMKASE"
    },
}


PARAMETER_THRESHOLDS_EN = [
    {
        "id": "plddt",
        "category": "AlphaFold Confidence",
        "name": "pLDDT (Predicted Local Distance Difference Test)",
        "unit": "0–100 (%)",
        "thresholds": [
            {"range": ">= 90%", "meaning": "Very High — backbone and side-chain orientations are highly accurate; suitable for atomic-level bond analysis.", "status": "optimal"},
            {"range": "80% – 89.9%", "meaning": "High / Confident — local fold is accurate; predicted interface residue contacts are reliable.", "status": "good"},
            {"range": "70% – 79.9%", "meaning": "Moderate-Good (Use Caution) — when <80% at the interface, side-chain rotamers may shift by 1–2 Å; verify with PAE and bond geometry.", "status": "warning"},
            {"range": "50% – 69.9%", "meaning": "Low Confidence — flexible loop or conformationally dynamic region; do not infer rigid binding.", "status": "caution"},
            {"range": "< 50%", "meaning": "Very Low / Intrinsically Disordered Region (IDR) — unstructured in isolation, though capable of coupled folding upon receptor binding (e.g., TOMM20).", "status": "danger"},
        ],
        "interpretation_under_80": "When AlphaFold confidence (pLDDT) is < 80% at interface residues, side-chain rotamer coordinates carry ±1–3 Å uncertainty. For hydrogen bonds (≤3.5 Å) or salt bridges (≤4.0 Å), pLDDT < 80% indicates a possible dynamic/transient or fuzzy interaction rather than rigid adhesion unless confirmed by ipTM/PAE or wet-lab validation (Co-IP/cross-linking).",
        "citation": "Jumper et al. (2021) Nature 596:583–589; Tunyasuvunakool et al. (2021) Nature 596:590–596."
    },
    {
        "id": "iptm",
        "category": "AlphaFold-Multimer Confidence",
        "name": "ipTM (Interface Predicted TM-score)",
        "unit": "0.00 – 1.00",
        "thresholds": [
            {"range": ">= 0.80", "meaning": "High-Confidence Complex Interface — inter-chain docking geometry is highly consistent across models; strong evidence of physical binding/adhesion.", "status": "optimal"},
            {"range": "0.60 – 0.79", "meaning": "Twilight Zone / Moderate — weak, transient, or small interface (<800 Å²); requires supporting specific chemical bonds and STRING/biological evidence.", "status": "warning"},
            {"range": "< 0.60", "meaning": "Unlikely Physical Binding / Unlocked Orientation — AlphaFold is uncertain whether both proteins form a stable complex, or only non-specific contacts occur.", "status": "danger"},
        ],
        "interpretation_under_80": "ipTM < 0.80 (especially < 0.60) indicates that even if individual monomers fold well (high pTM), the inter-chain docking interface remains ambiguous or low-affinity.",
        "citation": "Evans et al. (2022) bioRxiv / AlphaFold-Multimer; O'Reilly et al. (2023) Nature Communications."
    },
    {
        "id": "pdockq",
        "category": "Docking Quality",
        "name": "pDockQ (Predicted DockQ Score)",
        "unit": "0.00 – 1.00",
        "thresholds": [
            {"range": ">= 0.50", "meaning": "High-Quality True PPI — high structural complex accuracy with strong probability of a biologically real interaction.", "status": "optimal"},
            {"range": "0.23 – 0.49", "meaning": "Acceptable DockQ (CAPRI Threshold) — structurally valid complex; typically transient interactions or moderate-sized interfaces.", "status": "good"},
            {"range": "< 0.23", "meaning": "Below Valid Interaction Threshold — high false-positive risk; direct binding is unlikely without cofactors, membranes, or PTMs.", "status": "danger"},
        ],
        "citation": "Bryant, Pozzati & Elofsson (2022) Nature Communications 13:1265."
    },
    {
        "id": "pae",
        "category": "AlphaFold Alignment Error",
        "name": "Interface PAE (Predicted Aligned Error)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "< 5.0 Å", "meaning": "Very Tight — relative positioning of Domain A vs. Domain B is highly precise; indicative of stable/strong adhesion.", "status": "optimal"},
            {"range": "5.0 – 12.0 Å", "meaning": "Moderate / Flexible — physical contact occurs with hinge flexibility or a transient encounter complex.", "status": "warning"},
            {"range": "> 15.0 Å", "meaning": "Unlocked — relative orientation between the two chains is uncoupled / no stable direct complex.", "status": "danger"},
        ],
        "citation": "Jumper et al. (2021) Nature; Varadi et al. (2022) Nucleic Acids Res (AlphaFold DB)."
    },
    {
        "id": "hbond_dist",
        "category": "Chemical Bond Geometry",
        "name": "Hydrogen Bond Distance (Donor–Acceptor N/O)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "2.2 – 2.8 Å", "meaning": "Strong / Charge-Assisted Hydrogen Bond — large energetic contribution (~2–5 kcal/mol).", "status": "optimal"},
            {"range": "2.8 – 3.5 Å", "meaning": "Standard Hydrogen Bond — confers directional specificity across protein–protein interfaces (~0.5–2.0 kcal/mol).", "status": "good"},
            {"range": "> 3.5 Å", "meaning": "Too Distant for Direct H-Bond — weak dipole attraction or water-mediated bridge only.", "status": "warning"},
        ],
        "citation": "Baker & Hubbard (1984) Prog. Biophys. Mol. Biol. 44:97–179; McDonald & Thornton (1994) J. Mol. Biol. 238:777–793."
    },
    {
        "id": "salt_bridge",
        "category": "Chemical Bond Geometry",
        "name": "Salt Bridge / Ionic Bond (Lys/Arg/His+ ↔ Asp/Glu−)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "<= 4.0 Å", "meaning": "True Salt Bridge — strong electrostatic + H-bond lock anchoring recognition specificity or adhesion.", "status": "optimal"},
            {"range": "4.0 – 6.0 Å", "meaning": "Long-Range Electrostatic Steering — guides partner approach prior to docking (encounter complex), but not a tight contact salt bridge.", "status": "warning"},
        ],
        "citation": "Barlow & Thornton (1983) J. Mol. Biol. 168:867–885; Kumar & Nussinov (2002) ChemBioChem 3:604–617."
    },
    {
        "id": "hydrophobic",
        "category": "Chemical Bond Geometry",
        "name": "Hydrophobic & Van der Waals Contacts (Nonpolar Heavy Atoms)",
        "unit": "Ångström (Å)",
        "thresholds": [
            {"range": "3.4 – 4.5 Å", "meaning": "Tight Hydrophobic Packing — primary thermodynamic driver (hydrophobic effect) stabilizing protein adhesion.", "status": "optimal"},
            {"range": "4.5 – 5.5 Å", "meaning": "Weak / Peripheral Van der Waals Contact — supports surface shape complementarity.", "status": "good"},
            {"range": "< 2.5 Å (non-covalent)", "meaning": "Steric Clash — non-physical atomic overlap indicating docking artifact or bulky mutation/PTM disruption (e.g., diabetic glycation).", "status": "danger"},
        ],
        "citation": "Chothia & Janin (1975) Nature 256:705–708; Janin, Bahadur & Chakrabarti (2008) Q. Rev. Biophys. 41:133–180."
    },
    {
        "id": "bsa",
        "category": "Transient vs Stable Adhesion",
        "name": "Buried Surface Area (BSA / Interface Area)",
        "unit": "Å²",
        "thresholds": [
            {"range": ">= 1500 Å²", "meaning": "Stable Adhesion / Obligate Complex — extensive contact surface characteristic of permanent respiratory subunits or tightly bound porins.", "status": "optimal"},
            {"range": "800 – 1499 Å²", "meaning": "Moderate Non-Obligate Complex — can adhere stably or switch conformation depending on ligands, phosphorylation, or ΔΨm.", "status": "good"},
            {"range": "400 – 799 Å²", "meaning": "Transient Interaction (Kiss-and-Run / Signaling / Transport Handoff) — typical of TOMM20 MTS recognition (~500–750 Å²) or transient kinase signaling.", "status": "warning"},
            {"range": "< 400 Å²", "meaning": "Crystal / Non-Specific Contact — too small for meaningful biological binding without strong orthogonal evidence.", "status": "danger"},
        ],
        "citation": "Nooren & Thornton (2003) EMBO J. 22:3486–3492; Bahadur et al. (2004) J. Mol. Biol. 336:943–955."
    },
    {
        "id": "dg_kd",
        "category": "Thermodynamics & Affinity",
        "name": "Binding Free Energy (ΔG_bind) & Dissociation Constant (Kd)",
        "unit": "kcal/mol & M",
        "thresholds": [
            {"range": "ΔG <= -10.0 kcal/mol (Kd < 50 nM)", "meaning": "Very High Affinity / Tight Adhesion — long-lived complex (half-life minutes to hours).", "status": "optimal"},
            {"range": "-10.0 < ΔG <= -7.0 kcal/mol (Kd 50 nM – 10 µM)", "meaning": "Moderate Affinity / Dynamic Complex — stable binding that remains responsive to cellular/diabetic regulation.", "status": "good"},
            {"range": "-7.0 < ΔG <= -4.5 kcal/mol (Kd 10 µM – 500 µM)", "meaning": "Transient / Temporary Interaction — typical of protein handoff to TOMM40/TIMM23 or short-lived signaling.", "status": "warning"},
            {"range": "ΔG > -4.5 kcal/mol (Kd > 1 mM)", "meaning": "Very Weak / Unstable — does not form a physiologically meaningful complex.", "status": "danger"},
        ],
        "citation": "Vangone & Bonvin (2015) eLife 4:e07454 (PRODIGY); Nooren & Thornton (2003) J. Mol. Biol. 325:991–1018."
    },
    {
        "id": "localization_tools",
        "category": "Mitochondrial Classification Tools",
        "name": "MitoCarta 3.0, COMPARTMENTS, DeepLoc 2.1, TargetP 2.0, DeepMito",
        "unit": "Probability / Score (0–1 or 0–5)",
        "thresholds": [
            {"range": "MitoCarta 3.0 = Yes", "meaning": "Curated Canonical Mitochondrial Protein (1,136 human / 1,140 mouse genes backed by MS/MS, GFP, and literature).", "status": "optimal"},
            {"range": "COMPARTMENTS >= 4.0 / 5.0", "meaning": "Strong Mitochondrial Localization Evidence across Knowledge + Experiments + Text Mining (JensenLab).", "status": "good"},
            {"range": "DeepLoc 2.1 Mito >= 0.50 & TargetP 2.0 mTP >= 0.50", "meaning": "Possesses Classical N-Terminal Targeting Signal (MTS) for canonical TOMM20 → TOMM40 → TIMM23 import.", "status": "good"},
            {"range": "MitoCarta = No, TargetP mTP < 0.30 & Strong TOMM/VDAC/TIMM Interaction", "meaning": "Strong Non-Canonical Mitochondrial Protein Candidate (Dual-Localized / Internal Signal / Moonlighting / Stress-Translocated).", "status": "warning"},
        ],
        "citation": "Rath et al. (2021) Nucleic Acids Res (MitoCarta 3.0); Binder et al. (2014) Database (COMPARTMENTS); Thumuluri et al. (2022) Nucleic Acids Res (DeepLoc 2); Almagro Armenteros et al. (2019) Life Sci Alliance (TargetP 2.0); Savojardo et al. (2020) Bioinformatics (DeepMito)."
    },
]


def get_thresholds(lang: str = "id"):
    return PARAMETER_THRESHOLDS_EN if str(lang).lower() == "en" else PARAMETER_THRESHOLDS


def get_mito_core_panel():
    return MITO_CORE_PANEL
