// Final presentation (<= 15 minutes) -> deliverables/ppt/Presentasi-SPK-TOPSIS-Kecemasan.pptx
const path = require('path');
const fs = require('fs');
const pptxgen = require('pptxgenjs');

const ROOT = path.resolve(__dirname, '..');
const SCREENS = path.join(ROOT, 'ppt', 'screens');           // app screenshots (see ppt/screens)
const OUT = path.join(ROOT, 'ppt', 'Presentasi-SPK-TOPSIS-Kecemasan.pptx');
const { GROUP, MEMBERS } = require('./team');

const C = { deep: '0F4C5C', teal: '1B7A8C', mint: 'D8EFEC', ice: 'F2F8F7', coral: 'E36414', ink: '1E2A30', mute: '5F6F75', white: 'FFFFFF', line: 'C9DAD7' };
const H = 'Cambria', B = 'Calibri';

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';   // 13.33 x 7.5
pres.author = GROUP;
pres.title = 'SPK TOPSIS Kecemasan Siswa';

const W = 13.33;
function title(slide, text, sub) {
  slide.addText(text, { x: 0.6, y: 0.35, w: W - 1.2, h: 0.8, fontFace: H, fontSize: 34, bold: true, color: C.deep, margin: 0, isTextBox: true });
  if (sub) slide.addText(sub, { x: 0.6, y: 1.12, w: W - 1.2, h: 0.45, fontFace: B, fontSize: 16, color: C.mute, margin: 0, isTextBox: true });
}
function badge(slide, n, x, y, d = 0.55, fill = C.teal) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
  slide.addText(String(n), { x, y, w: d, h: d, fontFace: B, fontSize: 18, bold: true, color: C.white, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
}
function card(slide, x, y, w, h, fill = C.ice) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: C.line, width: 0.75 } });
}
function text(slide, t, o) { slide.addText(t, { fontFace: B, fontSize: 15, color: C.ink, margin: 0, isTextBox: true, valign: 'top', ...o }); }
function bullets(slide, items, o) {
  slide.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { fontFace: B, fontSize: 15, color: C.ink, paraSpaceAfter: 6, valign: 'top', isTextBox: true, ...o });
}
function img(slide, file, x, y, w, maxH) {
  const buf = fs.readFileSync(file);
  const pw = buf.readUInt32BE(16), ph = buf.readUInt32BE(20);
  let h = w * ph / pw;
  if (maxH && h > maxH) { h = maxH; w = h * pw / ph; }
  slide.addImage({ path: file, x, y, w, h, altText: path.basename(file) });
  return { w, h };
}
function footer(slide, n) {
  slide.addText(`${GROUP} · SPK TOPSIS Kecemasan Siswa`, { x: 0.6, y: 7.05, w: 6, h: 0.3, fontFace: B, fontSize: 10, color: C.mute, margin: 0, isTextBox: true });
  slide.addText(String(n), { x: W - 1.1, y: 7.05, w: 0.5, h: 0.3, fontFace: B, fontSize: 10, color: C.mute, align: 'right', margin: 0, isTextBox: true });
}

// Numbers below come from the app (tests/test_topsis.py, Analysis page) and PPT-Doc_CRISP-DM/fase4-5.
const LABELS = ['Konseling', 'Olahraga', 'Belajar', 'Tidur', 'Chill/Healing'];
function table(slide, rows, o) {
  slide.addTable(rows.map((r, i) => r.map(c => ({ text: String(c), options: { bold: i === 0, color: i === 0 ? C.white : C.ink, fill: { color: i === 0 ? C.deep : (i % 2 ? C.ice : C.white) } } }))),
    { fontFace: B, fontSize: 12, border: { type: 'solid', pt: 0.5, color: C.line }, ...o });
}

// 1 ── Title ───────────────────────────────────────────────
let s = pres.addSlide(); s.background = { color: C.deep };
s.addShape(pres.shapes.OVAL, { x: 9.6, y: -1.2, w: 5.2, h: 5.2, fill: { color: C.teal, transparency: 55 }, line: { color: C.teal, transparency: 100 } });
s.addShape(pres.shapes.OVAL, { x: 10.9, y: 3.9, w: 3.2, h: 3.2, fill: { color: C.mint, transparency: 80 }, line: { color: C.mint, transparency: 100 } });
text(s, 'PROYEK AKHIR · DATA MINING & SISTEM PENDUKUNG KEPUTUSAN', { x: 0.8, y: 1.3, w: 9, h: 0.4, fontSize: 14, color: C.mint, bold: true, charSpacing: 2 });
s.addText('SPK TOPSIS Kecemasan Siswa', { x: 0.8, y: 1.9, w: 9.8, h: 1.2, fontFace: H, fontSize: 48, bold: true, color: C.white, margin: 0, isTextBox: true });
text(s, 'Prediksi tingkat kecemasan dengan Random Forest dan prioritas serta rekomendasi penanganan dengan metode TOPSIS', { x: 0.8, y: 3.15, w: 8.8, h: 0.9, fontSize: 20, color: C.mint });
text(s, `${GROUP} — ` + MEMBERS.map(m => m[0]).join(' · '), { x: 0.8, y: 5.4, w: 10.5, h: 0.4, fontSize: 15, color: C.white });
text(s, 'Universitas Kristen Krida Wacana · 2026', { x: 0.8, y: 5.85, w: 10, h: 0.4, fontSize: 13, color: C.mint });
s.addNotes('Pembukaan (±30 detik). Perkenalkan tim dan judul: aplikasi yang menggabungkan Data Mining (Random Forest) untuk memprediksi tingkat kecemasan siswa dengan SPK TOPSIS untuk menentukan siapa yang ditangani lebih dulu dan bentuk penanganannya.');

