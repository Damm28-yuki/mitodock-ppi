# Dokumentasi & Metodologi Ilmiah — MitoDock-PPI

## 1. Pengenalan & Tujuan Aplikasi
**MitoDock-PPI** adalah platform bioinformatika struktural dan jejaring interaksi protein (*Protein-Protein Interaction / PPI*) yang dirancang untuk:
1. **Mengklasifikasikan protein target** (Human `9606`, Rat `10116`, Mouse `10090`) secara sistematis menjadi **Canonical MitoProtein**, **Non-Canonical Mito Protein** (*dual-localized / moonlighting / cryptic / stress-translocated*), atau **Non-Mito Protein**.
2. **Memetakan interaksi & mekanisme transpor** antara protein target dengan kompleks inti & transpor mitokondria: **OMM** (`TOMM40, TOMM20, TOMM22, TOMM70, VDAC1`), **IMM** (`TIMM23, TIMM22, TIMM17A, SDHA`), dan **IMS** (`CYCS`).
3. **Menganalisis struktur 3D & ikatan kimia antarmuka (Ångström)** menggunakan struktur 3D AlphaFold DB asli (atau file `.pdb`/`.cif` AlphaFold-Multimer / AlphaFold 3 unggahan pengguna) untuk membedakan interaksi **sementara (*transient*)** vs. **pelekatan stabil (*stable adhesion*)**.
4. **Mensimulasikan perubahan ikatan pada 12 kondisi fisiologis & patologis** (Diabetes, Alzheimer, Hyperlipidemia, Hyperinsulinemia, Disfungsi Mitokondria, Latihan Otot C2C12 EPS MIT & HIT, COVID-19, Influenza A, dan Demam).

---

## 2. Metode Docking 3D & Analisis Ikatan Kimia (Ångström)
- **Pengambilan Struktur 3D Asli**: Untuk setiap pasangan protein (Chain A × Chain B), backend mengunduh file `.pdb` 3D resmi dari **AlphaFold Protein Structure Database (EBI)** (atau membaca file `.pdb`/`.cif` AlphaFold-Multimer/AF3 unggahan pengguna).
- **Rigid-Body SVD Surface Docking**: Kedua struktur 3D dipusatkan di titik asal, disejajarkan bidang permukaan terluasnya menggunakan dekomposisi *Singular Value Decomposition* (SVD), lalu Chain B digeser sepanjang sumbu kontak dengan pencarian biner berjarak atomik eksak untuk mencapai kontak permukaan bebas *steric clash*.
- **Deteksi Ikatan Kimia Antarmuka**:
  - **Disulfide Bond (Kovalen)**: `Cys SG – Cys SG` ≤ `2.55 Å`
  - **Salt Bridge (Ionik)**: `Lys/Arg/His+` ↔ `Asp/Glu−` atom rantai samping N/O ≤ `4.0 Å` (*Barlow & Thornton, 1983*)
  - **Hydrogen Bond**: donor–akseptor `N/O` ≤ `3.55 Å` (kuat: `2.2–2.85 Å`; standar: `2.86–3.55 Å`, *Baker & Hubbard, 1984*)
  - **Kontak Hidrofobik / vdW**: atom karbon rantai samping nonpolar `2.8–4.55 Å` (*Chothia & Janin, 1975*)
  - **π–π Stacking**: jarak pusat cincin aromatik (`Phe/Tyr/Trp/His`) ≤ `5.5 Å`
  - **Cation–π**: kation `Lys/Arg` ↔ cincin aromatik ≤ `6.0 Å`
- **Parameter Termodinamika & Konfidensi**:
  - **pLDDT**: Skor konfidensi lokal AlphaFold (0–100%). Jika **< 80%** di antarmuka, posisi rantai samping memiliki ketidakpastian 1–3 Å sehingga ikatan kaku perlu dikonfirmasi dengan ipTM/PAE atau eksperimen.
  - **ipTM & PAE**: Konfidensi orientasi relatif antar-rantai (`ipTM ≥ 0.80` kuat; `0.60–0.79` *twilight zone*; `< 0.60` tidak terkunci; `PAE < 5 Å` ketat).
  - **pDockQ**: Rumus logistik *Bryant et al. (2022)* berbasis pLDDT antarmuka dan jumlah kontak (`≥ 0.23` valid CAPRI; `≥ 0.50` PPI akurasi tinggi).
  - **BSA (Buried Surface Area)** & **ΔG_bind / Kd**: Mengikuti model kontak antarmuka PRODIGY (*Vangone & Bonvin, 2015*). `BSA ≥ 1450 Å²` & `ΔG ≤ -9.2 kcal/mol` menandakan **Stable Adhesion (Melekat Stabil)**, sedangkan `BSA 400–1450 Å²` menandakan **Transient Interaction (Kiss-and-Run / Transport Handoff)**.

