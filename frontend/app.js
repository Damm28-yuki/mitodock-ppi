const state = {
  lang: "id",
  pipelineData: null,
  dockingData: null,
  autoDockings: [],
  uploadedPdbText: null,
  thresholds: [],
  mitoCorePanel: [],
  netNodes: [],
  netEdges: [],
  draggingNode: null,
  selectedNode: null,
  hoveredNode: null,
  rotY: 0.45,
  rotX: 0.25,
  molStyle: "cartoon",
  molMode: "normal",
  glViewer: null,
  activeBonds: [],
};

const I18N = {
  id: {
    badge_live: "Live Multi-DB · Real 3D AlphaFold",
    subtitle: "UniProtKB · AlphaFold DB · RCSB PDB · Reactome · InterPro · HPA · PubMed/OpenAlex · STRING",
    btn_docs_top: "Dokumentasi & Metodologi",
    hero_kicker: "Kanazawa University · Exercise Physiology & Biochemistry Lab",
    hero_title: "Skrining Cepat PPI Mitokondria & Docking Struktur AlphaFold 3D dalam Hitungan Detik",
    hero_desc: "Menggantikan pencarian manual lintas 11+ database dan antrean <em>de novo folding</em> 5–10 menit: <strong>MitoDock-PPI</strong> menggabungkan struktur 3D prahitung <strong>AlphaFold DB</strong>, <strong>SVD rigid-body docking terkomputasi vektor</strong>, dan <strong>concurrent multi-API mining</strong> untuk mengklasifikasikan protein mitokondria kanonik/non-kanonik serta menguji 12 kondisi patofisiologis secara instan — lengkap dengan unggah &amp; ekspor AlphaFold 3.",
    hero_hint: "Seret untuk memutar model 3D · Scroll untuk zoom",
    lbl_species: "1. Spesies Target (UniProt Organism)",
    lbl_search: "2. Cari Protein Apa Saja via Internet (UniProtKB Live Search)",
    btn_search_up: "🌐 Cari UniProt",
    btn_add: "+ Tambah",
    lbl_condition: "3. Kondisi Fisiologis / Patologis Docking (12 Model Berbasis Literatur)",
    lbl_string: "4. Ambang Skor STRING PPI",
    lbl_genelist: "Daftar Protein Input (pisahkan koma/baris):",
    btn_run: "🚀 Analisis Lengkap Sekali Klik",
    btn_csv: "⬇ Ekspor CSV",
    btn_json: "⬇ Ekspor JSON",
    btn_clear: "🗑 Bersihkan",
    status_ready: "Siap menjalankan analisis multi-database & 3D AlphaFold.",
    kpi_total: "Total Protein",
    nav_0: "0. Kesimpulan & Validasi",
    nav_1: "1. Multi-DB & Prediktor",
    nav_2: "2. 3D Docking & Stick Zoom",
    nav_3: "3. STRING PPI Network",
    nav_4: "4. Matriks Hub Inti",
    nav_5: "5. Parameter & Threshold",
    nav_6: "6. Dokumentasi & Metode",
    sec0_title: "0. Vonis Klasifikasi (MitoProtein / Non-Canonical / Non-Mito), Validasi Reactome·InterPro·HPA·PDB & Literatur",
    btn_lit: "🔎 Cari Jurnal",
    sec1_title: "1. Detail Mining Multi-Database & Prediktor Subseluler (MitoCarta 3.0 · COMPARTMENTS · QuickGO · DeepLoc 2.1 · TargetP 2.0 · DeepMito)",
    sec2_title: "2. Real AlphaFold 3D Docking, Stick Zoom-In Ikatan Residu (Å) & Perbandingan Kondisi Patologis",
    lbl_prota: "Protein Target (Chain A)",
    lbl_protb: "Partner Mitokondria / Target (Chain B)",
    lbl_quickpair: "Pasangan PPI Teratas",
    lbl_upload: "Upload AlphaFold-Multimer / AF3 (.pdb / .cif)",
    btn_dock: "⚛️ Jalankan Real 3D Docking & Bandingkan Kondisi",
    sec3_title: "3. Peta Interaksi STRING PPI & Topologi Graf (Warna Edge = Skor STRING, Cincin = Degree)",
    net_title: "Jejaring Interaksi PPI Interaktif",
    net_hint: "Seret node untuk menata ulang. Arahkan kursor atau klik node untuk detail Degree, Betweenness & skor STRING.",
    net_summary: "Ringkasan Topologi Graf",
    net_selected: "Detail Node Terpilih",
    net_table: "Tabel Metrik Topologi Graf",
    sec4_title: "4. Matriks Hubungan dengan Kompleks Transpor & Inti Mitokondria",
    sec5_title: "5. Panduan Parameter, Batas Threshold (AlphaFold <80%, Ångström, BSA, Kd) & Literatur",
    sec6_title: "6. Dokumentasi & Metodologi Ilmiah MitoDock-PPI (Pengenalan, Docking Patologis & EPS, Justifikasi Klasifikasi)",
  },
  en: {
    badge_live: "Live Multi-DB · Real 3D AlphaFold",
    subtitle: "UniProtKB · AlphaFold DB · RCSB PDB · Reactome · InterPro · HPA · PubMed/OpenAlex · STRING",
    btn_docs_top: "Docs & Methodology",
    hero_kicker: "Kanazawa University · Exercise Physiology & Biochemistry Lab",
    hero_title: "Rapid Mitochondrial PPI Screening & Real AlphaFold 3D Interface Docking in Seconds",
    hero_desc: "Bypassing manual queries across 11+ databases and 5–10 min <em>de novo</em> folding queues: <strong>MitoDock-PPI</strong> pairs pre-computed <strong>AlphaFold DB</strong> 3D structures, <strong>vectorized SVD rigid-body docking</strong>, and <strong>concurrent multi-API mining</strong> to classify canonical/non-canonical mitochondrial proteins and screen 12 pathophysiological perturbations in seconds — with direct AlphaFold 3 upload &amp; export.",
    hero_hint: "Drag to rotate 3D model · Scroll to zoom",
    lbl_species: "1. Target Species (UniProt Organism)",
    lbl_search: "2. Search Any Protein Online (UniProtKB Live Search)",
    btn_search_up: "🌐 Search UniProt",
    btn_add: "+ Add",
    lbl_condition: "3. Physiological / Pathological Docking Condition (12 Literature Models)",
    lbl_string: "4. STRING PPI Confidence Threshold",
    lbl_genelist: "Input Protein List (comma or newline separated):",
    btn_run: "🚀 One-Click Full Analysis",
    btn_csv: "⬇ Export CSV",
    btn_json: "⬇ Export JSON",
    btn_clear: "🗑 Clear",
    status_ready: "Ready to run multi-database & real 3D AlphaFold analysis.",
    kpi_total: "Total Proteins",
    nav_0: "0. Verdict & Validation",
    nav_1: "1. Multi-DB & Predictors",
    nav_2: "2. 3D Docking & Stick Zoom",
    nav_3: "3. STRING PPI Network",
    nav_4: "4. Core Mito Matrix",
    nav_5: "5. Parameters & Thresholds",
    nav_6: "6. Docs & Methodology",
    sec0_title: "0. Classification Verdict (MitoProtein / Non-Canonical / Non-Mito), Reactome·InterPro·HPA·PDB & Literature",
    btn_lit: "🔎 Search Papers",
    sec1_title: "1. Multi-Database Mining & Subcellular Predictors (MitoCarta 3.0 · COMPARTMENTS · QuickGO · DeepLoc 2.1 · TargetP 2.0 · DeepMito)",
    sec2_title: "2. Real AlphaFold 3D Docking, Residue Stick Zoom-In (Å) & Pathological Comparison",
    lbl_prota: "Target Protein (Chain A)",
    lbl_protb: "Mitochondrial / Partner Protein (Chain B)",
    lbl_quickpair: "Top STRING PPI Pairs",
    lbl_upload: "Upload AlphaFold-Multimer / AF3 (.pdb / .cif)",
    btn_dock: "⚛️ Run Real 3D Docking & Compare Condition",
    sec3_title: "3. STRING PPI Interaction Map & Graph Topology (Edge Color = STRING Score, Halo = Degree)",
    net_title: "Interactive PPI Network",
    net_hint: "Drag nodes to rearrange. Hover or click any node for Degree, Betweenness & STRING scores.",
    net_summary: "Graph Topology Summary",
    net_selected: "Selected Node Details",
    net_table: "Graph Topology Metrics Table",
    sec4_title: "4. Core Mitochondrial Transport & Bioenergetic Hub Matrix",
    sec5_title: "5. Parameter Guide, Thresholds (AlphaFold <80%, Ångström, BSA, Kd) & Literature",
    sec6_title: "6. MitoDock-PPI Scientific Documentation & Methodology (Overview, Pathological & EPS Docking, Classification Justification)",
  },
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function applyLanguage(lang) {
  state.lang = lang;
  $("#langIdBtn").classList.toggle("active", lang === "id");
  $("#langEnBtn").classList.toggle("active", lang === "en");
  const dict = I18N[lang] || I18N.id;
  $$("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    if (dict[key]) el.innerHTML = dict[key];
  });
}
$("#langIdBtn").addEventListener("click", () => applyLanguage("id"));
$("#langEnBtn").addEventListener("click", () => applyLanguage("en"));

