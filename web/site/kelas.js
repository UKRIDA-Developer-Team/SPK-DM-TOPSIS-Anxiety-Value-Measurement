import { analyze, endAnalysis } from "./analysis-client.js";
// Two modes on one page, no reloads:
//   Analisis kelas      ranked list -> drawer with one student's detail -> export
//   Analisis satu siswa form -> result next to it
// List state (search, filter, sort) lives in `view` and survives the drawer and mode switches.

const $ = (sel, el = document) => el.querySelector(sel);
const STORE = "prioritas.settings.v1";
const PAGE = 200;
const LEVEL = {
  tinggi: { label: "Tinggi", title: "Prioritas tinggi", sub: "Perlu perhatian lebih dulu" },
  sedang: { label: "Sedang", title: "Prioritas sedang", sub: "Perlu perhatian" },
  rendah: { label: "Rendah", title: "Prioritas rendah", sub: "Belum perlu perhatian khusus" },
};
const LEVEL_ORDER = { tinggi: 0, sedang: 1, rendah: 2 };
const DEFAULT_DIR = { rank: 1, id: 1, level: 1, score: -1, factor: 1, action: 1 };
const FORM_GROUPS = [
  ["Identitas", ["age", "gender"]],
  ["Belajar", ["study_hours_per_day", "academic_performance", "exam_pressure"]],
  ["Tidur dan aktivitas", ["sleep_hours", "physical_activity"]],
  ["Tekanan dan kondisi", ["stress_level", "financial_stress", "family_expectation", "burnout_score"]],
];
const EXAMPLES = {
  "risiko tinggi": { age: 17, gender: "Female", study_hours_per_day: 9, academic_performance: 58, exam_pressure: 9,
    sleep_hours: 4.5, physical_activity: 0.5, stress_level: 9, financial_stress: 8, family_expectation: 9, burnout_score: 8 },
  "risiko rendah": { age: 16, gender: "Male", study_hours_per_day: 3, academic_performance: 85, exam_pressure: 3,
    sleep_hours: 8, physical_activity: 5, stress_level: 2, financial_stress: 2, family_expectation: 4, burnout_score: 0.5 },
};

const app = {
  meta: null,
  settings: null,
  data: null,
  mode: "kelas",
  view: { q: "", level: "all", referral: false, sort: "rank", dir: 1, limit: PAGE },
  visible: [],
  drawer: null,          // { mode: "student" | "settings", id }
  returnFocus: null,
  reloadTimer: null,
  bound: false,
  generation: 0,
  classRequest: 0,
  detailRequest: 0,
};

// ---------- helpers ----------

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmt = (x, d = 1) => Number(x).toFixed(d).replace(".", ",");
const num = (n) => Number(n).toLocaleString("id-ID");

function defaults() {
  const d = app.meta ? app.meta.defaults : { tinggi: 20, sedang: 30 };
  return { src: "demo", bobot: "equal", w: {}, tinggi: d.tinggi, sedang: d.sedang, showScore: true };
}

function loadSettings() {
  try { return { ...defaults(), ...JSON.parse(localStorage.getItem(STORE) || "{}"), src: "demo" }; } catch { return defaults(); }
}

function saveSettings() {
  const { bobot, w, tinggi, sedang, showScore } = app.settings;
  try { localStorage.setItem(STORE, JSON.stringify({ bobot, w, tinggi, sedang, showScore })); } catch { /* browser storage is optional */ }
}

function analysisSettings() {
  const s = app.settings;
  const settings = { src: s.src, bobot: s.bobot, tinggi: s.tinggi, sedang: s.sedang };
  if (s.bobot === "custom") {
    for (const c of app.meta.criteria) settings["w_" + c.code] = s.w[c.code] ?? 1;
  }
  return settings;
}

function showOffline(on, message) {
  if (message) $("#load-error p").textContent = message;
  $("#load-error").hidden = !on;
  $("#view-kelas").hidden = on || app.mode !== "kelas";
  $("#view-satu").hidden = on || app.mode !== "satu";
}

// ---------- loading ----------

async function init() {
  const generation = app.generation;
  try {
    app.meta = await analyze("meta");
  } catch (error) {
    if (error.name !== "AbortError") showOffline(true, error.message);
    return;
  }
  if (generation !== app.generation) return;
  showOffline(false);
  app.settings = loadSettings();
  saveSettings();
  if (!app.bound) { bind(); app.bound = true; }
  renderSatuForm();
  await loadClass();
  if (generation === app.generation) route();
}

