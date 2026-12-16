# MitoDock-PPI

Aplikasi Bioinformatika untuk Analisis **Protein-Protein Interaction (PPI)**, **AlphaFold Structural Bond Chemistry (Ångström)**, **Graph Topological Network (STRING)**, **Klasifikasi Protein Mitokondria Kanonik vs. Non-Kanonik**, dan **Simulasi Gangguan Kondisi Diabetes Mellitus**.

## Fitur Utama
1. **UniProt Live Search & Organism Datalist**: Mendukung **Human (`9606`)**, **Rat (`10116`)**, dan **Mouse (`10090`)**.
2. **Multi-Database Mining & Subcellular Predictors**:
   - **MitoCarta 3.0**, **COMPARTMENTS (JensenLab)**, **QuickGO (EBI UniProt)**
   - **DeepLoc 2.1**, **TargetP 2.0 (`P 2.0`)**, **DeepMito**
   - Klasifikasi **Canonical Mitochondrial**, **Non-Canonical Mitochondrial (Dual-Localized / Cryptic / Moonlighting)**, dan **Non-Mitochondrial**
   - Pemetaan koneksi terhadap panel inti & transpor mitokondria: `TOMM40, TOMM20, TOMM22, TOMM70, TIMM23, TIMM22, TIMM17A, VDAC1, SDHA, CYCS`.
3. **AlphaFold Structural Docking & Chemical Bond Analyzer**:
   - Menganalisis file `.pdb` / `.cif` AlphaFold-Multimer / AlphaFold 3 (atau menghasilkan model kompleks berbasis AlphaFold DB + ekspor JSON AlphaFold 3).
   - Menghitung jarak atomik dalam **Ångström (Å)**: **Salt Bridge (≤4.0 Å)**, **Hydrogen Bond (≤3.5 Å)**, **Hydrophobic/vdW (≤4.5 Å)**, **π–π Stacking (≤5.5 Å)**, **Cation–π (≤6.0 Å)**, **Disulfide (≤2.55 Å)**.
   - Menghitung **pLDDT (Global & Interface)** beserta peringatan khusus jika `< 80%`, **ipTM**, **pTM**, **PAE**, **pDockQ**, **Buried Surface Area (BSA)**, **ΔG_bind**, **Kd**, serta klasifikasi **Transient Interaction vs. Stable Adhesion**.
4. **Simulasi Kondisi Diabetes & Patofisiologi (Normal vs. Terkondisi)**:
   - Membandingkan docking **Normal Fisiologis** vs. **Diabetes Hyperglycemia (AGEs Lys/Arg Glycation + Ser/Thr O-GlcNAcylation)**, **Diabetes High ROS (Cys-SOH / Met-SO / Nitro-Tyr)**, **Diabetic Ketoacidosis (pH 6.5)**, dan **ΔΨm Collapse**.
5. **STRING PPI & Graph Topological Network**:
   - Degree, Weighted Strength, Betweenness Centrality (Brandes), Closeness, Clustering Coefficient, dan Shortest Path Hops ke kompleks inti mitokondria.

## Cara Menjalankan
```powershell
python C:\Users\ASUS\.gemini\antigravity\scratch\mitodock-ppi\backend\server.py
```
Lalu buka browser ke: `http://127.0.0.1:8765`