// --- REALISTIC THREE.JS 3D CUTAWAY MITOCHONDRIA (with shaded 2D/3D Canvas Fallback) ---
function drawShadedMitoFallback(canvas) {
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  let yaw = 0.3, dragging = false, lx = 0;
  function render() {
    ctx.clearRect(0, 0, W, H);
    const cx = W / 2, cy = H / 2;
    const tilt = Math.sin(yaw) * 14;
    // Soft shadow
    ctx.fillStyle = "rgba(1, 94, 82, 0.12)";
    ctx.beginPath(); ctx.ellipse(cx, cy + 78, 175, 22, 0, 0, Math.PI * 2); ctx.fill();
    // Outer Membrane (OMM) glossy capsule
    const gOmm = ctx.createLinearGradient(cx - 180, cy - 80, cx + 180, cy + 80);
    gOmm.addColorStop(0, "#14A68C"); gOmm.addColorStop(0.5, "#015E52"); gOmm.addColorStop(1, "#0B7A67");
    ctx.fillStyle = gOmm;
    ctx.beginPath(); ctx.ellipse(cx, cy, 185, 78, tilt * 0.008, 0, Math.PI * 2); ctx.fill();
    // Cutaway inner matrix cavity
    const gMat = ctx.createRadialGradient(cx, cy, 10, cx, cy, 155);
    gMat.addColorStop(0, "#FEF3C7"); gMat.addColorStop(0.6, "#FDE68A"); gMat.addColorStop(1, "#D97706");
    ctx.fillStyle = gMat;
    ctx.beginPath(); ctx.ellipse(cx, cy + 4, 158, 56, tilt * 0.008, 0, Math.PI * 2); ctx.fill();
    // Sculpted Coral IMM Cristae ribbon
    ctx.strokeStyle = "#E06D53"; ctx.lineWidth = 10; ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.beginPath();
    for (let i = 0; i <= 140; i++) {
      const t = (i / 140) * Math.PI * 2;
      const x = cx + Math.cos(t) * 142;
      const y = cy + 4 + Math.sin(t) * (36 + Math.sin(t * 9 + yaw) * 14);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
    // Core complex pins
    [["TOMM40/20", cx - 105, cy - 58, "#015E52"], ["VDAC1", cx + 10, cy - 66, "#0284C7"], ["TIMM23", cx - 25, cy + 16, "#7C3AED"], ["SDHA", cx + 75, cy + 14, "#D97706"], ["CYCS", cx + 125, cy - 34, "#E11D48"]].forEach(([lbl, x, y, col]) => {
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 7, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#111827"; ctx.font = "bold 10px Inter, sans-serif"; ctx.textAlign = "center";
      ctx.fillText(lbl, x, y - 11);
    });
  }
  canvas.addEventListener("mousedown", (e) => { dragging = true; lx = e.clientX; });
  window.addEventListener("mouseup", () => { dragging = false; });
  canvas.addEventListener("mousemove", (e) => { if (!dragging) return; yaw += (e.clientX - lx) * 0.02; lx = e.clientX; render(); });
  render();
}

function initRealisticMito3D() {
  const host = $("#mitoWebGLContainer");
  const fallback = $("#mitoHeroCanvas");
  if (!host) return;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (typeof window.THREE === "undefined") {
    host.classList.add("hidden");
    fallback.classList.remove("hidden");
    drawShadedMitoFallback(fallback);
    return;
  }

  let renderer;
  try {
    renderer = new window.THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (e) {
    host.classList.add("hidden");
    fallback.classList.remove("hidden");
    drawShadedMitoFallback(fallback);
    return;
  }

  const THREE = window.THREE;
  const width = host.clientWidth || 520;
  const height = host.clientHeight || 260;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 100);
  camera.position.set(0, 0.85, 6.4);
  camera.lookAt(0, 0, 0);

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(width, height);
  host.innerHTML = "";
  host.appendChild(renderer.domElement);

  // Studio Three-Point Lighting
  scene.add(new THREE.AmbientLight(0xffffff, 0.72));
  const keyLight = new THREE.DirectionalLight(0xfff7ed, 1.05);
  keyLight.position.set(5, 7, 6);
  scene.add(keyLight);
  const rimLight = new THREE.DirectionalLight(0x2ec49a, 0.65);
  rimLight.position.set(-6, -3, -5);
  scene.add(rimLight);
  const fillLight = new THREE.PointLight(0xf7c948, 0.55, 16);
  fillLight.position.set(0, 0.5, 2.5);
  scene.add(fillLight);

  const mitoGroup = new THREE.Group();
  mitoGroup.rotation.set(0.28, -0.35, 0.08);
  scene.add(mitoGroup);

  // 1. Cutaway Outer Mitochondrial Membrane (OMM) - smooth glossy teal shell
  const ommGeo = new THREE.SphereGeometry(1.15, 48, 36, 0, Math.PI * 2, 0.55, Math.PI - 0.55);
  ommGeo.scale(2.15, 1.0, 1.05);
  const ommMat = new THREE.MeshPhysicalMaterial({
    color: 0x0f8a75,
    roughness: 0.28,
    metalness: 0.05,
    clearcoat: 0.75,
    clearcoatRoughness: 0.2,
    transparent: true,
    opacity: 0.84,
    side: THREE.DoubleSide,
  });
  const ommMesh = new THREE.Mesh(ommGeo, ommMat);
  ommMesh.rotation.x = Math.PI * 0.52;
  mitoGroup.add(ommMesh);

  // Translucent upper glass membrane cap so the full bean silhouette feels unmistakably 3D
  const glassGeo = new THREE.SphereGeometry(1.16, 36, 24);
  glassGeo.scale(2.15, 1.0, 1.05);
  const glassMat = new THREE.MeshPhysicalMaterial({
    color: 0x2ec49a,
    roughness: 0.15,
    transmission: 0.35,
    transparent: true,
    opacity: 0.14,
  });
  mitoGroup.add(new THREE.Mesh(glassGeo, glassMat));

  // 2. Sculpted Inner Mitochondrial Membrane (IMM) & Undulating Cristae Ribbon
  const cristaPts = [];
  const segs = 180;
  for (let i = 0; i <= segs; i++) {
    const t = (i / segs) * Math.PI * 2;
    const baseR = 0.82;
    const wave = Math.sin(t * 10) * 0.27;
    const x = Math.cos(t) * 2.02;
    const z = Math.sin(t) * (baseR + wave * 0.65);
    const y = Math.cos(t * 5) * 0.14;
    cristaPts.push(new THREE.Vector3(x, y, z));
  }
  const cristaCurve = new THREE.CatmullRomCurve3(cristaPts, true);
  const cristaGeo = new THREE.TubeGeometry(cristaCurve, 220, 0.13, 14, true);
  const cristaMat = new THREE.MeshStandardMaterial({
    color: 0xe06d53,
    roughness: 0.36,
    metalness: 0.08,
  });
  const cristaMesh = new THREE.Mesh(cristaGeo, cristaMat);
  mitoGroup.add(cristaMesh);

  // Secondary lower IMM cristae baffles for deep 3D volume
  const baffleMat = new THREE.MeshStandardMaterial({ color: 0xd45b42, roughness: 0.42, metalness: 0.06 });
  for (let b = -3; b <= 3; b++) {
    const baffleGeo = new THREE.CapsuleGeometry(0.11, 0.72, 8, 14);
    const baffle = new THREE.Mesh(baffleGeo, baffleMat);
    baffle.position.set(b * 0.52, -0.05, (b % 2 === 0 ? 0.18 : -0.18));
    baffle.rotation.x = Math.PI / 2;
    mitoGroup.add(baffle);
  }

  // 3. Matrix Core Glow + Circular mtDNA Rings + ATP Synthase granules
  const dnaMat = new THREE.MeshStandardMaterial({ color: 0xf5b82e, emissive: 0x9a6700, emissiveIntensity: 0.35, roughness: 0.3 });
  [-0.95, 0.85].forEach((px, idx) => {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.032, 12, 32), dnaMat);
    ring.position.set(px, 0.12, idx === 0 ? 0.05 : -0.1);
    ring.rotation.set(Math.PI / 2.4, idx * 0.5, 0.2);
    mitoGroup.add(ring);
  });

  const particleGeo = new THREE.SphereGeometry(0.045, 10, 10);
  const particleMat = new THREE.MeshStandardMaterial({ color: 0xfde047, emissive: 0xf59e0b, emissiveIntensity: 0.4 });
  for (let i = 0; i < 18; i++) {
    const dot = new THREE.Mesh(particleGeo, particleMat);
    dot.position.set(((i * 0.71) % 3.2) - 1.6, ((i * 0.37) % 0.6) - 0.2, ((i * 0.53) % 1.0) - 0.5);
    mitoGroup.add(dot);
  }

  // 4. Embedded Core Protein Complex Spheres (TOMM40/20, VDAC1, TIMM23, SDHA, CYCS)
  const complexes = [
    { pos: [-1.45, 0.55, 0.68], color: 0x015e52, r: 0.14 }, // TOMM40/20
    { pos: [0.15, 0.62, 0.78], color: 0x0284c7, r: 0.15 },  // VDAC1
    { pos: [-0.35, 0.28, -0.35], color: 0x7c3aed, r: 0.12 }, // TIMM23
    { pos: [1.15, 0.30, 0.25], color: 0xd97706, r: 0.13 },  // SDHA
    { pos: [1.65, 0.48, -0.38], color: 0xe11d48, r: 0.12 }, // CYCS
  ];
  complexes.forEach((c) => {
    const m = new THREE.Mesh(
      new THREE.SphereGeometry(c.r, 20, 20),
      new THREE.MeshStandardMaterial({ color: c.color, roughness: 0.25, metalness: 0.15 })
    );
    m.position.set(...c.pos);
    mitoGroup.add(m);
  });

  // Orbit Drag (Mouse + Touch for Smartphone/Tablet) + Wheel Zoom + Responsive Resize
  let dragging = false, lx = 0, ly = 0;
  renderer.domElement.addEventListener("mousedown", (e) => { dragging = true; lx = e.clientX; ly = e.clientY; });
  window.addEventListener("mouseup", () => { dragging = false; });
  renderer.domElement.addEventListener("mousemove", (e) => {
    if (!dragging) return;
    mitoGroup.rotation.y += (e.clientX - lx) * 0.011;
    mitoGroup.rotation.x = Math.max(-1.0, Math.min(1.0, mitoGroup.rotation.x + (e.clientY - ly) * 0.011));
    lx = e.clientX; ly = e.clientY;
    if (reducedMotion) renderer.render(scene, camera);
  });
  renderer.domElement.addEventListener("touchstart", (e) => {
    if (e.touches.length === 1) { dragging = true; lx = e.touches[0].clientX; ly = e.touches[0].clientY; }
  }, { passive: true });
  renderer.domElement.addEventListener("touchend", () => { dragging = false; }, { passive: true });
  renderer.domElement.addEventListener("touchmove", (e) => {
    if (!dragging || e.touches.length !== 1) return;
    mitoGroup.rotation.y += (e.touches[0].clientX - lx) * 0.012;
    mitoGroup.rotation.x = Math.max(-1.0, Math.min(1.0, mitoGroup.rotation.x + (e.touches[0].clientY - ly) * 0.012));
    lx = e.touches[0].clientX; ly = e.touches[0].clientY;
    if (reducedMotion) renderer.render(scene, camera);
  }, { passive: true });
  renderer.domElement.addEventListener("wheel", (e) => {
    e.preventDefault();
    camera.position.z = Math.max(3.6, Math.min(9.0, camera.position.z + e.deltaY * 0.004));
    if (reducedMotion) renderer.render(scene, camera);
  }, { passive: false });

  const resizeMito = () => {
    const w = host.clientWidth || 320;
    const h = host.clientHeight || 215;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    if (reducedMotion) renderer.render(scene, camera);
  };
  if (typeof ResizeObserver !== "undefined") {
    new ResizeObserver(resizeMito).observe(host);
  } else {
    window.addEventListener("resize", resizeMito);
  }

  function animate() {
    if (!dragging && !reducedMotion) {
      mitoGroup.rotation.y += 0.0042;
      mitoGroup.position.y = Math.sin(Date.now() * 0.0014) * 0.05;
    }
    renderer.render(scene, camera);
    if (!reducedMotion) requestAnimationFrame(animate);
  }
  animate();
}