async function loadClass() {
  const request = ++app.classRequest;
  $("#summary").textContent = "Memuat…";
  try {
    const data = await analyze("class", { settings: analysisSettings() });
    if (request !== app.classRequest) return;
    app.data = data;
  } catch (err) {
    if (request === app.classRequest && err.name !== "AbortError") {
      $("#summary").textContent = err.message;
    }
    return;
  }
  showOffline(false);
  app.settings.src = app.data.source.key;
  renderDataBar();
  renderFilters();
  renderList();
  if (app.drawer?.mode === "student") {
    if (app.data.students.some((s) => s.id === app.drawer.id)) loadStudent(app.drawer.id);
    else closeDrawer();
  }
}

function scheduleReload() {
  clearTimeout(app.reloadTimer);
  app.reloadTimer = setTimeout(loadClass, 250);
}

// ---------- modes ----------

function setMode(mode, { focus = false } = {}) {
  app.mode = mode;
  for (const tab of document.querySelectorAll(".modes [role=tab]")) tab.setAttribute("aria-selected", String(tab.dataset.mode === mode));
  $("#view-kelas").hidden = mode !== "kelas";
  $("#view-satu").hidden = mode !== "satu";
  if (mode === "satu") {
    if (app.drawer) closeDrawer();
    history.replaceState(null, "", "#satu-siswa");
    if (focus) $("#satu-form input, #satu-form select")?.focus();
  } else if (!app.drawer) {
    history.replaceState(null, "", location.pathname + location.search);
  }
}