// 2 ── Problem ─────────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Masalah: kecemasan siswa sering terlambat ditangani', 'Penjaringan masih bergantung pada observasi guru BK');
const probs = [
  ['Kapasitas terbatas', 'Jumlah guru BK jauh lebih sedikit dari jumlah siswa, sehingga penjaringan menyeluruh sulit dilakukan rutin.'],
  ['Reaktif', 'Penanganan baru dimulai setelah gejala jelas atau prestasi sudah turun.'],
  ['Subjektif', 'Siapa yang ditangani lebih dulu dan bentuk penanganannya dipilih tanpa dasar multikriteria yang dapat ditelusuri.'],
];
probs.forEach(([h, d], i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 2.0, 3.8, 3.6);
  badge(s, i + 1, x + 0.35, 2.35, 0.7, C.coral);
  text(s, h, { x: x + 0.35, y: 3.25, w: 3.2, h: 0.5, fontFace: H, fontSize: 22, bold: true, color: C.deep });
  text(s, d, { x: x + 0.35, y: 3.85, w: 3.1, h: 1.6, fontSize: 15, color: C.ink });
});
text(s, 'Padahal data kebiasaan belajar, tidur, aktivitas fisik, tekanan keluarga, dan kelelahan dapat dikumpulkan lewat kuesioner singkat.',
  { x: 0.6, y: 6.0, w: 12, h: 0.6, fontSize: 16, italic: true, color: C.teal });
footer(s, 2);
s.addNotes('Latar belakang (±1 menit). Tiga keterbatasan cara lama: kapasitas, reaktif, subjektif. Peluangnya: data kebiasaan siswa bisa dikumpulkan dengan kuesioner, lalu diolah.');

// 3 ── Solution ────────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Solusi: Data Mining + SPK dalam satu aplikasi web', 'Dari jawaban kuesioner menjadi prioritas dan penanganan yang dapat dijelaskan');
const flow = [['Kuesioner', '11 faktor gaya hidup & akademik'], ['Random Forest', 'prediksi skor kecemasan 0–10'], ['TOPSIS', 'nilai preferensi Ci = kedekatan ke siswa paling urgen'], ['Aturan label', '1 dari 5 penanganan + alasan']];
flow.forEach(([h, d], i) => {
  const x = 0.6 + i * 3.15;
  card(s, x, 2.1, 2.7, 2.0, i === 1 || i === 2 ? C.mint : C.ice);
  text(s, h, { x: x + 0.2, y: 2.3, w: 2.3, h: 0.5, fontFace: H, fontSize: 21, bold: true, color: C.deep, align: 'center' });
  text(s, d, { x: x + 0.2, y: 2.9, w: 2.3, h: 1.1, fontSize: 14, align: 'center', color: C.ink });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.75, y: 2.85, w: 0.35, h: 0.45, fill: { color: C.teal }, line: { color: C.teal } });
});
const alts = [['Konseling', 'Ci di 20% teratas'], ['Olahraga', 'aktivitas fisik rendah'], ['Belajar', 'jam belajar berlebih / nilai rendah'], ['Tidur', 'kurang tidur'], ['Chill/Healing', 'prioritas rendah, wellness']];
text(s, 'Lima label penanganan', { x: 0.6, y: 4.55, w: 6, h: 0.45, fontFace: H, fontSize: 20, bold: true, color: C.deep });
alts.forEach(([h, d], i) => {
  const x = 0.6 + i * 2.5;
  card(s, x, 5.1, 2.3, 1.45, i === 0 ? C.mint : C.ice);
  text(s, h, { x: x + 0.15, y: 5.25, w: 2.0, h: 0.45, fontSize: 17, bold: true, color: i === 0 ? C.coral : C.teal });
  text(s, d, { x: x + 0.15, y: 5.75, w: 2.0, h: 0.7, fontSize: 13, color: C.mute });
});
footer(s, 3);
s.addNotes('Solusi (±1 menit). Data Mining bekerja di tahap diagnosis (seberapa tinggi indikasi kecemasan). TOPSIS di tahap preskripsi: siapa lebih dulu (Ci), lalu aturan label menentukan bentuk penanganan. Pengguna utama: guru BK.');