// --- Init & Health ---
async function initApp() {
  initRealisticMito3D();
  try {
    const [healthRes, threshRes] = await Promise.all([
      fetch("/api/health"),
      fetch("/api/thresholds"),
    ]);
    const health = await healthRes.json();
    const tdata = await threshRes.json();
    state.thresholds = tdata.thresholds || [];
    state.mitoCorePanel = tdata.mito_core_panel || [];
    $("#apiStatus").textContent = `● Live (${health.app})`;
    renderThresholds();
    await refreshUniProtDatalist("");
    $("#runPipelineBtn").click();
  } catch (err) {
    $("#apiStatus").textContent = "○ Offline";
    $("#apiStatus").style.background = "#FDECEC";
    $("#apiStatus").style.color = "#C82333";
  }
}

// Nav highlighting
function wireNavLinks(selector) {
  $$(selector).forEach((link) => {
    link.addEventListener("click", () => {
      $$(selector).forEach((a) => a.classList.remove("active"));
      link.classList.add("active");
    });
  });
}
wireNavLinks("#jumpNav a");
wireNavLinks("#railNav a");

$$("[data-preset]").forEach((btn) => {
  btn.addEventListener("click", () => { $("#geneListTextarea").value = btn.dataset.preset; });
});

// Download Methodology Doc
$("#downloadDocMdBtn").addEventListener("click", async () => {
  try {
    const res = await fetch("/api/docs/methodology");
    const data = await res.json();
    if (data.markdown) downloadText("MitoDock_PPI_METHODOLOGY.md", data.markdown, "text/markdown");
  } catch (e) {}
});

// --- UniProt Live Search ---
let searchTimer = null;
async function refreshUniProtDatalist(query) {
  const taxid = $("#organismSelect").value;
  const preview = $("#searchResultsPreview");
  if (query && query.trim().length >= 2) {
    preview.innerHTML = `<span class="muted small">Searching "${esc(query)}" on UniProtKB...</span>`;
  }
  try {
    const res = await fetch(`/api/uniprot/search?q=${encodeURIComponent(query)}&taxid=${encodeURIComponent(taxid)}`);
    const data = await res.json();
    const items = data.results || [];
    $("#uniprotDatalist").innerHTML = items
      .map((i) => `<option value="${esc(i.gene)}">${esc(i.gene)} (${esc(i.uniprot_id)}) — ${esc(i.name)} [${esc(i.organism)}]</option>`)
      .join("");
    if (!items.length && query.trim()) {
      preview.innerHTML = `<span class="muted small">No UniProt hit for "${esc(query)}".</span>`;
      return;
    }
    preview.innerHTML = items.slice(0, 12).map((i) => `
      <span class="preview-chip" data-gene="${esc(i.gene)}" title="${esc(i.name)} (${i.length} aa)">
        ${i.source === "uniprot_live" ? "🌐" : "⚡"} <strong>${esc(i.gene)}</strong> · ${esc(i.uniprot_id)} — ${esc(i.name.slice(0, 28))}${i.name.length > 28 ? "…" : ""}
      </span>
    `).join("");
    preview.querySelectorAll(".preview-chip").forEach((ch) => ch.addEventListener("click", () => addGeneToList(ch.dataset.gene)));
  } catch (e) {}
}

$("#geneSearchInput").addEventListener("input", (e) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => refreshUniProtDatalist(e.target.value), 300);
});
$("#geneSearchInput").addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); addGeneToList(); } });
$("#liveSearchBtn").addEventListener("click", () => refreshUniProtDatalist($("#geneSearchInput").value));
$("#organismSelect").addEventListener("change", () => refreshUniProtDatalist($("#geneSearchInput").value));
$("#clearGenesBtn").addEventListener("click", () => { $("#geneListTextarea").value = ""; $("#geneListTextarea").focus(); });

function addGeneToList(geneVal) {
  const g = (geneVal || $("#geneSearchInput").value || "").trim().toUpperCase();
  if (!g) return;
  const cur = $("#geneListTextarea").value.split(/[\n,;]+/).map((x) => x.trim().toUpperCase()).filter(Boolean);
  if (!cur.includes(g)) cur.push(g);
  $("#geneListTextarea").value = cur.join(", ");
  $("#geneSearchInput").value = "";
}
$("#addGeneBtn").addEventListener("click", () => addGeneToList());