---

## 3. Metode Simulasi Kondisi Patologis & EPS C2C12
Perturbasi struktural & kimia diterapkan langsung pada koordinat atom dan sifat kimia residu antarmuka, lalu seluruh ikatan kimia (Å), BSA, ΔG, Kd, dan ipTM dihitung ulang untuk mendapatkan **ΔΔG** dan **Kd Fold Change**:
- **Diabetes Hiperglikemia**: Glikasi AGEs (`CML/MG-H1`) pada residu `Lys/Arg` menetralkan muatan $+1$ dan menambah halangan sterik ~144 Da + `O-GlcNAcylation` pada `Ser/Thr` (*Brownlee 2005; Ma & Hart 2013*).
- **Diabetes High ROS**: Sulfenilasi `Cys (-SOH)`, oksidasi `Met-SO`, dan `3-Nitrotyrosine` (*Giacco & Brownlee 2010*).
- **Alzheimer's Disease**: Blokade sterik oligomer `Aβ42/APP` pada pori `VDAC1/TOMM40` + `Cys S-Nitrosylation (Cys-SNO)` & disregulasi `Ca²⁺/Cu²⁺` (*Devi et al. 2006; Manczak & Reddy 2012*).
- **Hyperlipidemia**: Aduk Michael peroksidasi lipid `4-HNE` pada `Cys/His/Lys` + *S-Palmitoylation* (*Schrauwen et al. 2010*).
- **Hyperinsulinemia**: Hiper-fosforilasi kronis `Ser/Thr/Tyr` (`-PO₃²⁻`) memicu tolakan elektrostatik (*Samuel & Shulman 2012*).
- **EPS C2C12 — MIT (~1 Hz) & HIT (20–50 Hz)**: Secara komputasi, *Electrical Pulse Stimulation* dimodelkan melalui kombinasi **External Electric Field Molecular Dynamics (EF-MD)** (penyelarasan/torsi dipol medan listrik) dan lingkungan mikro biokimia: **MIT (~1 Hz)** memicu fosforilasi adaptif AMPK/CaMKII yang menstabilkan kopling OMM/IMM (*Nikolić et al. 2012; Tamura et al. 2020*), sedangkan **HIT (20–50 Hz)** memicu asidosis laktat akut ($\text{pH } 6.75$, protonasi `His+`), lonjakan $\text{Ca}^{2+}$/ROS, dan remodeling mitofagi AMPK-ULK1 (*Laker et al. 2017*).
- **COVID-19 & Influenza A**: *SARS-CoV-2 ORF9b* menduduki kantong hidrofobik `TOMM70` (*Gordon et al. 2020; Gao et al. 2021*); *Influenza PB1-F2* menembus `TOMM40` dan mengganggu pori `VDAC1/ANT3` memicu kolaps $\Delta\Psi_m$ (*Zamarin et al. 2005; Yoshizumi et al. 2014*).
- **Demam / Hipertermia (39.5–41 °C / 313 K)**: Peningkatan fluktuasi termal $k_B T$ dan entropi $-T\Delta S$ yang melonggarkan H-bond/vdW perifer.

---

## 4. Justifikasi Klasifikasi Protein & Dual-Localization
Aplikasi menggabungkan **11+ sumber data** (MitoCarta 3.0, UniProtKB, COMPARTMENTS JensenLab, QuickGO, TargetP 2.0, DeepLoc 2.1, DeepMito, STRING v12, Reactome, InterPro, HPA, RCSB PDB, dan OpenAlex/Europe PMC):
1. **Canonical MitoProtein**: Terdaftar dalam **MitoCarta 3.0** atau memiliki sinyal transit mitokondria klasik UniProt/TargetP (`mTP ≥ 0.50`) dengan lokalisasi eksklusif mitokondria.
2. **Non-Canonical Mito Protein**: **Tidak** ada di MitoCarta 3.0 (dan umumnya `TargetP noTP`), namun memenuhi minimal satu bukti kuat: `COMPARTMENTS ≥ 2.8/5`, `QuickGO Mito ≥ 0.25`, `DeepLoc Mito ≥ 0.35`, atau berinteraksi kuat (`STRING ≥ 0.65`) dengan panel inti `TOMM/TIMM/VDAC/SDHA/CYCS`.
3. **Non-Mito Protein**: Tidak memenuhi kriteria kanonik maupun bukti asosiasi/translokasi mitokondria.
4. **Dual-Localization**: Dinyatakan **Ya** apabila protein memiliki bukti lokalisasi di kompartemen lain (Sitosol/Nukleus/Sarkoplasma/ER pada UniProt & DeepLoc $\ge 0.25$) sekaligus memiliki bukti asosiasi mitokondria (COMPARTMENTS/QuickGO/STRING/Literatur mitokondria).