// 4 ── Data ────────────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Data: pralatih publik, disesuaikan dengan data riil', 'Dua sumber dengan peran berbeda (CRISP-DM: Data Understanding)');
card(s, 0.6, 1.9, 5.9, 4.6);
text(s, 'Kaggle — Student Mental Health & Burnout', { x: 0.9, y: 2.1, w: 5.4, h: 0.5, fontFace: H, fontSize: 19, bold: true, color: C.deep });
s.addText('20.000', { x: 0.9, y: 2.7, w: 3, h: 0.9, fontFace: H, fontSize: 48, bold: true, color: C.teal, margin: 0, isTextBox: true });
text(s, 'baris (sampel 2% dari 1 juta), 20 kolom, tanpa nilai hilang', { x: 0.9, y: 3.6, w: 5.3, h: 0.5, fontSize: 14, color: C.mute });
bullets(s, ['11 fitur + target anxiety_score', 'Variabel hasil (mental_health_index, depression, dropout, risk_level) dibuang untuk mencegah label leakage', '10.000 baris sampel RF = populasi TOPSIS (sama dengan notebook)'], { x: 0.9, y: 4.2, w: 5.4, h: 2.2, fontSize: 14 });
card(s, 6.85, 1.9, 5.9, 4.6, C.mint);
text(s, 'Kuesioner Google Form — siswa SMA', { x: 7.15, y: 2.1, w: 5.4, h: 0.5, fontFace: H, fontSize: 19, bold: true, color: C.deep });
s.addText('±50', { x: 7.15, y: 2.7, w: 3, h: 0.9, fontFace: H, fontSize: 48, bold: true, color: C.teal, margin: 0, isTextBox: true });
text(s, 'pertanyaan: akademik, tidur, media sosial, keluarga, aktivitas fisik, kelelahan, pertemanan, psikologis, pola makan', { x: 7.15, y: 3.6, w: 5.3, h: 0.7, fontSize: 14, color: C.mute });
bullets(s, ['Data riil yang dikumpulkan · bersifat rahasia', '5 butir Psikologis membentuk target; tidak pernah menjadi fitur', 'Data pribadi (nama sekolah, tanggal lahir, dll.) dibuang otomatis', 'Jumlah respons: ⟦ISI⟧'], { x: 7.15, y: 4.35, w: 5.4, h: 2.1, fontSize: 14 });
footer(s, 4);
s.addNotes('Data (±1 menit). Kaggle besar dan lengkap untuk pralatih, tetapi populasinya mahasiswa. Kuesioner sesuai populasi SMA tetapi lebih kecil. Karena itu model dipralatih di Kaggle lalu dilatih ulang dengan data kuesioner. Sebutkan jumlah respons riil.');

// 5 ── Preparation ─────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Persiapan data: jawaban kuesioner → 11 fitur model', 'Rumus yang sama dipakai saat pelatihan dan di aplikasi');
const rows = [
  ['Jawaban kuesioner', 'Fitur model'],
  ['"1 jam 30 menit"', 'jam belajar / jam tidur = 1,5'],
  ['Tertekan ujian (Likert 1–5)', 'exam_pressure 1–10'],
  ['Tugas bersamaan, waktu kurang, tugas terlambat, belajar larut', 'stress_level 0–10'],
  ['Uang saku cukup (dibalik)', 'financial_stress 0–10'],
  ['Takut kecewakan ortu, tuntutan nilai', 'family_expectation 0–10'],
  ['Sulit bagi waktu, kelelahan, hilang minat', 'burnout_score 0–10'],
  ['5 butir Psikologis (konsentrasi dibalik)', 'TARGET anxiety_score 0–10'],
];
table(s, rows, { x: 0.6, y: 1.85, w: 7.6, colW: [4.3, 3.3], fontSize: 13, rowH: 0.52 });
const steps = ['Sampling 20.000 → 10.000 → 80/20 latih-uji', 'Pencocokan kolom kuesioner otomatis', 'Buang duplikat & data pribadi, validasi rentang', 'Imputasi median; CV 5-fold × 2 untuk data riil'];
steps.forEach((t, i) => { badge(s, i + 1, 8.7, 1.95 + i * 1.2, 0.55); text(s, t, { x: 9.45, y: 1.97 + i * 1.2, w: 3.3, h: 0.9, fontSize: 15 }); });
footer(s, 5);
s.addNotes('Data Preparation (±1 menit). Tekankan anti-leakage: butir Psikologis hanya membentuk target. Pipeline kuesioner otomatis: cukup taruh ekspor Google Form lalu jalankan skrip.');