// --- Live Literature Search ---
$("#litSearchInput").addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); $("#litSearchBtn").click(); } });
$("#litSearchBtn").addEventListener("click", async () => {
  const q = $("#litSearchInput").value.trim();
  if (!q) return;
  const box = $("#customLitSearchResults");
  box.classList.remove("hidden");
  box.innerHTML = `<div class="empty-state">Searching OpenAlex / Europe PMC / PubMed for "${esc(q)}"...</div>`;
  try {
    const res = await fetch(`/api/literature/search?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    box.innerHTML = `<div class="card"><div class="card-head-row"><h3 style="margin:0">🔎 Literature: "${esc(q)}"</h3><span class="badge badge-good">${esc(data.source)}</span></div>${renderPortalsHtml(data.portals)}${renderPapersHtml(data.papers)}</div>`;
  } catch (err) {
    box.innerHTML = `<div class="alert-box alert-danger">Error: ${esc(err.message)}</div>`;
  }
});

// --- Run Full Unified Pipeline ---
$("#runPipelineBtn").addEventListener("click", async () => {
  const genes = $("#geneListTextarea").value;
  const taxid = $("#organismSelect").value;
  const condition_id = $("#conditionSelect").value;
  const string_score = parseInt($("#stringScoreSelect").value, 10);

  $("#runPipelineBtn").disabled = true;
  $("#runStatusText").textContent = state.lang === "en"
    ? "Mining UniProt, AlphaFold 3D PDBs, RCSB PDB, Reactome, InterPro, HPA, OpenAlex, STRING & docking..."
    : "Menambang UniProt, PDB 3D AlphaFold asli, RCSB PDB, Reactome, InterPro, HPA, OpenAlex, STRING & docking...";

  try {
    const res = await fetch("/api/analyze_pipeline", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ genes, taxid, condition_id, string_score }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Pipeline failed");
    state.pipelineData = data;
    renderPipelineResults(data);
    $("#exportCsvBtn").disabled = false;
    $("#exportJsonBtn").disabled = false;
    $("#runStatusText").textContent = state.lang === "en"
      ? `Completed in ${data.elapsed_sec}s — ${data.proteins.length} proteins (${data.organism.short}).`
      : `Selesai dalam ${data.elapsed_sec}s — ${data.proteins.length} protein (${data.organism.short}) siap ditinjau.`;
  } catch (err) {
    $("#runStatusText").textContent = `Error: ${err.message}`;
  } finally {
    $("#runPipelineBtn").disabled = false;
  }
});

$("#exportJsonBtn").addEventListener("click", () => {
  if (state.pipelineData) downloadText(`MitoDock_PPI_${state.pipelineData.organism.short}.json`, JSON.stringify(state.pipelineData, null, 2), "application/json");
});
$("#exportCsvBtn").addEventListener("click", () => {
  if (!state.pipelineData) return;
  const cols = ["Gene", "UniProt_ID", "Verdict", "Dual_Localization", "MitoCarta3", "COMPARTMENTS", "TargetP_mTP", "DeepLoc_Mito", "DeepMito", "Core_Partners", "Reactome", "InterPro", "HPA_Main", "PDBs", "Papers"];
  const csvEsc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const rows = (state.pipelineData.proteins || []).map((p) => [
    p.uniprot.gene, p.uniprot.uniprot_id, p.conclusion.verdict_short || p.conclusion.final_classification,
    p.conclusion.dual_localization_status, p.mitocarta3.in_mitocarta3 ? "Yes" : "No",
    p.compartments.mitochondrion_confidence, p.targetp_2_0.mTP, p.deeploc_2_1.probabilities.Mitochondrion,
    p.deepmito.predicted_compartment, (p.core_mito_interactions || []).map((c) => `${c.partner}(${c.combined_score})`).join("; "),
    (p.reactome || []).length, (p.interpro || []).length, (p.hpa?.main_locations || []).join("; "),
    (p.pdb_structures || []).length, (p.literature?.papers || []).length,
  ].map(csvEsc).join(","));
  downloadText(`MitoDock_PPI_${state.pipelineData.organism.short}.csv`, [cols.join(","), ...rows].join("\n"), "text/csv;charset=utf-8");
});

function renderPipelineResults(data) {
  const proteins = data.proteins || [];
  $("#kpiStrip").classList.remove("hidden");
  $("#kpiTotal").textContent = proteins.length;
  $("#kpiCanonical").textContent = proteins.filter((p) => p.classification.badge === "canonical").length;
  $("#kpiNonCanon").textContent = proteins.filter((p) => p.classification.badge === "non_canonical").length;
  $("#kpiNonMito").textContent = proteins.filter((p) => p.classification.badge === "non_mito").length;
  $("#kpiEdges").textContent = data.topology.summary.total_edges;
  $("#kpiTopHub").textContent = data.topology.summary.top_hub || "-";

  renderConclusionsAndLiterature(proteins);
  renderClassificationCards(proteins);
  renderCoreMatrix(proteins);
  setupNetworkGraph(data.topology);

  state.autoDockings = data.auto_dockings || [];
  const chips = $("#autoDockedChips");
  if (state.autoDockings.length) {
    chips.innerHTML = `<span class="small muted" style="align-self:center">Auto-Docked Pairs:</span>` +
      state.autoDockings.map((d, idx) => `
        <button type="button" class="btn btn-chip auto-dock-btn" data-idx="${idx}">
          ⚛️ ${esc(d.normal.protein_a)} × ${esc(d.normal.protein_b)} (ΔG=${d.normal.metrics.dg_bind_kcal_mol})
        </button>
      `).join("");
    chips.querySelectorAll(".auto-dock-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const chosen = state.autoDockings[parseInt(b.dataset.idx, 10)];
        if (chosen) {
          state.dockingData = chosen;
          $("#dockProteinA").value = chosen.normal.protein_a;
          $("#dockProteinB").value = chosen.normal.protein_b;
          renderDockingResults(chosen);
        }
      });
    });
  } else { chips.innerHTML = ""; }

  $("#dockQuickPair").innerHTML = '<option value="">-- Pilih dari hasil PPI --</option>' +
    (data.suggested_pairs || []).map((p) =>
      `<option value="${esc(p.protein_a)}|${esc(p.protein_b)}|${p.string_score}">${esc(p.protein_a)} ↔ ${esc(p.protein_b)} (STRING: ${p.string_score})</option>`
    ).join("");

  if (data.default_docking) {
    state.dockingData = data.default_docking;
    $("#dockProteinA").value = data.default_docking.normal.protein_a;
    $("#dockProteinB").value = data.default_docking.normal.protein_b;
    renderDockingResults(data.default_docking);
  }
}

function renderPortalsHtml(portals) {
  if (!portals) return "";
  const map = [["uniprot_search", "UniProtKB"], ["rcsb_pdb", "RCSB PDB"], ["sciencedirect_elsevier", "ScienceDirect (Elsevier)"], ["pubmed", "PubMed"], ["europepmc", "Europe PMC"], ["researchgate", "ResearchGate"], ["thermofisher", "Thermo Fisher"]];
  return `<div class="portal-links">` + map.filter(([k]) => portals[k]).map(([k, label]) => `<a class="portal-link" href="${esc(portals[k])}" target="_blank" rel="noopener">↗ ${label}</a>`).join("") + `</div>`;
}

function renderPapersHtml(papers) {
  if (!papers || !papers.length) return `<div class="muted small" style="margin-top:8px">Gunakan tautan portal di atas untuk pencarian jurnal langsung.</div>`;
  return `<div class="paper-list">` + papers.map((pp) => `
    <div class="paper-item">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;flex-wrap:wrap">
        <a class="paper-title" href="${esc(pp.url)}" target="_blank" rel="noopener" style="flex:1">${esc(pp.title)}</a>
        ${pp.relevance_tag ? `<span class="pill pill-mint" style="font-size:0.68rem;white-space:nowrap">${esc(pp.relevance_tag)}</span>` : ""}
      </div>
      <div class="muted small" style="margin-top:3px"><strong>${esc(pp.journal)}</strong> (${esc(pp.year)})${pp.cited_by != null ? ` · Cited: ${pp.cited_by}` : ""}${pp.pmid ? ` · PMID: ${esc(pp.pmid)}` : ""}${pp.doi ? ` · DOI: ${esc(pp.doi)}` : ""}</div>
      ${(pp.highlights || []).map((h) => `<div class="paper-highlight">🎯 <strong>Key Role:</strong> ${esc(h)}</div>`).join("")}
    </div>
  `).join("") + `</div>`;
}

function renderConclusionsAndLiterature(proteins) {
  $("#conclusionsContainer").innerHTML = proteins.map((p) => {
    const conc = p.conclusion, lit = p.literature || { papers: [], portals: {} };
    const pdbs = p.pdb_structures || [], reactome = p.reactome || [], interpro = p.interpro || [], hpa = p.hpa || { available: false };
    const verdict = conc.verdict_short || conc.final_classification;
    const dualBadge = conc.dual_localization_status.startsWith("Ya") ? "badge-non_canonical" : "badge-non_mito";

    const pdbHtml = pdbs.length
      ? `<div class="pdb-pills">${pdbs.map((s) => `<a class="pdb-pill" href="${esc(s.url)}" target="_blank" rel="noopener">PDB ${esc(s.pdb_id)} (${esc(s.method)}${s.resolution_A ? ` ${s.resolution_A}Å` : ""})</a>`).join("")}</div>`
      : `<div class="muted small">AlphaFold DB pLDDT: ${p.alphafold_db?.global_plddt || "-"}%</div>`;
    const reacHtml = reactome.length ? `<div class="val-pills">${reactome.map((r) => `<a class="val-pill" href="${esc(r.url)}" target="_blank" rel="noopener">Reactome: ${esc(r.name)}</a>`).join("")}</div>` : `<div class="muted small">Tidak ada jalur Reactome langsung.</div>`;
    const iprHtml = interpro.length ? `<div class="val-pills">${interpro.map((d) => `<a class="val-pill ipr" href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.accession)}: ${esc(d.name)}</a>`).join("")}</div>` : `<div class="muted small">Tidak ada domain InterPro terpetakan.</div>`;
    const hpaHtml = hpa.available
      ? `<div class="val-pills">${(hpa.main_locations || []).map((l) => `<a class="val-pill hpa" href="${esc(hpa.url)}" target="_blank" rel="noopener">HPA Main: ${esc(l)}</a>`).join("")}${(hpa.additional_locations || []).map((l) => `<a class="val-pill hpa" href="${esc(hpa.url)}" target="_blank" rel="noopener">HPA Add: ${esc(l)}</a>`).join("")}${hpa.tissue_specificity ? `<span class="val-pill hpa">Tissue: ${esc(hpa.tissue_specificity)}</span>` : ""}</div>`
      : `<div class="muted small"><a class="portal-link" href="${esc(hpa.url || 'https://www.proteinatlas.org')}" target="_blank" rel="noopener">↗ Cari di Human Protein Atlas</a></div>`;

    return `
      <div class="conclusion-card">
        <div class="verdict-banner verdict-${esc(conc.badge)}">
          <div>
            <div class="small muted">KESIMPULAN KLASIFIKASI PROTEIN (${conc.validation_sources_count || 6} SUMBER VALIDASI)</div>
            <div class="verdict-title">${esc(conc.protein)} (${esc(conc.uniprot_id)}) → ${esc(verdict)}</div>
            <div class="small muted">${esc(p.uniprot.name)} · ${p.uniprot.length} aa</div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <span class="badge badge-${esc(conc.badge)}">${esc(verdict)}</span>
            <span class="badge ${dualBadge}">${esc(conc.dual_localization_status)}</span>
          </div>
        </div>
        <div class="conclusion-grid">
          <div class="conclusion-box">
            <h4>1. Dual-Localization</h4>
            <div><strong>${esc(conc.dual_localization_status)}</strong></div>
            <div class="muted" style="margin-top:4px">${esc(conc.dual_localization_detail)}</div>
          </div>
          <div class="conclusion-box">
            <h4>2. Fungsi Umum (UniProt) &amp; RCSB PDB</h4>
            <div>${esc(conc.general_function)}</div>
            <div style="margin-top:8px"><strong>RCSB PDB:</strong></div>
            ${pdbHtml}
          </div>
          <div class="conclusion-box">
            <h4>3. Peran Mitokondria (OMM vs. IMM)</h4>
            <div>${esc(conc.omm_imm_requirement)}</div>
          </div>
          <div class="conclusion-box">
            <h4>4. Validasi Multi-Sumber (Reactome · InterPro · HPA)</h4>
            <div class="small"><strong>Reactome Pathways:</strong></div>${reacHtml}
            <div class="small" style="margin-top:6px"><strong>InterPro Domains:</strong></div>${iprHtml}
            <div class="small" style="margin-top:6px"><strong>Human Protein Atlas:</strong></div>${hpaHtml}
          </div>
        </div>
        <div style="margin-top:14px">
          <strong style="font-size:0.84rem;color:var(--teal)">📚 Referensi Jurnal &amp; Highlight Literatur (${esc(lit.source)}):</strong>
          ${renderPortalsHtml(lit.portals)}
          ${renderPapersHtml(lit.papers)}
        </div>
      </div>
    `;
  }).join("");
}

function barRow(label, val, max = 1.0, cls = "") {
  const pct = Math.min(100, Math.max(0, (val / max) * 100));
  return `<div class="bar-row"><span class="bar-label" title="${esc(label)}">${esc(label)}</span><div class="bar-track"><div class="bar-fill ${cls}" style="width:${pct.toFixed(1)}%"></div></div><span class="bar-val">${typeof val === "number" ? val.toFixed(2) : val}</span></div>`;
}

function renderClassificationCards(proteins) {
  const container = $("#classificationContainer");
  container.innerHTML = proteins.map((p) => {
    const up = p.uniprot, mc = p.mitocarta3, comp = p.compartments, qgo = p.quickgo;
    const tp = p.targetp_2_0, dl = p.deeploc_2_1, dm = p.deepmito, cls = p.classification, af = p.alphafold_db;
    const dlBars = Object.entries(dl.probabilities).map(([k, v]) => barRow(k.replace("_", " "), v, 1.0, k === "Mitochondrion" ? "" : "amber")).join("");
    const dmBars = Object.entries(dm.probabilities).map(([k, v]) => barRow(k, v, 1.0)).join("");
    const compBars = Object.entries(comp.channels).map(([k, v]) => barRow(k.replace("_", " "), v, 5.0)).join("");
    const coreBadges = (p.core_mito_interactions || []).slice(0, 6).map((c) =>
      `<button type="button" class="btn btn-chip dock-jump" data-a="${esc(up.gene)}" data-b="${esc(c.partner)}" data-score="${c.combined_score}">${esc(c.partner)} (${c.combined_score}) ⚛️ Dock</button>`
    ).join(" ") || `<span class="muted small">Tidak ada koneksi inti ≥ threshold.</span>`;
    const goList = (qgo.mito_terms || []).slice(0, 5).map((g) => `${g.go_id}: ${g.term}`).join(" · ") || "Tidak ada GO mitokondria langsung di QuickGO";

    return `
      <div class="protein-card">
        <div class="protein-header">
          <div class="protein-title">
            <h3>${esc(up.gene)} <span class="muted small">(${esc(up.uniprot_id)} · ${up.length} aa)</span></h3>
            <div class="muted small">${esc(up.name)}</div>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
            <span class="badge badge-${esc(cls.badge)}">${esc(p.conclusion.verdict_short || cls.category)}</span>
            ${af.available ? `<span class="badge badge-good">AlphaFold pLDDT: ${af.global_plddt}%</span>` : `<span class="badge badge-non_mito">AF-DB: N/A</span>`}
          </div>
        </div>
        <div class="protein-grid">
          <div class="sub-box">
            <h4>MitoCarta 3.0 &amp; QuickGO</h4>
            <div class="small"><strong>MitoCarta 3.0:</strong> ${mc.in_mitocarta3 ? "✅ Ya (Kanonik)" : "❌ Tidak"}</div>
            <div class="small"><strong>Sub-Mito:</strong> ${esc(mc.submitochondrial_loc)}</div>
            <div class="small" style="margin-top:6px"><strong>COMPARTMENTS:</strong> ${comp.mitochondrion_confidence} / 5.0 ★</div>
            ${compBars}
            <div class="small muted" style="margin-top:6px"><strong>QuickGO:</strong> ${esc(goList)}</div>
          </div>
          <div class="sub-box">
            <h4>DeepLoc 2.1</h4>
            <div class="small" style="margin-bottom:6px"><strong>Primer:</strong> ${esc(dl.primary_localization)} · ${esc(dl.membrane_type)}</div>
            ${dlBars}
            <div class="small muted" style="margin-top:4px"><strong>Sinyal:</strong> ${esc(dl.sorting_signals.join("; "))}</div>
          </div>
          <div class="sub-box">
            <h4>TargetP 2.0 &amp; DeepMito</h4>
            <div class="small"><strong>P 2.0:</strong> ${esc(tp.prediction)} (mTP=${tp.mTP}, SP=${tp.SP}, noTP=${tp.noTP})</div>
            <div class="small"><strong>Muatan N-term:</strong> ${tp.nterm_net_charge >= 0 ? "+" : ""}${tp.nterm_net_charge} · <strong>μH:</strong> ${tp.amphipathic_moment_uH}</div>
            <div class="small" style="margin-bottom:8px"><strong>MPP:</strong> ${tp.mpp_cleavage?.found ? `${tp.mpp_cleavage.motif} @ aa ${tp.mpp_cleavage.cleavage_pos}` : "None"}</div>
            <div class="small"><strong>DeepMito:</strong> ${esc(dm.predicted_compartment)} (KD max=${dm.tmd_hydropathy_max})</div>
            ${dmBars}
          </div>
          <div class="sub-box">
            <h4>Koneksi Inti &amp; Mekanisme</h4>
            <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px">${coreBadges}</div>
            <ul style="margin:0;padding-left:18px;font-size:0.8rem">${cls.mechanisms.map((m) => `<li>${esc(m)}</li>`).join("")}</ul>
          </div>
        </div>
      </div>
    `;
  }).join("");

  container.querySelectorAll(".dock-jump").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("#dockProteinA").value = btn.dataset.a;
      $("#dockProteinB").value = btn.dataset.b;
      document.getElementById("sec-docking").scrollIntoView({ behavior: "smooth" });
      executeDocking(btn.dataset.a, btn.dataset.b, parseFloat(btn.dataset.score));
    });
  });
}

// --- Real 3D Docking + Stick Zoom-In ---
$("#pdbUploadInput").addEventListener("change", (e) => {
  const file = e.target.files[0];
  if (!file) { state.uploadedPdbText = null; return; }
  const reader = new FileReader();
  reader.onload = () => { state.uploadedPdbText = reader.result; };
  reader.readAsText(file);
});
$("#dockQuickPair").addEventListener("change", (e) => {
  if (!e.target.value) return;
  const [a, b] = e.target.value.split("|");
  $("#dockProteinA").value = a; $("#dockProteinB").value = b;
});
$("#runDockingBtn").addEventListener("click", () => {
  const a = $("#dockProteinA").value.trim(), b = $("#dockProteinB").value.trim();
  let sc = 0.85;
  if ($("#dockQuickPair").value) {
    const parts = $("#dockQuickPair").value.split("|");
    if (parts[0] === a && parts[1] === b) sc = parseFloat(parts[2]) || 0.85;
  }
  executeDocking(a, b, sc);
});

async function executeDocking(protein_a, protein_b, string_score = 0.85) {
  const taxid = $("#organismSelect").value, condition_id = $("#conditionSelect").value;
  $("#runDockingBtn").disabled = true;
  $("#dockingResultsContainer").innerHTML = `<div class="empty-state">Mengunduh struktur 3D AlphaFold DB asli untuk ${esc(protein_a)} &amp; ${esc(protein_b)} dan membandingkan kondisi ${esc(condition_id)}...</div>`;
  try {
    const res = await fetch("/api/dock_pair", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ protein_a, protein_b, taxid, condition_id, string_score, uploaded_pdb: state.uploadedPdbText }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Docking failed");
    state.dockingData = data;
    renderDockingResults(data);
  } catch (err) {
    $("#dockingResultsContainer").innerHTML = `<div class="alert-box alert-danger">Error: ${esc(err.message)}</div>`;
  } finally {
    $("#runDockingBtn").disabled = false;
  }
}

const DOCK_CONDITIONS_SHORT = [
  { id: "diabetes_hyperglycemia", label: "Diabetes (AGEs)" },
  { id: "diabetes_ros", label: "Severe ROS" },
  { id: "alzheimer_ad", label: "Alzheimer's (Aβ42)" },
  { id: "hyperlipidemia", label: "Hyperlipidemia (4-HNE)" },
  { id: "hyperinsulinemia", label: "Hyperinsulinemia" },
  { id: "mito_dysfunction", label: "Mito Dysfunction" },
  { id: "eps_mit_c2c12", label: "C2C12 EPS MIT (1 Hz)" },
  { id: "eps_hit_c2c12", label: "C2C12 EPS HIT (20–50 Hz)" },
  { id: "covid19_sars2", label: "COVID-19 (ORF9b)" },
  { id: "influenza_iav", label: "Influenza A (PB1-F2)" },
  { id: "fever_hyperthermia", label: "Fever (40°C / 313 K)" },
  { id: "normal", label: "Normal Only" },
];

async function switchDockingCondition(newConditionId) {
  if (!newConditionId) return;
  const topSelect = $("#conditionSelect");
  if (topSelect) topSelect.value = newConditionId;
  const a = (state.dockingData?.normal?.protein_a) || $("#dockProteinA").value.trim() || "MB";
  const b = (state.dockingData?.normal?.protein_b) || $("#dockProteinB").value.trim() || "CYCS";
  const statusEl = $("#dockSwitchStatus");
  if (statusEl) statusEl.textContent = `Membandingkan ${a} × ${b} (${newConditionId})...`;
  const taxid = $("#organismSelect").value;
  try {
    const res = await fetch("/api/dock_pair", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ protein_a: a, protein_b: b, taxid, condition_id: newConditionId, string_score: 0.85, uploaded_pdb: state.uploadedPdbText }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Docking comparison failed");
    state.dockingData = data;
    renderDockingResults(data);
  } catch (err) {
    if (statusEl) statusEl.textContent = `Gagal: ${err.message}`;
  }
}

function renderDockingCard(res, title, badgeCls, extraHeaderHtml = "") {
  const m = res.metrics, bs = res.bond_summary, adh = res.adhesion_classification;
  const warnClass = m.interface_plddt < 80 || m.iptm < 0.60 ? "alert-warn" : "alert-ok";
  const adhAlert = adh.code === "stable_adhesion" ? "alert-ok" : (adh.code === "transient" ? "alert-warn" : "alert-danger");
  return `
    <div class="card">
      <div class="card-head-row">
        <h3 style="margin:0">${esc(title)}</h3>
        <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
          ${extraHeaderHtml}
          <span class="badge ${badgeCls}">${esc(res.protein_a)} (A) ↔ ${esc(res.protein_b)} (B)</span>
        </div>
      </div>
      <div class="muted small">Struktur: ${esc(res.source)}</div>
      <div class="metric-grid">
        <div class="metric-tile"><span>Interface pLDDT</span><strong>${m.interface_plddt}%</strong></div>
        <div class="metric-tile"><span>Global pLDDT / pTM</span><strong>${m.global_plddt}% / ${m.ptm}</strong></div>
        <div class="metric-tile"><span>ipTM</span><strong>${m.iptm}</strong></div>
        <div class="metric-tile"><span>pDockQ</span><strong>${m.pdockq}</strong></div>
        <div class="metric-tile"><span>Interface PAE</span><strong>${m.interface_pae_A} Å</strong></div>
        <div class="metric-tile"><span>Buried Surface Area</span><strong>${m.bsa_A2} Å²</strong></div>
        <div class="metric-tile"><span>ΔG_bind</span><strong>${m.dg_bind_kcal_mol} kcal/mol</strong></div>
        <div class="metric-tile"><span>Kd Estimate</span><strong>${esc(m.kd_estimate)}</strong></div>
      </div>
      <div class="metric-grid" style="margin-top:8px">
        <div class="metric-tile"><span>Total Ikatan</span><strong>${bs.total_bonds}</strong></div>
        <div class="metric-tile"><span>Salt Bridges (≤4.0Å)</span><strong>${bs.salt_bridges}</strong></div>
        <div class="metric-tile"><span>H-Bonds (≤3.5Å)</span><strong>${bs.hydrogen_bonds}</strong></div>
        <div class="metric-tile"><span>Hidrofobik / π</span><strong>${bs.hydrophobic_contacts} / ${bs.aromatic_pi}</strong></div>
        <div class="metric-tile"><span>Rata-rata Jarak</span><strong>${bs.mean_bond_distance_A} Å</strong></div>
        <div class="metric-tile"><span>Steric Clashes</span><strong>${m.steric_clashes}</strong></div>
      </div>
      <div class="alert-box ${warnClass}">${res.confidence_warnings.map((w) => `<div>• ${esc(w)}</div>`).join("")}</div>
      <div class="alert-box ${adhAlert}"><strong>${esc(adh.label)}</strong><br/><span class="small">${esc(adh.rationale)}</span></div>
    </div>
  `;
}

function renderDockingResults(data) {
  $("#downloadNormalPdbBtn").disabled = !data.pdb_normal;
  $("#downloadCondPdbBtn").disabled = !data.pdb_perturbed;
  $("#downloadAf3JsonBtn").disabled = !data.af3_export_normal;
  state.molMode = "normal";

  const activeCondId = data.condition?.id || $("#conditionSelect")?.value || "diabetes_hyperglycemia";
  const condOptionsHtml = DOCK_CONDITIONS_SHORT.map((c) =>
    `<option value="${esc(c.id)}"${c.id === activeCondId ? " selected" : ""}>${esc(c.label)}</option>`
  ).join("");
  const condPillsHtml = DOCK_CONDITIONS_SHORT.map((c) =>
    `<button type="button" class="dock-cond-pill${c.id === activeCondId ? " active" : ""}" data-cond="${esc(c.id)}">${esc(c.label)}</button>`
  ).join("");

  const compareBarHtml = `
    <div class="dock-compare-bar">
      <div class="dock-compare-top">
        <div class="dock-compare-pair">
          <span class="badge badge-canonical">Normal Fisiologis (pH 7.4, 37 °C)</span>
          <strong class="muted">vs.</strong>
          <select id="dockCompareConditionSelect" aria-label="Pilih kondisi patologis untuk komparasi docking">${condOptionsHtml}</select>
        </div>
        <span id="dockSwitchStatus" class="small muted">Klik tombol kondisi di bawah untuk mengganti hasil docking secara langsung</span>
      </div>
      <div class="dock-cond-pills">${condPillsHtml}</div>
    </div>
  `;

  const inlineCardSwitch = `<select id="dockCardConditionSelect" class="cond-inline-switch" aria-label="Ganti kondisi docking">${condOptionsHtml}</select>`;
  const normalHtml = renderDockingCard(data.normal, "🟢 Kondisi Normal Fisiologis", "badge-canonical");
  const pertHtml = data.perturbed ? renderDockingCard(data.perturbed, `🟠 ${data.condition.label}`, "badge-non_canonical", inlineCardSwitch) : "";

  let diffHtml = "";
  if (data.comparison) {
    const c = data.comparison;
    const mods = (data.modifications || []).map((m) => `<li><strong>Chain ${esc(m.chain)} ${esc(m.residue)}</strong> — ${esc(m.modification)}: <span class="muted">${esc(m.chemical_effect)}</span></li>`).join("") || "<li>Tidak ada residu antarmuka langsung yang dimodifikasi.</li>";
    diffHtml = `
      <div class="card">
        <h3>⚡ Perbandingan Kondisi vs. Normal — ${esc(data.condition.label)}</h3>
        <div class="metric-grid">
          <div class="metric-tile"><span>ΔΔG</span><strong>${c.delta_dg_kcal_mol >= 0 ? "+" : ""}${c.delta_dg_kcal_mol} kcal/mol</strong></div>
          <div class="metric-tile"><span>Kd Fold Change</span><strong>${c.kd_fold_change}×</strong></div>
          <div class="metric-tile"><span>Δ Ikatan Kimia</span><strong>${c.delta_bonds >= 0 ? "+" : ""}${c.delta_bonds}</strong></div>
          <div class="metric-tile"><span>Δ BSA</span><strong>${c.delta_bsa_A2 >= 0 ? "+" : ""}${c.delta_bsa_A2} Å²</strong></div>
          <div class="metric-tile"><span>Δ ipTM / Δ pDockQ</span><strong>${c.delta_iptm} / ${c.delta_pdockq}</strong></div>
          <div class="metric-tile"><span>Vonis Dampak</span><strong>${esc(c.impact_verdict)}</strong></div>
        </div>
        <div class="lit-box">
          <strong>Interpretasi Biokimia &amp; Literatur:</strong> ${esc(c.biological_interpretation)}<br/>
          <span class="small"><strong>Catatan Komputasi Docking/MD:</strong> ${esc(data.condition.docking_md_note || "")}</span>
        </div>
        <h4 style="margin:12px 0 6px;font-size:0.84rem;color:var(--teal)">Modifikasi Residu Antarmuka:</h4>
        <ul style="margin:0;padding-left:18px;font-size:0.82rem">${mods}</ul>
      </div>
    `;
  }

  const bondRows = (data.normal.bonds || []).map((b, idx) => `
    <tr class="bond-row" data-idx="${idx}" title="Klik untuk Zoom-In 3D Stick ke pasangan residu ini">
      <td><strong>${esc(b.res_a)}</strong> (${esc(b.atom_a)})</td>
      <td><strong>${esc(b.res_b)}</strong> (${esc(b.atom_b)})</td>
      <td><span class="badge ${b.category === "Electrostatic" ? "badge-non_canonical" : (b.category === "H-Bond" ? "badge-good" : "badge-non_mito")}">${esc(b.type)}</span></td>
      <td><strong>${b.distance_A} Å</strong></td>
      <td>${b.plddt_pair}%</td>
      <td>${esc(b.strength)}</td>
    </tr>
  `).join("") || `<tr><td colspan="6" class="muted">Tidak ada ikatan kimia antar-rantai dalam ambang Ångström.</td></tr>`;

  const pertBondRows = data.perturbed ? (data.perturbed.bonds || []).map((b) => `
    <tr><td><strong>${esc(b.res_a)}</strong> (${esc(b.atom_a)})</td><td><strong>${esc(b.res_b)}</strong> (${esc(b.atom_b)})</td><td>${esc(b.type)}</td><td><strong>${b.distance_A} Å</strong></td><td>${b.plddt_pair}%</td><td>${esc(b.strength)}</td></tr>
  `).join("") : "";

  $("#dockingResultsContainer").innerHTML = `
    ${compareBarHtml}
    <div class="compare-grid">${normalHtml}${pertHtml}</div>
    ${diffHtml}
    <div class="card">
      <div class="viewer-row">
        <div>
          <h4 style="margin:0 0 8px">Visualisasi 3D AlphaFold — Residu Ikatan (Stick) vs. Non-Ikatan (Cartoon/Surface)</h4>
          <div class="viewer-toggle-row">
            <button id="view3dNormalBtn" type="button" class="btn btn-chip active-toggle">🟢 Normal (${(data.normal.bonds || []).length})</button>
            ${data.perturbed ? `<button id="view3dCondBtn" type="button" class="btn btn-chip">🟠 Patologis (${(data.perturbed.bonds || []).length})</button>` : ""}
            <button id="styleCartoonBtn" type="button" class="btn btn-chip active-toggle">Cartoon</button>
            <button id="styleSurfaceBtn" type="button" class="btn btn-chip">Surface</button>
            <button id="zoomInterfaceBtn" type="button" class="btn btn-mint-soft" style="padding:5px 10px;font-size:0.75rem">🔍 Zoom Ikatan (Stick)</button>
            <button id="zoomFullBtn" type="button" class="btn btn-chip">🌐 Full View</button>
          </div>
          <div id="viewer3dmol"></div>
          <canvas id="complex3dCanvas" width="460" height="380" class="hidden"></canvas>
          <p class="muted small" style="margin-top:6px">
            <strong>Biru</strong> = ${esc(data.normal.protein_a)} (Chain A), <strong>Hijau Teal</strong> = ${esc(data.normal.protein_b)} (Chain B). Bagian <strong>berikatan</strong> tampil sebagai <strong>Stick</strong>; klik <strong>🔍 Zoom Ikatan</strong> atau klik baris tabel di samping untuk zoom langsung ke residu ikatan!
          </p>
        </div>
        <div>
          <h4 style="margin:0 0 8px">Daftar Ikatan Kimia Antarmuka — Klik Baris untuk Zoom 3D Stick</h4>
          <div class="table-wrap" style="max-height:400px">
            <table id="bondTable">
              <thead><tr><th>Residu A</th><th>Residu B</th><th>Jenis Ikatan</th><th>Jarak (Å)</th><th>Pair pLDDT</th><th>Kekuatan</th></tr></thead>
              <tbody>${bondRows}</tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
    ${data.perturbed ? `
      <div class="card">
        <h4 style="margin:0 0 8px">Ikatan Kimia Tersisa Setelah Kondisi (${esc(data.condition.label)})</h4>
        <div class="table-wrap" style="max-height:240px">
          <table>
            <thead><tr><th>Residu A</th><th>Residu B</th><th>Jenis Ikatan</th><th>Jarak (Å)</th><th>Pair pLDDT</th><th>Kekuatan</th></tr></thead>
            <tbody>${pertBondRows || '<tr><td colspan="6" class="muted">Semua ikatan kunci antarmuka terputus akibat modifikasi!</td></tr>'}</tbody>
          </table>
        </div>
      </div>
    ` : ""}
  `;

  renderReal3DComplex(data.pdb_normal, data.normal.bonds, state.molStyle);

  // Wire instant condition switcher controls (top comparator bar + inline right-card selector)
  const cmpSelect = $("#dockCompareConditionSelect");
  if (cmpSelect) cmpSelect.addEventListener("change", (e) => switchDockingCondition(e.target.value));
  const cardSelect = $("#dockCardConditionSelect");
  if (cardSelect) cardSelect.addEventListener("change", (e) => switchDockingCondition(e.target.value));
  $$("#dockingResultsContainer .dock-cond-pill").forEach((btn) => {
    btn.addEventListener("click", () => switchDockingCondition(btn.dataset.cond));
  });

  const btnNorm = $("#view3dNormalBtn"), btnCond = $("#view3dCondBtn");
  const btnCart = $("#styleCartoonBtn"), btnSurf = $("#styleSurfaceBtn");
  const rerender = () => {
    const pdb = state.molMode === "cond" && data.pdb_perturbed ? data.pdb_perturbed : data.pdb_normal;
    const bnds = state.molMode === "cond" && data.perturbed ? data.perturbed.bonds : data.normal.bonds;
    renderReal3DComplex(pdb, bnds, state.molStyle);
  };
  if (btnNorm && btnCond) {
    btnNorm.onclick = () => { state.molMode = "normal"; btnNorm.classList.add("active-toggle"); btnCond.classList.remove("active-toggle"); rerender(); };
    btnCond.onclick = () => { state.molMode = "cond"; btnCond.classList.add("active-toggle"); btnNorm.classList.remove("active-toggle"); rerender(); };
  }
  if (btnCart && btnSurf) {
    btnCart.onclick = () => { state.molStyle = "cartoon"; btnCart.classList.add("active-toggle"); btnSurf.classList.remove("active-toggle"); rerender(); };
    btnSurf.onclick = () => { state.molStyle = "surface"; btnSurf.classList.add("active-toggle"); btnCart.classList.remove("active-toggle"); rerender(); };
  }
  $("#zoomInterfaceBtn").onclick = () => zoomToBondingInterface();
  $("#zoomFullBtn").onclick = () => { if (state.glViewer) { state.glViewer.zoomTo({}, 500); state.glViewer.render(); } };

  // Click any bond row to zoom straight into that residue pair in 3D Stick mode!
  $$("#bondTable tbody tr.bond-row").forEach((tr) => {
    tr.addEventListener("click", () => {
      $$("#bondTable tbody tr.bond-row").forEach((r) => r.classList.remove("selected-bond"));
      tr.classList.add("selected-bond");
      const b = (data.normal.bonds || [])[parseInt(tr.dataset.idx, 10)];
      if (b && state.glViewer) {
        state.glViewer.zoomTo({ or: [{ chain: "A", resi: [b.res_seq_a] }, { chain: "B", resi: [b.res_seq_b] }] }, 550);
        state.glViewer.render();
      }
    });
  });
}

function zoomToBondingInterface() {
  if (!state.glViewer || !state.activeBonds.length) return;
  const resA = [...new Set(state.activeBonds.slice(0, 14).map((b) => b.res_seq_a))];
  const resB = [...new Set(state.activeBonds.slice(0, 14).map((b) => b.res_seq_b))];
  state.glViewer.zoomTo({ or: [{ chain: "A", resi: resA }, { chain: "B", resi: resB }] }, 600);
  state.glViewer.render();
}

function renderReal3DComplex(pdbText, bonds, style = "cartoon") {
  const container = $("#viewer3dmol");
  const fallbackCanvas = $("#complex3dCanvas");
  state.activeBonds = bonds || [];
  if (!container || !pdbText) return;

  if (typeof window.$3Dmol !== "undefined") {
    container.classList.remove("hidden");
    fallbackCanvas.classList.add("hidden");
    container.innerHTML = "";
    try {
      const viewer = window.$3Dmol.createViewer(container, { backgroundColor: "#F8FAFC" });
      viewer.addModel(pdbText, "pdb");

      // Non-bonding parts: clean Cartoon or translucent Surface
      viewer.setStyle({ chain: "A" }, { cartoon: { color: "#0284C7", thickness: 0.35, opacity: style === "surface" ? 0.55 : 0.92 } });
      viewer.setStyle({ chain: "B" }, { cartoon: { color: "#059669", thickness: 0.35, opacity: style === "surface" ? 0.55 : 0.92 } });
      if (style === "surface") {
        viewer.addSurface(window.$3Dmol.SurfaceType.VDW, { opacity: 0.38, color: "#38BDF8" }, { chain: "A" });
        viewer.addSurface(window.$3Dmol.SurfaceType.VDW, { opacity: 0.38, color: "#34D399" }, { chain: "B" });
      }

      // Bonding interface residues: crisp high-detail Stick + Ball with element colors!
      const resA = [...new Set(state.activeBonds.slice(0, 16).map((b) => b.res_seq_a))];
      const resB = [...new Set(state.activeBonds.slice(0, 16).map((b) => b.res_seq_b))];
      if (resA.length) {
        viewer.addStyle({ chain: "A", resi: resA }, { stick: { radius: 0.22, colorscheme: "default" }, sphere: { radius: 0.28, colorscheme: "default" } });
      }
      if (resB.length) {
        viewer.addStyle({ chain: "B", resi: resB }, { stick: { radius: 0.22, colorscheme: "default" }, sphere: { radius: 0.28, colorscheme: "default" } });
      }

      // Draw dashed chemical bond cylinders & readable light-theme Ångström labels
      const caMap = {};
      for (const ln of pdbText.split("\n")) {
        if (!ln.startsWith("ATOM  ") || ln.slice(12, 16).trim() !== "CA") continue;
        const ch = ln.slice(21, 22).trim() || "A";
        const rs = parseInt(ln.slice(22, 26).trim(), 10);
        caMap[`${ch}_${rs}`] = { x: parseFloat(ln.slice(30, 38)), y: parseFloat(ln.slice(38, 46)), z: parseFloat(ln.slice(46, 54)) };
      }
      state.activeBonds.slice(0, 10).forEach((b) => {
        const pa = caMap[`A_${b.res_seq_a}`], pb = caMap[`B_${b.res_seq_b}`];
        if (!pa || !pb) return;
        const col = b.category === "Electrostatic" ? "#D97706" : (b.category === "H-Bond" ? "#0284C7" : "#475569");
        viewer.addCylinder({ start: pa, end: pb, radius: 0.14, color: col, dashed: true, dashLength: 0.35, gapLength: 0.25 });
        viewer.addLabel(`${b.res_a}–${b.res_b} (${b.distance_A}Å)`, {
          position: { x: (pa.x + pb.x) / 2, y: (pa.y + pb.y) / 2, z: (pa.z + pb.z) / 2 },
          fontSize: 10.5, fontColor: "#111827", backgroundColor: "#FEF08A", backgroundOpacity: 0.9, borderColor: "#D97706", borderThickness: 1,
        });
      });

      viewer.zoomTo();
      viewer.render();
      state.glViewer = viewer;
      if (typeof ResizeObserver !== "undefined") {
        new ResizeObserver(() => {
          if (state.glViewer === viewer) { viewer.resize(); viewer.render(); }
        }).observe(container);
      }
      return;
    } catch (e) {}
  }

  container.classList.add("hidden");
  fallbackCanvas.classList.remove("hidden");
}

// --- Downloads ---
function downloadText(filename, text, mime = "text/plain") {
  const blob = new Blob([text], { type: mime });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = filename; a.click();
}
$("#downloadNormalPdbBtn").addEventListener("click", () => { if (state.dockingData?.pdb_normal) downloadText(`${state.dockingData.normal.protein_a}_${state.dockingData.normal.protein_b}_normal.pdb`, state.dockingData.pdb_normal); });
$("#downloadCondPdbBtn").addEventListener("click", () => { if (state.dockingData?.pdb_perturbed) downloadText(`${state.dockingData.normal.protein_a}_${state.dockingData.normal.protein_b}_condition.pdb`, state.dockingData.pdb_perturbed); });
$("#downloadAf3JsonBtn").addEventListener("click", () => {
  if (state.dockingData?.af3_export_condition) {
    downloadText(`AF3_${state.dockingData.normal.protein_a}_${state.dockingData.normal.protein_b}.json`, JSON.stringify({ normal: state.dockingData.af3_export_normal, condition: state.dockingData.af3_export_condition }, null, 2), "application/json");
  }
});

// --- Light-Theme Upgraded STRING PPI Network ---
function setupNetworkGraph(topology) {
  const s = topology.summary;
  $("#networkSummaryBox").innerHTML = `
    <div class="kv-item"><span>Total Nodes</span><strong>${s.total_nodes}</strong></div>
    <div class="kv-item"><span>Total PPI Edges</span><strong>${s.total_edges}</strong></div>
    <div class="kv-item"><span>Network Density</span><strong>${s.network_density}</strong></div>
    <div class="kv-item"><span>Avg Clustering</span><strong>${s.avg_clustering_coefficient}</strong></div>
    <div class="kv-item"><span>Top Hub / Bridge</span><strong>${esc(s.top_hub || "-")}</strong></div>
  `;

  $("#topologyTable tbody").innerHTML = (topology.nodes || []).map((n) => `
    <tr>
      <td><strong>${esc(n.gene)}</strong> ${n.is_core ? "⚡" : ""}</td>
      <td><span class="badge badge-${esc(n.badge)}">${esc(n.category)}</span></td>
      <td><strong>${n.degree}</strong></td>
      <td>${n.weighted_degree}</td>
      <td>${n.betweenness_centrality}</td>
      <td>${n.closeness_centrality}</td>
      <td>${n.clustering_coefficient}</td>
      <td>${n.nearest_mito_core ? `${esc(n.nearest_mito_core)} (${n.hops_to_core} hop)` : "-"}</td>
      <td>${esc(n.topology_role)}</td>
    </tr>
  `).join("");

  const canvas = $("#networkCanvas");
  const cssW = Math.max(280, Math.floor((canvas.parentElement?.clientWidth || 760) - 2));
  const cssH = cssW < 540 ? Math.max(360, Math.round(cssW * 1.05)) : 490;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.style.width = "100%";
  canvas.style.height = `${cssH}px`;
  canvas.width = Math.round(cssW * dpr);
  canvas.height = Math.round(cssH * dpr);
  state.netLogicalW = cssW;
  state.netLogicalH = cssH;
  state.netDpr = dpr;

  const W = cssW, H = cssH;
  const scaleR = Math.min(W, H) / 480;
  const coreList = (topology.nodes || []).filter((n) => n.is_core);
  const inputList = (topology.nodes || []).filter((n) => !n.is_core);
  const nodes = [];
  coreList.forEach((n, idx) => {
    const a = (idx / Math.max(1, coreList.length)) * Math.PI * 2 - Math.PI / 2;
    nodes.push({ ...n, x: W / 2 + Math.cos(a) * (115 * scaleR), y: H / 2 + Math.sin(a) * (110 * scaleR) });
  });
  inputList.forEach((n, idx) => {
    const a = (idx / Math.max(1, inputList.length)) * Math.PI * 2 - Math.PI / 4;
    nodes.push({ ...n, x: W / 2 + Math.cos(a) * (205 * scaleR), y: H / 2 + Math.sin(a) * (185 * scaleR) });
  });

  const byGene = new Map(nodes.map((n) => [n.gene, n]));
  const edges = (topology.edges || []).filter((e) => byGene.has(e.source) && byGene.has(e.target));

  const minGap = Math.max(52, 74 * scaleR);
  const padX = Math.max(34, 48 * scaleR);
  const padY = Math.max(36, 44 * scaleR);
  for (let step = 0; step < 110; step++) {
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const a = nodes[i], b = nodes[j];
        const dx = b.x - a.x, dy = b.y - a.y;
        const dist = Math.max(1, Math.hypot(dx, dy));
        if (dist < minGap) {
          const push = (minGap - dist) * 0.25;
          a.x -= (dx / dist) * push; a.y -= (dy / dist) * push;
          b.x += (dx / dist) * push; b.y += (dy / dist) * push;
        } else {
          const f = (1600 * scaleR) / (dist * dist);
          a.x -= (dx / dist) * f; a.y -= (dy / dist) * f;
          b.x += (dx / dist) * f; b.y += (dy / dist) * f;
        }
      }
    }
    edges.forEach((e) => {
      const a = byGene.get(e.source), b = byGene.get(e.target);
      const dx = b.x - a.x, dy = b.y - a.y, dist = Math.max(1, Math.hypot(dx, dy));
      const targetLen = (115 - e.combined_score * 22) * scaleR;
      const pull = (dist - targetLen) * 0.018 * e.combined_score;
      a.x += (dx / dist) * pull; a.y += (dy / dist) * pull;
      b.x -= (dx / dist) * pull; b.y -= (dy / dist) * pull;
    });
    nodes.forEach((n) => {
      n.x = Math.max(padX, Math.min(W - padX, n.x + (W / 2 - n.x) * 0.01));
      n.y = Math.max(padY, Math.min(H - padY, n.y + (H / 2 - n.y) * 0.01));
    });
  }

  state.netNodes = nodes;
  state.netEdges = edges;
  drawNetwork();
}

function edgeColorByConfidence(score) {
  if (score >= 0.90) return { stroke: "rgba(1, 94, 82, 0.85)", width: 3.0 };
  if (score >= 0.70) return { stroke: "rgba(29, 111, 165, 0.75)", width: 2.2 };
  if (score >= 0.40) return { stroke: "rgba(217, 119, 6, 0.65)", width: 1.5 };
  return { stroke: "rgba(148, 163, 184, 0.5)", width: 1.0 };
}
function degreeRingColor(deg) {
  if (deg >= 6) return "#F5B82E";
  if (deg >= 3) return "#009E83";
  return "#CBD5E1";
}

function drawNetwork() {
  const canvas = $("#networkCanvas"), ctx = canvas.getContext("2d");
  const dpr = state.netDpr || 1;
  const W = state.netLogicalW || canvas.width;
  const H = state.netLogicalH || canvas.height;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, W, H);
  const byGene = new Map(state.netNodes.map((n) => [n.gene, n]));
  const focusGene = state.hoveredNode?.gene || state.selectedNode?.gene;
  const compact = W < 500;

  state.netEdges.forEach((e) => {
    const a = byGene.get(e.source), b = byGene.get(e.target);
    if (!a || !b) return;
    const isConn = !focusGene || e.source === focusGene || e.target === focusGene;
    const st = edgeColorByConfidence(e.combined_score);
    ctx.save();
    ctx.globalAlpha = isConn ? 1.0 : 0.14;
    ctx.strokeStyle = st.stroke;
    ctx.lineWidth = isConn && focusGene ? st.width + 0.8 : st.width;
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    if (focusGene && (e.source === focusGene || e.target === focusGene)) {
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = "#CBD5E1"; ctx.lineWidth = 1;
      ctx.fillRect(mx - 17, my - 8, 34, 15); ctx.strokeRect(mx - 17, my - 8, 34, 15);
      ctx.fillStyle = "#111827"; ctx.font = "bold 9.5px Inter, sans-serif"; ctx.textAlign = "center";
      ctx.fillText(e.combined_score.toFixed(2), mx, my + 3);
    }
    ctx.restore();
  });

  state.netNodes.forEach((n) => {
    const r = (compact ? 10 : 12) + Math.min(compact ? 9 : 13, n.degree * (compact ? 0.95 : 1.3));
    const fill = n.is_core ? "#015E52" : (n.badge === "canonical" ? "#009E83" : (n.badge === "non_canonical" ? "#F5B82E" : "#94A3B8"));

    ctx.beginPath(); ctx.arc(n.x, n.y, r + 3.5, 0, Math.PI * 2);
    ctx.strokeStyle = state.selectedNode?.gene === n.gene ? "#111827" : degreeRingColor(n.degree);
    ctx.lineWidth = state.selectedNode?.gene === n.gene ? 2.8 : 2; ctx.stroke();

    ctx.fillStyle = fill; ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#FFFFFF"; ctx.font = `bold ${compact ? 9 : 10}px Inter, sans-serif`; ctx.textAlign = "center";
    ctx.fillText(String(n.degree), n.x, n.y + 3.2);

    ctx.font = `bold ${compact ? 9.5 : 11}px Inter, sans-serif`;
    const tw = ctx.measureText(n.gene).width + 8;
    ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
    ctx.fillRect(n.x - tw / 2, n.y - r - 20, tw, 14);
    ctx.fillStyle = "#111827";
    ctx.fillText(n.gene, n.x, n.y - r - 10);
  });
}

function getCanvasCoords(canvas, clientX, clientY) {
  const rect = canvas.getBoundingClientRect();
  const W = state.netLogicalW || rect.width;
  const H = state.netLogicalH || rect.height;
  return {
    mx: (clientX - rect.left) * (W / Math.max(1, rect.width)),
    my: (clientY - rect.top) * (H / Math.max(1, rect.height)),
  };
}

function selectNetworkNode(hit) {
  state.selectedNode = hit;
  $("#selectedNodeBox").innerHTML = `
    <div class="kv-item"><span>Gen</span><strong>${esc(hit.gene)}</strong></div>
    <div class="kv-item"><span>Kategori</span><strong>${esc(hit.category)}</strong></div>
    <div class="kv-item"><span>Degree / Strength</span><strong>${hit.degree} / ${hit.weighted_degree}</strong></div>
    <div class="kv-item"><span>Betweenness</span><strong>${hit.betweenness_centrality}</strong></div>
    <div class="kv-item"><span>Clustering</span><strong>${hit.clustering_coefficient}</strong></div>
    <div class="kv-item"><span>Inti Terdekat</span><strong>${hit.nearest_mito_core || "-"} (${hit.hops_to_core ?? "-"} hop)</strong></div>
  `;
}

const netCanvasEl = $("#networkCanvas");
netCanvasEl.addEventListener("pointerdown", (e) => {
  const { mx, my } = getCanvasCoords(netCanvasEl, e.clientX, e.clientY);
  const hitRadius = e.pointerType === "touch" ? 30 : 22;
  const hit = state.netNodes.find((n) => Math.hypot(n.x - mx, n.y - my) <= hitRadius);
  if (hit) {
    e.preventDefault();
    state.draggingNode = hit;
    selectNetworkNode(hit);
    try { netCanvasEl.setPointerCapture(e.pointerId); } catch (_) {}
    drawNetwork();
  }
});
netCanvasEl.addEventListener("pointermove", (e) => {
  const { mx, my } = getCanvasCoords(netCanvasEl, e.clientX, e.clientY);
  if (state.draggingNode) {
    e.preventDefault();
    const W = state.netLogicalW || 400, H = state.netLogicalH || 360;
    state.draggingNode.x = Math.max(24, Math.min(W - 24, mx));
    state.draggingNode.y = Math.max(28, Math.min(H - 24, my));
    drawNetwork();
    return;
  }
  if (e.pointerType !== "touch") {
    const hit = state.netNodes.find((n) => Math.hypot(n.x - mx, n.y - my) <= 22) || null;
    if (hit !== state.hoveredNode) { state.hoveredNode = hit; netCanvasEl.style.cursor = hit ? "pointer" : "default"; drawNetwork(); }
  }
});
const stopNetDrag = () => { state.draggingNode = null; };
netCanvasEl.addEventListener("pointerup", stopNetDrag);
netCanvasEl.addEventListener("pointercancel", stopNetDrag);
window.addEventListener("pointerup", stopNetDrag);

// --- Core Matrix & Thresholds ---
function renderCoreMatrix(proteins) {
  const coreGenes = state.mitoCorePanel.map((c) => c.gene);
  const headers = ["Protein Input", "Verdict", ...coreGenes, "Mekanisme"];
  const rows = proteins.map((p) => {
    const map = new Map((p.core_mito_interactions || []).map((c) => [c.partner, c.combined_score]));
    const cells = coreGenes.map((cg) => {
      const sc = map.get(cg);
      if (sc === undefined) return `<td class="muted">—</td>`;
      const cls = sc >= 0.85 ? "badge-canonical" : (sc >= 0.65 ? "badge-good" : "badge-non_canonical");
      return `<td><span class="badge ${cls}">${sc.toFixed(2)}</span></td>`;
    }).join("");
    return `<tr><td><strong>${esc(p.uniprot.gene)}</strong></td><td><span class="badge badge-${esc(p.classification.badge)}">${esc(p.conclusion.verdict_short || p.classification.category)}</span></td>${cells}<td class="small">${esc(p.classification.mechanisms[0] || "-")}</td></tr>`;
  }).join("");
  $("#coreMatrixContainer").innerHTML = `<table><thead><tr>${headers.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table>`;
}

function renderThresholds() {
  $("#thresholdsContainer").innerHTML = state.thresholds.map((t) => `
    <div class="threshold-card">
      <div class="card-head-row">
        <h3>${esc(t.name)} <span class="muted small">(${esc(t.unit)})</span></h3>
        <span class="badge badge-good">${esc(t.category)}</span>
      </div>
      ${t.thresholds.map((r) => `<div class="threshold-row"><div><span class="badge badge-${esc(r.status)}">${esc(r.range)}</span></div><div>${esc(r.meaning)}</div></div>`).join("")}
      ${t.interpretation_under_80 ? `<div class="alert-box alert-warn"><strong>Catatan Khusus &lt; 80%:</strong> ${esc(t.interpretation_under_80)}</div>` : ""}
      <div class="muted small" style="margin-top:8px"><strong>Referensi:</strong> ${esc(t.citation)}</div>
    </div>
  `).join("");
}

initApp();