function route() {
  if (location.hash === "#unggah") { setMode("kelas"); openSettings(); return; }
  if (location.hash === "#satu-siswa") { setMode("satu"); return; }
  const m = location.hash.match(/^#siswa=(.+)$/);
  const id = m && decodeURIComponent(m[1]);
  if (id && app.drawer?.id !== id && app.data?.students.some((s) => s.id === id)) { setMode("kelas"); openStudent(id); }
}

// ---------- class list ----------

function renderDataBar() {
  const src = app.data.source, s = app.data.summary;
  $("#class-name").textContent = src.name;
  $("#class-n").textContent = `· ${num(s.n)} siswa`;
  $("#dummy-badge").hidden = !src.dummy;
  document.title = "Analisis kelas · low-cortisol";
  document.body.classList.toggle("hide-score", !app.settings.showScore);
  const notes = [];
  if (src.dropped) notes.push(`${num(src.dropped)} baris dilewati karena datanya tidak lengkap atau di luar rentang.`);
  if (src.duplicates) notes.push(`${num(src.duplicates)} baris duplikat dibuang.`);
  if (src.straight_lining) notes.push(`${num(src.straight_lining)} responden menjawab seragam pada semua skala.`);
  const ev = !src.dummy && app.data.batch_eval;
  if (ev) {
    notes.push(`Evaluasi pada ${num(ev.n)} data berlabel: MAE ${fmt(ev.mae, 2)} · R² ${fmt(ev.r2, 2)} · keselarasan peringkat ρ = ${fmt(ev.spearman, 2)} (${fmt(ev.top20_hit * 100, 1)}% dari 20% kecemasan tertinggi masuk prioritas tinggi).`);
  }
  const notice = $("#notice");
  notice.hidden = notes.length === 0;
  notice.textContent = notes.join(" ");
  const st = app.settings;
  $("#legend").innerHTML =
    `<span class="level tinggi">Tinggi</span> ${st.tinggi}% skor teratas, disarankan konseling ` +
    `<span class="sep">·</span> <span class="level sedang">Sedang</span> ${st.sedang}% berikutnya ` +
    `<span class="sep">·</span> <span class="level rendah">Rendah</span> sisanya ` +
    (st.showScore ? `<span class="sep">·</span> Skor 0–100: makin tinggi, makin perlu diperhatikan ` : "") +
    `<span class="sep">·</span> Klik baris untuk melihat alasan dan saran.`;
  const flagged = app.data.students.filter((x) => x.level === "tinggi" || x.referral).length;
  const exp = $("#export");
  exp.textContent = `Unduh ${num(flagged)} perlu perhatian (CSV)`;
  exp.title = "Siswa prioritas tinggi dan yang disarankan rujukan";
  exp.setAttribute("aria-disabled", String(flagged === 0));
}

function renderFilters() {
  const s = app.data.summary;
  const items = [["all", "Semua", s.n], ["tinggi", "Tinggi", s.tinggi], ["sedang", "Sedang", s.sedang], ["rendah", "Rendah", s.rendah]];
  $("#filters").innerHTML = items.map(([key, label, n]) =>
    `<button type="button" data-level="${key}" aria-pressed="${app.view.level === key}">${label}<span class="n">${num(n)}</span></button>`).join("");
}

function compare(a, b) {
  const v = app.view, d = v.dir;
  switch (v.sort) {
    case "id": return d * a.id.localeCompare(b.id, "id", { numeric: true });
    case "level": return d * (LEVEL_ORDER[a.level] - LEVEL_ORDER[b.level]) || a.rank - b.rank;
    case "score": return d * (a.score - b.score) || a.rank - b.rank;
    case "factor": return d * a.factor.localeCompare(b.factor, "id") || a.rank - b.rank;
    case "action": return d * a.action.localeCompare(b.action, "id") || a.rank - b.rank;
    default: return d * (a.rank - b.rank) || a.id.localeCompare(b.id, "id", { numeric: true });
  }
}

function renderList() {
  const v = app.view;
  const q = v.q.trim().toLowerCase();
  const all = app.data.students;
  app.visible = all.filter((s) =>
    (v.level === "all" || s.level === v.level) && (!v.referral || s.referral) && (!q || s.id.toLowerCase().includes(q)))
    .sort(compare);

  const s = app.data.summary;
  const parts = [`<b>${num(s.tinggi)}</b> perlu konseling`, `<b>${num(s.rujukan)}</b> disarankan rujukan ke psikolog`];
  const filtered = app.visible.length !== all.length;
  $("#summary").innerHTML = (filtered ? `Menampilkan <b>${num(app.visible.length)}</b> dari ${num(s.n)} · ` : "") + parts.join(" · ");

  const shown = app.visible.slice(0, v.limit);
  const selected = app.drawer?.mode === "student" ? app.drawer.id : null;
  $("#rows").innerHTML = shown.map((st) => `
    <tr tabindex="0" data-id="${esc(st.id)}" aria-selected="${st.id === selected}">
      <td class="c-rank">${st.rank}</td>
      <td class="c-id">${esc(st.id)}</td>
      <td class="c-level"><span class="level ${st.level}">${LEVEL[st.level].label}</span></td>
      <td class="c-score">${fmt(st.score)}</td>
      <td class="c-factor">${esc(st.factor)}</td>
      <td class="c-action${st.referral ? " ref" : ""}">${esc(st.action)}</td>
    </tr>`).join("");
  $("#empty").hidden = app.visible.length > 0;
  const rest = app.visible.length - shown.length;
  $("#more").hidden = rest <= 0;
  $("#more").textContent = `Tampilkan ${num(Math.min(PAGE, rest))} berikutnya`;

  for (const th of document.querySelectorAll("th[data-sort]")) {
    const on = th.dataset.sort === v.sort;
    th.setAttribute("aria-sort", on ? (v.dir > 0 ? "ascending" : "descending") : "none");
  }
}

function rowFor(id) {
  return [...document.querySelectorAll("#rows tr")].find((tr) => tr.dataset.id === id);
}

// ---------- drawer (student detail, settings) ----------

function openDrawer(mode, title) {
  if (!app.drawer) app.returnFocus = document.activeElement;
  app.drawer = { mode };
  $("#drawer-title").textContent = title;
  $("#prev").hidden = $("#next").hidden = mode !== "student";
  $("#scrim").hidden = false;
  $("#drawer").hidden = false;
  if (mode !== "student") {
    for (const tr of document.querySelectorAll('#rows tr[aria-selected="true"]')) tr.setAttribute("aria-selected", "false");
    if (app.mode === "kelas") history.replaceState(null, "", location.pathname + location.search);
  }
}

function closeDrawer() {
  if (!app.drawer) return;
  const id = app.drawer.id;
  app.drawer = null;
  $("#drawer").hidden = true;
  $("#scrim").hidden = true;
  if (app.mode === "kelas") history.replaceState(null, "", location.pathname + location.search);
  for (const tr of document.querySelectorAll('#rows tr[aria-selected="true"]')) tr.setAttribute("aria-selected", "false");
  const row = id && rowFor(id);
  (row || app.returnFocus || document.body).focus?.();
}

function openStudent(id) {
  openDrawer("student", id);
  app.drawer.id = id;
  if (app.settings.src === "demo") history.replaceState(null, "", "#siswa=" + encodeURIComponent(id));
  for (const tr of document.querySelectorAll("#rows tr")) tr.setAttribute("aria-selected", String(tr.dataset.id === id));
  const i = app.visible.findIndex((s) => s.id === id);
  $("#prev").disabled = i <= 0;
  $("#next").disabled = i < 0 || i >= app.visible.length - 1;
  loadStudent(id);
  $("#close").focus();
}

async function loadStudent(id) {
  const request = ++app.detailRequest;
  const body = $("#drawer-body");
  body.innerHTML = '<p class="sub">Memuat…</p>';
  try {
    const d = await analyze("student", { id, settings: analysisSettings() });
    if (request === app.detailRequest && app.drawer?.id === id) body.innerHTML = detailHTML(d);
  } catch (err) {
    if (request === app.detailRequest && app.drawer?.id === id && err.name !== "AbortError") {
      body.innerHTML = `<p class="error">${esc(err.message)}</p>`;
    }
  }
}

function step(delta) {
  if (app.drawer?.mode !== "student") return;
  const i = app.visible.findIndex((s) => s.id === app.drawer.id);
  const next = app.visible[i + delta];
  if (!next) return;
  if (app.visible.indexOf(next) >= app.view.limit) { app.view.limit += PAGE; renderList(); }
  openStudent(next.id);
  rowFor(next.id)?.scrollIntoView({ block: "nearest" });
}

function detailHTML(d) {
  const lv = LEVEL[d.level];
  const scoreText = app.settings.showScore ? `Skor ${fmt(d.score)} dari 100 · ` : "";
  const factors = d.factors.map((f) => `<li><b>${esc(f.label)}</b><span>${esc(f.detail)} · ${esc(f.compare)}</span></li>`).join("");
  const actions = d.actions.map((a) =>
    `<li class="${a.key === "referral" ? "referral" : ""}"><b>${esc(a.title)}</b><span>${esc(a.text)}</span></li>`).join("");
  const pct = Math.round(d.compare.below * 100);
  const unit = (c) => (c.unit ? ` ${esc(c.unit)}` : "");
  const crit = (d.criteria || []).map((c) => `
    <tr class="${c.worse ? "worse" : ""}">
      <td><span class="code">${c.code}</span> ${esc(c.label)}<small>${esc(c.direction)}</small></td>
      <td class="num">${fmt(c.value, c.digits)}${unit(c)}</td>
      <td class="num muted">${fmt(c.median, c.digits)}</td>
      <td><span class="meter" title="Lebih perlu perhatian daripada ${Math.round(c.concern * 100)}% siswa lain"><span style="width:${(c.concern * 100).toFixed(0)}%"></span></span><span class="pct">${Math.round(c.concern * 100)}%</span></td>
    </tr>`).join("");
  return `
    <div class="prio ${d.level}">${lv.title}</div>
    <p class="sub">${lv.sub}. ${scoreText}peringkat ${num(d.rank)} dari ${num(d.n)}</p>
    <h3>Faktor utama</h3>
    <ol class="factors">${factors || "<li><span>Tidak ada faktor yang menonjol.</span></li>"}</ol>
    <h3>Saran</h3>
    <ul class="actions">${actions}</ul>
    ${crit ? `<h3>Rincian per faktor</h3>
    <table class="crit">
      <thead><tr><th>Faktor</th><th class="num">Siswa</th><th class="num">Median</th><th>Posisi</th></tr></thead>
      <tbody>${crit}</tbody>
    </table>
    <p class="help">Posisi = persentase siswa lain di ${esc(d.compare.group)} yang kondisinya lebih ringan pada faktor itu.
      Baris tebal = lebih buruk dari median.</p>` : ""}
    <h3>Dibanding ${esc(d.compare.group)}</h3>
    ${strip(d)}
    <p class="sub">Skornya lebih tinggi dari ${pct}% siswa di ${esc(d.compare.group)}.</p>
    ${sensitivityHTML(d.sensitivity)}`;
}

function sensitivityHTML(sens) {
  if (!sens || !sens.criteria?.length) return "";
  const status = sens.changed === 0
    ? `Stabil pada semua ${sens.total} skenario`
    : `Berubah pada ${sens.changed} dari ${sens.total} skenario`;
  const rows = sens.criteria.map((c) => {
    const cells = c.scenarios.map((x) =>
      `<td class="${x.changed ? "changed" : ""}" title="Peringkat ${num(x.rank)}">${esc(x.label)}</td>`).join("");
    return `<tr><td><span class="code">${c.code}</span> ${esc(c.label)}</td>${cells}</tr>`;
  }).join("");
  return `
    <details class="sens-box">
      <summary>Stabilitas saran saat bobot diubah ±10% / ±20% <span class="muted">· ${status}</span></summary>
      <p class="help">Menunjukkan apakah saran utama berubah bila bobot satu faktor digeser −20%, −10%, +10%, atau +20%.</p>
      <div class="table-wrap"><table class="crit sens">
        <thead><tr><th>Faktor</th><th>−20%</th><th>−10%</th><th>+10%</th><th>+20%</th></tr></thead>
        <tbody>${rows}</tbody>
      </table></div>
    </details>`;
}

function strip(d) {
  const c = d.compare, W = 400, x = (s) => 8 + (s / 100) * (W - 16), base = 32;
  let marks = "";
  if (c.points) {
    marks = c.points.map((p) => `<line class="tick" x1="${x(p).toFixed(1)}" x2="${x(p).toFixed(1)}" y1="${base - 6}" y2="${base + 6}"/>`).join("");
  } else {
    const top = Math.max(...c.bins, 1), bw = (W - 16) / c.bins.length;
    marks = c.bins.map((n, i) => {
      const h = (n / top) * 18;
      return `<rect class="bin" x="${(8 + i * bw + 1).toFixed(1)}" y="${(base - h).toFixed(1)}" width="${(bw - 2).toFixed(1)}" height="${h.toFixed(1)}"/>`;
    }).join("");
  }
  // "Sedang" label sits left of its line, "Tinggi" right of its line, so close cut-offs never collide.
  const cuts = [["Tinggi", c.cut_high, 3, "start"]];
  if (c.cut_mid != null) cuts.push(["Sedang", c.cut_mid, -3, "end"]);
  const cutMarks = cuts.map(([label, v, dx, anchor]) =>
    `<line class="cut" x1="${x(v).toFixed(1)}" x2="${x(v).toFixed(1)}" y1="8" y2="${base + 8}"/>` +
    `<text x="${(x(v) + dx).toFixed(1)}" y="11" text-anchor="${anchor}">${label}</text>`).join("");
  const color = getComputedStyle(document.documentElement).getPropertyValue(`--p-${d.level}`).trim();
  return `<svg class="strip" viewBox="0 0 ${W} 46" role="img" aria-label="Posisi skor dibanding ${esc(c.group)}">
    <line class="base" x1="8" x2="${W - 8}" y1="${base}" y2="${base}"/>${marks}${cutMarks}
    <circle class="me" cx="${x(d.score).toFixed(1)}" cy="${base}" r="6" fill="${color}"/>
    <text x="8" y="45">0</text><text x="${W - 8}" y="45" text-anchor="end">100</text></svg>`;
}

// ---------- Analisis satu siswa ----------

function renderSatuForm(values) {
  const byKey = Object.fromEntries(app.meta.fields.map((f) => [f.key, f]));
  const current = values || {};
  const field = (f) => {
    if (f.key === "gender") {
      const opts = [["Female", "Perempuan"], ["Male", "Laki-laki"], ["Other", "Lainnya"]]
        .map(([v, l]) => `<option value="${v}"${(current.gender || "Female") === v ? " selected" : ""}>${l}</option>`).join("");
      return `<label class="k-field"><span>${esc(f.label)}</span><select name="gender">${opts}</select></label>`;
    }
    const value = current[f.key] ?? (f.key === "age" ? 16 : f.default);
    return `<label class="k-field"><span>${esc(f.label)} <small>${esc(f.unit)}</small></span>
      <input name="${f.key}" type="number" inputmode="decimal" min="${f.low}" max="${f.high}" step="0.1" value="${value}" required></label>`;
  };
  const groups = FORM_GROUPS.map(([title, keys]) =>
    `<fieldset><legend>${title}</legend><div class="field-row">${keys.map((k) => field(byKey[k])).join("")}</div></fieldset>`).join("");
  const examples = Object.keys(EXAMPLES).map((k) => `<button type="button" class="linklike" data-example="${k}">${k}</button>`).join(" · ");
  $("#satu-form").innerHTML = `
    <p class="examples">Isi contoh: ${examples}</p>
    <div id="satu-errors"></div>
    ${groups}
    <div class="form-actions"><button class="btn btn--primary" type="submit">Hitung prioritas</button></div>`;
}

async function submitSatu(form) {
  const data = Object.fromEntries(new FormData(form));
  const out = $("#satu-result");
  out.innerHTML = `<p class="placeholder">Menghitung…</p>`;
  $("#satu-errors").innerHTML = "";
  const generation = app.generation;
  try {
    const d = await analyze("check", { answers: data, settings: analysisSettings() });
    if (generation !== app.generation) return;
    out.innerHTML = `<h2 class="result-title">Hasil analisis</h2>` + detailHTML(d);
  } catch (err) {
    if (err.name === "AbortError" || generation !== app.generation) return;
    const errors = err.body?.errors || [err.message];
    $("#satu-errors").innerHTML = `<ul class="errors">${errors.map((e) => `<li>${esc(e)}</li>`).join("")}</ul>`;
    out.innerHTML = `<p class="placeholder">Perbaiki isian yang ditandai, lalu hitung lagi.</p>`;
  }
}

// ---------- settings ----------

function openSettings() {
  openDrawer("settings", "Pengaturan");
  renderSettings();
}

function renderSettings(uploadMessage = "") {
  const s = app.settings, m = app.meta;
  const sources = m.sources.map((src) => `
    <label><span><input type="radio" name="src" value="${esc(src.key)}"${src.key === s.src ? " checked" : ""}>
      ${esc(src.name)}${src.dummy ? ' <span class="tag">Data contoh</span>' : ""}</span>
      <span class="n">${num(src.n)} siswa</span></label>`).join("");
  const profiles = m.profiles.map((p) => `
    <label class="${p.available ? "" : "off"}"><span><input type="radio" name="bobot" value="${p.key}"${p.key === s.bobot ? " checked" : ""}${p.available ? "" : " disabled"}>
      ${esc(p.label)}</span>${p.available ? "" : '<span class="n">belum ada</span>'}</label>`).join("");
  const weights = m.criteria.map((c) => `
    <label for="w-${c.code}">${esc(c.label)}</label>
    <input id="w-${c.code}" name="w_${c.code}" type="number" min="0" step="0.5" value="${s.w[c.code] ?? 1}">`).join("");
  const ok = uploadMessage.startsWith("✓");
  $("#drawer-body").innerHTML = `
    <form id="settings-form">
      <h3>Data kelas</h3>
      <div class="options" role="radiogroup" aria-label="Data kelas">${sources}</div>
      <label class="k-field"><span>Unggah kelas baru (CSV atau Excel)</span><input id="upload" type="file" accept=".csv,.xlsx,.xls"></label>
      <p class="help">Tabel siswa atau ekspor kuesioner Google Form dibaca di tab ini. Data dihapus saat tab dimuat ulang, ditutup, atau saat Anda mengakhiri sesi.</p>
      <p id="upload-msg" class="${ok ? "help" : "error"}"${uploadMessage ? "" : " hidden"}>${esc(uploadMessage.replace(/^✓ /, ""))}</p>

      <h3>Batas prioritas</h3>
      <p class="inline-num">Tinggi <input name="tinggi" type="number" min="5" max="50" step="1" value="${s.tinggi}"> % siswa dengan skor teratas</p>
      <p class="inline-num">Sedang <input name="sedang" type="number" min="0" max="80" step="1" value="${s.sedang}"> % berikutnya</p>
      <p class="help">Siswa prioritas tinggi adalah yang disarankan konseling. Sisanya prioritas rendah.</p>

      <h3>Bobot faktor</h3>
      <p class="help" style="margin:0 0 6px">Seberapa besar tiap faktor ikut menentukan prioritas.</p>
      <div class="options" role="radiogroup" aria-label="Bobot faktor">${profiles}</div>
      <div id="custom-weights" class="weights-grid"${s.bobot === "custom" ? "" : " hidden"}>${weights}</div>
      <p class="help"${s.bobot === "custom" ? "" : " hidden"} id="weights-help">Angka hanya dibandingkan satu sama lain; tidak perlu berjumlah 100.</p>

      <h3>Tampilan</h3>
      <label class="check"><input name="showScore" type="checkbox"${s.showScore ? " checked" : ""}> Tampilkan skor 0–100</label>

      <div class="links"><a href="metode" target="_blank" rel="noopener">Cara perhitungan</a>
        <button type="button" id="reset-settings">Kembalikan ke bawaan</button></div>
    </form>`;
}

function readSettings(form) {
  const s = app.settings, f = new FormData(form);
  s.src = f.get("src") || s.src;
  s.bobot = f.get("bobot") || s.bobot;
  const clamp = (v, lo, hi, d) => { const n = Number(v); return Number.isFinite(n) ? Math.min(hi, Math.max(lo, Math.round(n))) : d; };
  s.tinggi = clamp(f.get("tinggi"), 5, 50, s.tinggi);
  s.sedang = clamp(f.get("sedang"), 0, Math.min(80, 100 - s.tinggi), s.sedang);
  for (const c of app.meta.criteria) {
    const v = Number(f.get("w_" + c.code));
    if (Number.isFinite(v) && v >= 0) s.w[c.code] = v;
  }
  s.showScore = f.get("showScore") === "on";
  saveSettings();
  $("#custom-weights").hidden = $("#weights-help").hidden = s.bobot !== "custom";
}

const MAX_FILE_SIZE = 5 * 1024 * 1024;
let importing = false;

async function upload(file) {
  if (importing) return;
  const generation = app.generation;
  importing = true;
  $("#upload").disabled = true;
  const message = $("#upload-msg");
  message.hidden = false;
  message.textContent = "Membaca berkas…";
  try {
    if (file.size > MAX_FILE_SIZE) throw new Error("Berkas lebih besar dari 5 MB.");
    const content = new Uint8Array(await file.arrayBuffer());
    if (generation !== app.generation) return;
    const r = await analyze("import", { name: file.name }, content);
    const meta = await analyze("meta");
    if (generation !== app.generation) return;
    app.meta = meta;
    app.settings.src = r.src;
    const extra = [];
    if (r.dropped) extra.push(`${num(r.dropped)} baris dilewati`);
    if (r.duplicates) extra.push(`${num(r.duplicates)} duplikat`);
    if (r.straight_lining) extra.push(`${num(r.straight_lining)} respons seragam`);
    if (app.drawer?.mode === "settings") {
      renderSettings(`✓ ${r.name}: ${num(r.n)} siswa dimuat` + (extra.length ? ` (${extra.join(", ")}).` : "."));
    }
    setMode("kelas");
    await loadClass();
  } catch (err) {
    if (generation === app.generation && app.drawer?.mode === "settings" && err.name !== "AbortError") {
      renderSettings(err.message);
    }
  } finally {
    if (generation === app.generation) importing = false;
  }
}

async function exportClass(event) {
  const button = event.currentTarget;
  if (button.getAttribute("aria-disabled") === "true") return;
  const generation = app.generation;
  const name = app.data.source.name.replace(/[^\p{L}\p{N}._-]+/gu, "_");
  button.setAttribute("aria-disabled", "true");
  try {
    const csv = await analyze("export", { settings: analysisSettings() });
    if (generation !== app.generation) return;
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `perlu_perhatian_${name}.csv`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (error) {
    if (error.name !== "AbortError") $("#summary").textContent = error.message;
  } finally {
    if (generation === app.generation) button.removeAttribute("aria-disabled");
  }
}

function clearSession() {
  endAnalysis();
  history.replaceState(null, "", location.pathname);
  location.reload();
}

// ---------- events ----------

function bind() {
  $("#retry").addEventListener("click", init);
  for (const tab of document.querySelectorAll(".modes [role=tab]")) {
    tab.addEventListener("click", () => setMode(tab.dataset.mode, { focus: true }));
  }

  $("#q").addEventListener("input", (e) => { app.view.q = e.target.value; app.view.limit = PAGE; renderList(); });
  $("#q").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && app.visible.length === 1) openStudent(app.visible[0].id);
    if (e.key === "ArrowDown") { e.preventDefault(); $("#rows tr")?.focus(); }
  });
  $("#filters").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-level]");
    if (!b) return;
    app.view.level = b.dataset.level;
    app.view.limit = PAGE;
    renderFilters();
    renderList();
  });
  $("#only-referral").addEventListener("change", (e) => { app.view.referral = e.target.checked; renderList(); });
  for (const th of document.querySelectorAll("th[data-sort]")) {
    th.querySelector("button").addEventListener("click", () => {
      const key = th.dataset.sort, v = app.view;
      v.dir = v.sort === key ? -v.dir : DEFAULT_DIR[key];
      v.sort = key;
      renderList();
    });
  }
  const rows = $("#rows");
  rows.addEventListener("click", (e) => { const tr = e.target.closest("tr[data-id]"); if (tr) openStudent(tr.dataset.id); });
  rows.addEventListener("keydown", (e) => {
    const tr = e.target.closest("tr[data-id]");
    if (!tr || !["Enter", " ", "ArrowDown", "ArrowUp"].includes(e.key)) return;
    e.preventDefault();
    e.stopPropagation();
    if (e.key === "Enter" || e.key === " ") openStudent(tr.dataset.id);
    if (e.key === "ArrowDown") tr.nextElementSibling?.focus();
    if (e.key === "ArrowUp") (tr.previousElementSibling || $("#q")).focus();
  });
  $("#more").addEventListener("click", () => { app.view.limit += PAGE; renderList(); });
  $("#export").addEventListener("click", exportClass);
  $("#clear-session").addEventListener("click", clearSession);

  $("#btn-settings").addEventListener("click", openSettings);
  $("#btn-data").addEventListener("click", openSettings);
  $("#close").addEventListener("click", closeDrawer);
  $("#scrim").addEventListener("click", closeDrawer);
  $("#prev").addEventListener("click", () => step(-1));
  $("#next").addEventListener("click", () => step(1));

  const satu = $("#satu-form");
  satu.addEventListener("submit", (e) => { e.preventDefault(); submitSatu(satu); });
  satu.addEventListener("click", (e) => {
    const ex = e.target.closest("[data-example]");
    if (!ex) return;
    renderSatuForm(EXAMPLES[ex.dataset.example]);
    submitSatu(satu);
  });

  const body = $("#drawer-body");
  body.addEventListener("click", (e) => {
    if (e.target.id === "reset-settings") {
      app.settings = defaults();
      saveSettings();
      renderSettings();
      loadClass();
    }
  });
  body.addEventListener("change", (e) => {
    const form = e.target.closest("#settings-form");
    if (!form) return;
    if (e.target.id === "upload") { if (e.target.files[0]) upload(e.target.files[0]); return; }
    readSettings(form);
    if (e.target.name === "showScore") { renderDataBar(); return; }
    scheduleReload();
  });

  window.addEventListener("hashchange", route);
  document.addEventListener("keydown", (e) => {
    const typing = /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement?.tagName);
    if (e.key === "Escape") {
      if (app.drawer) { e.preventDefault(); closeDrawer(); }
      else if (document.activeElement === $("#q") && app.view.q) { $("#q").value = ""; app.view.q = ""; renderList(); }
      return;
    }
    if (e.key === "/" && !typing) {
      e.preventDefault();
      if (app.drawer) closeDrawer();
      setMode("kelas");
      $("#q").focus();
      return;
    }
    if (app.drawer?.mode === "student" && !typing && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
      e.preventDefault();
      step(e.key === "ArrowDown" ? 1 : -1);
    }
  });
}

window.addEventListener("pagehide", () => {
  app.generation++;
  app.classRequest++;
  app.detailRequest++;
  clearTimeout(app.reloadTimer);
  app.data = null;
  app.meta = null;
  app.settings = null;
  app.visible = [];
  app.drawer = null;
  app.returnFocus = null;
  app.view.q = "";
  $("#rows").replaceChildren();
  $("#drawer-body").replaceChildren();
  $("#satu-form").reset();
  $("#satu-result").replaceChildren();
  $("#q").value = "";
  $("#class-name").textContent = "";
  $("#class-n").textContent = "";
  $("#summary").textContent = "";
  $("#notice").textContent = "";
});

init();