// 6 ── Modeling ────────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Modeling: Random Forest Regressor', 'Target kontinu → regresi · 200 pohon, kedalaman 10, max_features √n');
const imp = [['Tingkat stres', 0.4268], ['Burnout', 0.3036], ['Tekanan finansial', 0.0630], ['Tekanan ujian', 0.0493], ['Ekspektasi keluarga', 0.0386], ['Jam belajar', 0.0327], ['Jam tidur', 0.0273], ['Aktivitas fisik', 0.0228], ['Nilai rapor', 0.0211], ['Usia', 0.0113], ['Gender', 0.0035]].reverse();
s.addChart(pres.charts.BAR, [{ name: 'Importance', labels: imp.map(x => x[0]), values: imp.map(x => x[1]) }], {
  x: 0.5, y: 1.75, w: 7.2, h: 5.1, barDir: 'bar', chartColors: [C.teal], showValue: true, dataLabelFormatCode: '0.000', dataLabelFontSize: 10,
  showTitle: true, title: 'Kepentingan fitur (Gini)', titleFontSize: 14, titleColor: C.deep, showLegend: false,
  catAxisLabelFontSize: 12, valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, catAxisLabelColor: C.ink });
card(s, 8.1, 1.9, 4.65, 4.85);
text(s, 'Mengapa Random Forest?', { x: 8.4, y: 2.1, w: 4.1, h: 0.5, fontFace: H, fontSize: 19, bold: true, color: C.deep });
bullets(s, ['Menangkap hubungan non-linear antarfaktor', 'Tahan outlier, tanpa normalisasi fitur', 'Feature importance untuk penjelasan', 'Mendukung warm start: pralatih Kaggle + pohon baru dari data riil', 'Stres & burnout = 73% kepentingan; gender hanya 0,35%'], { x: 8.4, y: 2.7, w: 4.1, h: 3.9, fontSize: 15 });
footer(s, 6);
s.addNotes('Modeling (±1 menit). Jelaskan parameter dan alasannya. Faktor dominan sejalan dengan korelasi. Gender hampir tidak berpengaruh, jadi risiko bias kecil.');

// 7 ── Evaluation ──────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Evaluasi model', 'Data uji 2.000 baris · validasi silang 5-fold');
const stats = [['0,767', 'MAE — rata-rata meleset ±0,77 poin (skala 0–10)'], ['0,614', 'R² — 61% variasi skor dijelaskan'], ['1,237', 'MAE baseline rata-rata (pembanding)']];
stats.forEach(([v, l], i) => {
  s.addText(v, { x: 0.6, y: 1.9 + i * 1.6, w: 3.2, h: 0.9, fontFace: H, fontSize: 48, bold: true, color: i === 2 ? C.mute : C.teal, margin: 0, isTextBox: true });
  text(s, l, { x: 0.6, y: 2.8 + i * 1.6, w: 3.8, h: 0.6, fontSize: 14, color: C.mute });
});
const algo = [['Baseline rata-rata', 1.2238], ['Decision Tree', 0.8814], ['Random Forest', 0.7790], ['Gradient Boosting', 0.7728], ['Regresi linear', 0.7684]];
s.addChart(pres.charts.BAR, [{ name: 'MAE CV', labels: algo.map(a => a[0]), values: algo.map(a => a[1]) }], {
  x: 4.6, y: 1.75, w: 8.1, h: 3.8, barDir: 'bar', chartColors: [C.teal], showValue: true, dataLabelFormatCode: '0.000', dataLabelFontSize: 11,
  showTitle: true, title: 'MAE validasi silang (lebih rendah lebih baik)', titleFontSize: 14, titleColor: C.deep, showLegend: false,
  valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, catAxisLabelFontSize: 12 });
card(s, 4.6, 5.7, 8.1, 1.15, C.mint);
text(s, 'RF setara regresi linear & gradient boosting (selisih ≤ 0,012) dan jauh lebih baik dari pohon tunggal & baseline. Pada data kuesioner riil: MAE ⟦ISI⟧ (strategi terpilih ⟦ISI⟧).', { x: 4.85, y: 5.82, w: 7.7, h: 0.95, fontSize: 14 });
footer(s, 7);
s.addNotes('Evaluasi (±1 menit). Jujur: regresi linear sedikit lebih akurat di Kaggle, karena data Kaggle cenderung linear. RF dipilih untuk data kuesioner yang ordinal dan untuk warm start. Sebutkan hasil pelatihan ulang pada data riil.');

// 8 ── TOPSIS method ───────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'SPK: metode TOPSIS', 'Alternatif = siswa · 8 kriteria · jarak ke siswa paling urgen (A+) dan paling tidak urgen (A−)');
card(s, 0.6, 1.85, 6.6, 5.0);
const tsteps = [
  ['Matriks keputusan', '10.000 siswa × 8 kriteria (prediksi kecemasan RF + 7 faktor)'],
  ['Normalisasi vektor', 'r = x / √Σx²'],
  ['Terbobot', 'v = w · r  (profil A: w = 1/8, sama dengan notebook)'],
  ['Solusi ideal', 'A+ = maks benefit, min cost · A− = sebaliknya'],
  ['Jarak Euclidean', 'D+ = √Σ(v − A+)² · D− = √Σ(v − A−)²'],
  ['Nilai preferensi', 'Ci = D− / (D+ + D−), 0–1; Ci tinggi = lebih urgen'],
];
tsteps.forEach(([h, d], i) => {
  badge(s, i + 1, 0.85, 2.05 + i * 0.78, 0.48);
  text(s, h, { x: 1.5, y: 2.02 + i * 0.78, w: 2.2, h: 0.5, fontSize: 15, bold: true, color: C.deep });
  text(s, d, { x: 3.6, y: 2.04 + i * 0.78, w: 3.5, h: 0.7, fontSize: 13 });
});
// geometric picture: A+ and A- with one student between them
const px = 7.7, py = 1.9;
card(s, px, py, 5.05, 3.55, C.ice);
s.addShape(pres.shapes.LINE, { x: px + 0.9, y: py + 1.35, w: 1.55, h: 0.8, line: { color: C.coral, width: 2, dashType: 'dash' } });
s.addShape(pres.shapes.LINE, { x: px + 2.45, y: py + 2.15, w: 1.75, h: 0.75, line: { color: C.teal, width: 2, dashType: 'dash' } });
s.addShape(pres.shapes.OVAL, { x: px + 0.55, y: py + 1.0, w: 0.7, h: 0.7, fill: { color: C.coral }, line: { color: C.coral } });
text(s, 'A+', { x: px + 0.55, y: py + 1.0, w: 0.7, h: 0.7, fontSize: 16, bold: true, color: C.white, align: 'center', valign: 'middle' });
s.addShape(pres.shapes.OVAL, { x: px + 3.9, y: py + 2.55, w: 0.7, h: 0.7, fill: { color: C.teal }, line: { color: C.teal } });
text(s, 'A−', { x: px + 3.9, y: py + 2.55, w: 0.7, h: 0.7, fontSize: 16, bold: true, color: C.white, align: 'center', valign: 'middle' });
s.addShape(pres.shapes.OVAL, { x: px + 2.3, y: py + 2.0, w: 0.32, h: 0.32, fill: { color: C.deep }, line: { color: C.deep } });
text(s, 'siswa', { x: px + 2.05, y: py + 2.35, w: 0.9, h: 0.3, fontSize: 12, color: C.deep, align: 'center' });
text(s, 'D+', { x: px + 1.6, y: py + 1.3, w: 0.6, h: 0.3, fontSize: 14, bold: true, color: C.coral });
text(s, 'D−', { x: px + 3.35, y: py + 2.2, w: 0.6, h: 0.3, fontSize: 14, bold: true, color: C.teal });
text(s, 'paling urgen', { x: px + 0.2, y: py + 0.45, w: 1.8, h: 0.4, fontSize: 12, color: C.mute });
text(s, 'paling tidak urgen', { x: px + 3.2, y: py + 3.25, w: 1.8, h: 0.3, fontSize: 12, color: C.mute });
card(s, px, 5.6, 5.05, 1.25, C.mint);
text(s, 'Populasi referensi: norma, A+/A− dan ambang disimpan dari 10.000 siswa notebook, sehingga satu siswa baru pun dapat dinilai dengan hasil identik notebook.', { x: px + 0.2, y: 5.7, w: 4.65, h: 1.1, fontSize: 13 });
footer(s, 8);
s.addNotes('TOPSIS (±1,5 menit). Alternatif TOPSIS adalah siswa. Benefit berarti makin tinggi makin urgen (mis. burnout); cost berarti makin rendah makin urgen (tidur, aktivitas fisik, nilai). Ci mendekati 1 artinya siswa mirip profil paling urgen. Aplikasi menyimpan populasi referensi agar satu siswa dapat dinilai dan tidak terjadi rank reversal.');

// 9 ── Worked example ──────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Contoh perhitungan: siswa STU01115 (profil A)', 'Ci = 0,361205 — sama dengan keluaran notebook Minggu 8, langkah 9');
table(s, [
  ['Kriteria', 'Jenis', 'x', 'v = w·x/√Σx²', 'A+', 'A−'],
  ['Jam belajar', 'benefit', '4,072', '0,000942', '0,003059', '0,000000'],
  ['Nilai rapor', 'cost', '73,538', '0,001290', '0,000848', '0,001629'],
  ['Prediksi kecemasan', 'benefit', '3,323', '0,001289', '0,002752', '0,000142'],
  ['Jam tidur', 'cost', '5,243', '0,000983', '0,000563', '0,001875'],
  ['Aktivitas fisik', 'cost', '3,267', '0,001216', '0,000000', '0,002605'],
  ['Tekanan finansial', 'benefit', '5,367', '0,001250', '0,002328', '0,000000'],
  ['Ekspektasi keluarga', 'benefit', '6,532', '0,001296', '0,001985', '0,000000'],
  ['Burnout', 'benefit', '1,545', '0,000783', '0,004993', '0,000000'],
], { x: 0.6, y: 1.8, w: 7.7, colW: [2.1, 1.0, 0.95, 1.35, 1.15, 1.15], rowH: 0.47 });
const res = [['D+', '0,005276'], ['D−', '0,002983'], ['Ci', '0,361']];
res.forEach(([k, v], i) => {
  card(s, 8.7 + i * 1.37, 1.8, 1.25, 1.35, i === 2 ? C.mint : C.ice);
  text(s, k, { x: 8.7 + i * 1.37, y: 1.9, w: 1.25, h: 0.4, fontSize: 15, bold: true, color: C.mute, align: 'center' });
  text(s, v, { x: 8.7 + i * 1.37, y: 2.35, w: 1.25, h: 0.6, fontSize: i === 2 ? 22 : 15, bold: true, color: C.teal, align: 'center', fontFace: H });
});
card(s, 8.7, 3.35, 4.05, 3.45);
text(s, 'Aturan label (berurutan)', { x: 8.95, y: 3.5, w: 3.6, h: 0.4, fontFace: H, fontSize: 16, bold: true, color: C.deep });
bullets(s, ['Ci 0,361 < ambang 0,458 → bukan Konseling', 'Olahraga 3,27 ≥ Q1 1,99 → bukan Olahraga', 'Belajar 4,07 ≤ Q3 6,34 & nilai 73,5 ≥ Q1 67,2 → bukan Belajar', 'Tidur 5,24 < Q1 5,48 → label TIDUR'], { x: 8.95, y: 3.95, w: 3.65, h: 2.8, fontSize: 13 });
footer(s, 9);
s.addNotes('Contoh (±1,25 menit). Tunjukkan satu baris: jam belajar r = 4,072/540,43, v = 0,125 × r. D+ besar terutama karena burnout siswa ini rendah, jauh dari A+. Ci 0,361 = persentil 48, jadi bukan prioritas utama; masalah spesifiknya kurang tidur. Sebagai pembanding, siswa paling urgen STU15428 mendapat Ci 0,853 dan label Konseling.');

// 10 ── Label rule & results ───────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Dari Ci ke penanganan: aturan label notebook', 'TOPSIS menentukan urutan prioritas dan kelompok Konseling; kuartil menentukan area lemah');
table(s, [
  ['Urutan', 'Syarat', 'Label'],
  ['1', 'Ci ≥ persentil 80 (20% teratas)', 'Konseling'],
  ['2', 'aktivitas fisik < Q1', 'Olahraga'],
  ['3', 'jam belajar > Q3 atau nilai < Q1', 'Belajar'],
  ['4', 'jam tidur < Q1', 'Tidur'],
  ['5', 'tidak ada syarat terpenuhi', 'Chill/Healing'],
], { x: 0.6, y: 1.85, w: 6.0, colW: [0.9, 3.4, 1.7], fontSize: 14, rowH: 0.55 });
card(s, 0.6, 5.35, 6.0, 1.5, C.mint);
text(s, 'Label = syarat pertama yang terpenuhi. Syarat lain yang juga terpenuhi tetap ditampilkan sebagai "area lain yang perlu perhatian".', { x: 0.85, y: 5.5, w: 5.5, h: 1.2, fontSize: 14 });
s.addChart(pres.charts.BAR, [{ name: 'Siswa', labels: LABELS, values: [2000, 1724, 2774, 814, 2688] }], {
  x: 6.9, y: 1.75, w: 5.9, h: 5.1, barDir: 'col', chartColors: [C.teal], showValue: true, dataLabelFontSize: 12, dataLabelFormatCode: '0',
  showTitle: true, title: 'Hasil pada 10.000 siswa (profil A = notebook)', titleFontSize: 14, titleColor: C.deep, showLegend: false,
  valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, catAxisLabelFontSize: 12 });
footer(s, 10);
s.addNotes('Aturan label (±1 menit). Angka sama persis dengan notebook: Belajar 2.774, Chill/Healing 2.688, Konseling 2.000, Olahraga 1.724, Tidur 814. Konseling selalu 20% karena memakai persentil Ci.');

// 11 ── Sensitivity & profiles ─────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Uji sensitivitas bobot & keadilan', 'Langkah 13 notebook: variasi bobot — apakah hasil stabil dan adil?');
const sens = [['99,1%', 'label tetap saat semua bobot diacak ±10% (100×)'], ['0,999', 'korelasi peringkat Spearman (±10%)'], ['≤ 0,9%', 'label berubah bila satu bobot digeser ±10%']];
sens.forEach(([v, l], i) => {
  card(s, 0.6 + i * 2.75, 1.85, 2.55, 2.1, i === 0 ? C.mint : C.ice);
  s.addText(v, { x: 0.75 + i * 2.75, y: 2.0, w: 2.3, h: 0.8, fontFace: H, fontSize: 36, bold: true, color: C.teal, align: 'center', margin: 0, isTextBox: true });
  text(s, l, { x: 0.8 + i * 2.75, y: 2.85, w: 2.2, h: 1.0, fontSize: 13, align: 'center', color: C.mute });
});
s.addChart(pres.charts.BAR, [
  { name: 'A · sama rata', labels: LABELS, values: [2000, 1724, 2774, 814, 2688] },
  { name: 'B · domain', labels: LABELS, values: [2000, 1874, 2734, 764, 2628] },
  { name: 'C · entropi', labels: LABELS, values: [2000, 1897, 2747, 743, 2613] },
], { x: 0.5, y: 4.1, w: 8.2, h: 2.85, barDir: 'col', barGrouping: 'clustered', chartColors: [C.teal, C.coral, '8FB8B0'], showLegend: true, legendPos: 'r', legendFontSize: 11,
  showTitle: true, title: 'Label pada 10.000 siswa per profil bobot', titleFontSize: 13, titleColor: C.deep,
  valGridLine: { color: 'E5E5E5', size: 0.5 }, catGridLine: { style: 'none' }, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10 });
card(s, 9.0, 1.85, 3.75, 5.0);
text(s, 'Antarprofil', { x: 9.3, y: 2.0, w: 3.2, h: 0.45, fontFace: H, fontSize: 18, bold: true, color: C.deep });
text(s, 'Spearman ρ ≥ 0,94 untuk pembobotan sama rata, pakar, dan entropi — urutan prioritas hampir sama.', { x: 9.3, y: 2.45, w: 3.25, h: 1.15, fontSize: 13 });
text(s, 'Keadilan gender', { x: 9.3, y: 3.75, w: 3.2, h: 0.45, fontFace: H, fontSize: 18, bold: true, color: C.deep });
text(s, 'MAE: Female 0,768 · Male 0,767 · Other 0,751. Porsi Konseling 19,5% · 20,7% · 18,3%. Gender bukan kriteria TOPSIS.', { x: 9.3, y: 4.2, w: 3.25, h: 1.6, fontSize: 13 });
text(s, 'Profil A tetap bawaan (sesuai notebook).', { x: 9.3, y: 6.05, w: 3.25, h: 0.6, fontSize: 13, bold: true, color: C.teal });
footer(s, 11);
s.addNotes('Sensitivitas (±1 menit). Notebook merencanakan langkah 13 tetapi belum mengerjakannya; aplikasi melengkapinya. Stabil karena hanya label Konseling yang bergantung pada bobot. Tiga cara pembobotan berbeda memberi urutan hampir sama. Tidak ada bias gender yang berarti.');

// 12 ── App demo ───────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Aplikasi: hasil yang dapat dijelaskan', 'Streamlit · bilingual ID/EN · 4 halaman · contoh "Risiko tinggi"');
const t1 = img(s, path.join(SCREENS, 'result_top.png'), 0.6, 1.7, 6.0, 4.1);
img(s, path.join(SCREENS, 'result_steps.png'), 6.85, 1.7, 5.9, 2.9);
const feats = [['Jejak aturan label', 'Ci, ambang, dan setiap syarat ditampilkan'], ['Langkah perhitungan', 'x, r, v, A±, D±, Ci per kriteria'], ['Sensitivitas per siswa', 'tabel ±10/±20% bobot'], ['Banyak siswa', 'unggah Google Form → peringkat Ci + label, unduh CSV']];
feats.forEach(([h, d], i) => {
  const y = 4.85 + Math.floor(i / 2) * 0.95, x = 6.85 + (i % 2) * 2.95;
  badge(s, i + 1, x, y, 0.42);
  text(s, h, { x: x + 0.52, y: y - 0.02, w: 2.4, h: 0.35, fontSize: 13, bold: true, color: C.deep });
  text(s, d, { x: x + 0.52, y: y + 0.32, w: 2.4, h: 0.55, fontSize: 11, color: C.mute });
});
text(s, 'Aturan pengaman: prediksi kecemasan di 10% teratas → konseling + rujukan', { x: 0.6, y: 1.8 + t1.h + 0.1, w: 6.0, h: 0.5, fontSize: 12, italic: true, color: C.coral });
footer(s, 12);
s.addNotes('Demo (±2 menit, langsung di aplikasi). 1) Beranda. 2) Rekomendasi → Risiko tinggi: kotak pengaman, Ci 0,809, label Konseling, tabel aturan label, alasan, grafik posisi, langkah perhitungan, tabel sensitivitas. 3) Ganti profil bobot A/B/C. 4) Banyak siswa → unggah ekspor Google Form. 5) Analisis: tab TOPSIS dan Sensitivitas. 6) Ganti bahasa.');

// 13 ── Architecture & retraining ──────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Arsitektur & pelatihan ulang dengan data riil', 'Pelatihan offline, aplikasi hanya melakukan inferensi');
const boxes = [
  [0.6, 2.0, 'Kaggle 20k', C.ice], [0.6, 3.5, 'Google Form (rahasia)', C.mint],
  [3.6, 2.75, 'scripts/train.py\nkaggle · real · compare · reference', C.ice], [6.6, 2.75, 'models/\nRF .joblib + referensi TOPSIS', C.mint],
  [9.6, 2.0, 'Streamlit Cloud\nBeranda · Rekomendasi', C.ice], [9.6, 3.5, 'Analisis · Tentang\n(ID/EN)', C.ice],
];
boxes.forEach(([x, y, t, f]) => { card(s, x, y, 2.6, 1.1, f); text(s, t, { x: x + 0.1, y: y + 0.15, w: 2.4, h: 0.85, fontSize: 13, bold: true, align: 'center', valign: 'middle', color: C.deep }); });
[[3.25, 2.45], [3.25, 3.75], [6.25, 3.2], [9.25, 3.2]].forEach(([x, y]) => s.addShape(pres.shapes.RIGHT_ARROW, { x, y, w: 0.3, h: 0.3, fill: { color: C.teal }, line: { color: C.teal } }));
card(s, 0.6, 5.0, 12.15, 1.8);
text(s, 'Tujuh strategi pelatihan ulang dibandingkan otomatis (CV 5-fold × 2): model Kaggle apa adanya · data riil saja · gabungan berbobot 1/10/50 · warm start +200/+600 pohon. MAE terendah dipakai; populasi referensi TOPSIS ikut beralih ke data riil bila respons ≥ 50. Data mentah tidak pernah di-commit.', { x: 0.9, y: 5.12, w: 11.6, h: 1.05, fontSize: 14 });
text(s, 'Strategi terpilih: ⟦ISI⟧ · 47 uji otomatis (pytest) memastikan hasil identik dengan notebook TOPSIS', { x: 0.9, y: 6.2, w: 11.6, h: 0.45, fontSize: 14, color: C.teal, bold: true });
footer(s, 13);
s.addNotes('Arsitektur (±45 detik). Pemisahan pelatihan dan inferensi. Pipeline data riil: taruh file ekspor, jalankan inspect_gform lalu train --stage real. Uji otomatis mengecek angka notebook (Ci, A+/A−, jumlah label) dan contoh hitung tangan.');

// 14 ── Ethics ─────────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white };
title(s, 'Etika, keadilan, dan privasi', 'Bidang sensitif: kesehatan mental siswa');
const eth = [['Bukan diagnosis', 'Penafian di setiap halaman; hasil adalah indikasi untuk guru BK'], ['Aturan pengaman', '10% prediksi kecemasan tertinggi selalu mendapat konseling + rujukan'], ['Privasi', 'Tidak ada penyimpanan; kolom pribadi dibuang; unduhan tanpa identitas; hanya agregat yang disimpan'], ['Keadilan', 'MAE & sebaran label dibandingkan per gender; kelompok < 5 orang disembunyikan']];
eth.forEach(([h, d], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.9 + Math.floor(i / 2) * 2.45;
  card(s, x, y, 5.95, 2.2, i === 1 ? C.mint : C.ice);
  badge(s, i + 1, x + 0.3, y + 0.3, 0.6, i === 1 ? C.coral : C.teal);
  text(s, h, { x: x + 1.15, y: y + 0.32, w: 4.5, h: 0.5, fontFace: H, fontSize: 20, bold: true, color: C.deep });
  text(s, d, { x: x + 1.15, y: y + 0.9, w: 4.55, h: 1.2, fontSize: 15 });
});
footer(s, 14);
s.addNotes('Etika (±30 detik). Sistem membantu, bukan menggantikan guru BK atau psikolog. Privasi dirancang sejak awal: data mentah tidak pernah masuk repositori.');

// 15 ── Conclusion ─────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.deep };
s.addText('Kesimpulan', { x: 0.8, y: 0.6, w: 11, h: 0.9, fontFace: H, fontSize: 40, bold: true, color: C.white, margin: 0, isTextBox: true });
const concl = ['Random Forest memprediksi kecemasan dengan MAE 0,77 dan R² 0,61; faktor dominan: stres & burnout', 'TOPSIS mengurutkan siswa menurut kedekatan ke profil paling urgen; hasil stabil (99,1% label tetap) dan identik dengan notebook', 'Setiap label dapat ditelusuri: langkah perhitungan, aturan label, dan uji sensitivitas; aplikasi siap dilatih ulang dengan data riil'];
concl.forEach((t, i) => { badge(s, i + 1, 0.8, 1.8 + i * 1.05, 0.6, C.teal); text(s, t, { x: 1.65, y: 1.85 + i * 1.05, w: 10.8, h: 0.9, fontSize: 18, color: C.white }); });
text(s, 'Pengembangan lanjutan', { x: 0.8, y: 5.1, w: 6, h: 0.5, fontFace: H, fontSize: 20, bold: true, color: C.mint });
text(s, 'Validasi aturan label & bobot oleh guru BK/psikolog (mis. AHP) · segmentasi siswa (clustering) · pengumpulan data berkala', { x: 0.8, y: 5.6, w: 11.5, h: 0.8, fontSize: 16, color: C.mint });
text(s, 'Terima kasih · ⟦ISI: URL aplikasi⟧', { x: 0.8, y: 6.6, w: 11, h: 0.5, fontSize: 16, bold: true, color: C.white });
s.addNotes('Penutup (±30 detik). Ringkas tiga poin utama, sebutkan pengembangan lanjutan, tampilkan URL aplikasi, buka sesi tanya jawab.');

fs.mkdirSync(path.dirname(OUT), { recursive: true });
pres.writeFile({ fileName: OUT }).then(f => console.log('->', f));
