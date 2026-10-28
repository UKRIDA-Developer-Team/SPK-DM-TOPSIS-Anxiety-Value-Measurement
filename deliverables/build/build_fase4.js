// Weekly deck, Minggu 4 (CRISP-DM Fase 4 — Modeling), told as a timeline of weeks 1-4.
// -> deliverables/ppt/Fase4-Modeling-Minggu1-4.pptx
// Charts in ppt/fase4/nb/ are the executed outputs of code/EskulSPK2026_Week8_TOPSIS_fix.ipynb.
const path = require('path');
const fs = require('fs');
const pptxgen = require('pptxgenjs');
const { kit } = require('./ppt_kit');
const { GROUP, MEMBERS } = require('./team');

const ROOT = path.resolve(__dirname, '..');
const NB = path.join(ROOT, 'ppt', 'fase4', 'nb');
const OUT = path.join(ROOT, 'ppt', 'Fase4-Modeling-Minggu1-4.pptx');

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.author = GROUP;
pres.title = 'CRISP-DM Fase 4 — Modeling (Minggu 1–4)';
const { C, H, B, W, title, badge, card, text, bullets, img, footer, table, code } = kit(pres, `${GROUP} · SPK TOPSIS Kecemasan Siswa · Fase 4 — Modeling`);

const WEEKS = [
  ['Minggu 1', 'Business Understanding', 'masalah, tujuan, kriteria'],
  ['Minggu 2', 'Data Understanding', 'sumber & eksplorasi data'],
  ['Minggu 3', 'Data Preparation', 'sampling, encoding, split'],
  ['Minggu 4', 'Modeling', 'Random Forest + TOPSIS'],
];

// Progress strip: weeks before `current` are done, `current` is highlighted, the rest are upcoming.
function timeline(slide, current, y = 6.25, dark = false) {
  const x0 = 0.6, step = 3.05;
  slide.addShape(pres.shapes.LINE, { x: x0 + 0.3, y: y + 0.3, w: step * 3, h: 0, line: { color: dark ? C.mint : C.line, width: 2 } });
  WEEKS.forEach(([wk, phase], i) => {
    const done = i + 1 < current, now = i + 1 === current;
    const fill = now ? C.coral : done ? C.teal : (dark ? '3D6E79' : C.grey);
    badge(slide, done ? '✓' : i + 1, x0 + i * step, y, 0.6, fill);
    text(slide, `${wk} · ${phase}`, { x: x0 + i * step + 0.7, y: y + 0.12, w: 2.3, h: 0.4, fontSize: 12, bold: now,
      color: dark ? (now ? C.white : C.mint) : (now ? C.coral : C.ink) });
  });
}

function divider(n, phase, subtitle, added, notes) {
  const s = pres.addSlide(); s.background = { color: C.deep };
  s.addShape(pres.shapes.OVAL, { x: 10.2, y: -1.4, w: 4.6, h: 4.6, fill: { color: C.teal, transparency: 55 }, line: { color: C.teal, transparency: 100 } });
  text(s, `MINGGU ${n} · CRISP-DM FASE ${n}`, { x: 0.8, y: 0.9, w: 9, h: 0.4, fontSize: 14, bold: true, color: C.mint, charSpacing: 2 });
  s.addText(phase, { x: 0.8, y: 1.4, w: 10, h: 1.0, fontFace: H, fontSize: 44, bold: true, color: C.white, margin: 0, isTextBox: true });
  text(s, subtitle, { x: 0.8, y: 2.45, w: 10.5, h: 0.6, fontSize: 18, color: C.mint });
  text(s, n === 4 ? 'Yang dikerjakan minggu ini' : 'Yang ditambahkan minggu ini', { x: 0.8, y: 3.35, w: 8, h: 0.4, fontSize: 15, bold: true, color: C.white });
  added.forEach((t, i) => {
    badge(s, i + 1, 0.8, 3.85 + i * 0.55, 0.42, C.teal);
    text(s, t, { x: 1.4, y: 3.88 + i * 0.55, w: 11, h: 0.45, fontSize: 15, color: C.white });
  });
  timeline(s, n, 6.35, true);
  s.addNotes(notes);
  return s;
}

let n = 0;
const next = () => ++n;

// 1 ── Title ───────────────────────────────────────────────
let s = pres.addSlide(); s.background = { color: C.deep }; next();
s.addShape(pres.shapes.OVAL, { x: 9.6, y: -1.2, w: 5.2, h: 5.2, fill: { color: C.teal, transparency: 55 }, line: { color: C.teal, transparency: 100 } });
s.addShape(pres.shapes.OVAL, { x: 10.9, y: 3.9, w: 3.2, h: 3.2, fill: { color: C.mint, transparency: 80 }, line: { color: C.mint, transparency: 100 } });
text(s, 'CRISP-DM · FASE 4 DARI 6 · MINGGU 4', { x: 0.8, y: 1.2, w: 9, h: 0.4, fontSize: 14, bold: true, color: C.mint, charSpacing: 2 });
s.addText('Modeling', { x: 0.8, y: 1.75, w: 9.5, h: 1.1, fontFace: H, fontSize: 54, bold: true, color: C.white, margin: 0, isTextBox: true });
text(s, 'Rekap progres Minggu 1–4: dari pemahaman masalah sampai model Random Forest dan TOPSIS', { x: 0.8, y: 2.95, w: 8.8, h: 0.9, fontSize: 20, color: C.mint });
text(s, 'SPK TOPSIS Kecemasan Siswa', { x: 0.8, y: 3.95, w: 8, h: 0.4, fontSize: 16, bold: true, color: C.white });
text(s, `${GROUP} — ` + MEMBERS.map(m => m[0]).join(' · '), { x: 0.8, y: 5.5, w: 10.5, h: 0.4, fontSize: 15, color: C.white });
text(s, 'Universitas Kristen Krida Wacana · 2026', { x: 0.8, y: 5.95, w: 10, h: 0.4, fontSize: 13, color: C.mint });
s.addNotes('Pembukaan (±30 detik). Minggu ini fokusnya Fase 4 Modeling. Presentasi disusun sebagai timeline: tiap minggu menambah satu fase CRISP-DM, jadi Minggu 1–3 dibahas singkat sebagai dasar, lalu Minggu 4 dibahas lengkap.');

// 2 ── Timeline overview ───────────────────────────────────
s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Perjalanan proyek sejauh ini', 'Setiap minggu menambah satu fase CRISP-DM di atas fase sebelumnya');
const outputs = [
  ['Rumusan masalah, tujuan bisnis & data mining', '8 kriteria + 5 label penanganan', 'Kriteria keberhasilan'],
  ['Dataset Kaggle 20.000 × 20', 'Kuesioner Google Form ±50 butir', 'Statistik & korelasi awal'],
  ['Sampling 10.000 → latih 8.000 / uji 2.000', 'Label encoding gender', 'Pemetaan kuesioner → 11 fitur'],
  ['Random Forest: MAE 0,767 · R² 0,614', 'TOPSIS: Ci + aturan label', 'Contoh perhitungan & bukti kode'],
];
WEEKS.forEach(([wk, phase], i) => {
  const x = 0.6 + i * 3.1, now = i === 3;
  card(s, x, 1.9, 2.9, 3.7, now ? C.mint : C.ice);
  badge(s, i + 1, x + 0.25, 2.1, 0.6, now ? C.coral : C.teal);
  text(s, wk, { x: x + 1.0, y: 2.12, w: 1.8, h: 0.3, fontSize: 13, bold: true, color: now ? C.coral : C.mute });
  text(s, phase, { x: x + 1.0, y: 2.4, w: 1.85, h: 0.4, fontSize: 15, bold: true, color: C.deep });
  bullets(s, outputs[i], { x: x + 0.25, y: 3.05, w: 2.5, h: 2.4, fontSize: 13 });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.92, y: 3.6, w: 0.18, h: 0.35, fill: { color: C.teal }, line: { color: C.teal } });
});
text(s, 'Berikutnya: Fase 5 Evaluation (uji sensitivitas, data riil) → Fase 6 Deployment (aplikasi Streamlit)', { x: 0.6, y: 5.85, w: 12, h: 0.4, fontSize: 14, italic: true, color: C.teal });
footer(s, n);
s.addNotes('Peta presentasi (±45 detik). Empat kolom = empat minggu. Kolom Minggu 4 berwarna berbeda karena itu fokus minggu ini.');

// ═════════════ MINGGU 1 ═════════════
divider(1, 'Business Understanding', 'Apa masalahnya, untuk siapa, dan kapan solusi dianggap berhasil?',
  ['Rumusan masalah: penjaringan kecemasan siswa yang terbatas, reaktif, dan subjektif', 'Tujuan bisnis dan tujuan data mining', '8 kriteria keputusan dan 5 label penanganan'],
  'Minggu 1 (±20 detik). Fondasi proyek: masalah, tujuan, kriteria.'); next();

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 1 · Masalah dan tujuan', 'Kecemasan siswa sering tidak terdeteksi sampai prestasi turun');
const probs = [['Kapasitas terbatas', 'Guru BK jauh lebih sedikit dari siswa'], ['Reaktif', 'Penanganan dimulai setelah gejala jelas'], ['Subjektif', 'Prioritas & penanganan tanpa dasar multikriteria']];
probs.forEach(([h, d], i) => {
  card(s, 0.6, 1.85 + i * 1.2, 4.6, 1.05);
  badge(s, i + 1, 0.8, 2.05 + i * 1.2, 0.6, C.coral);
  text(s, h, { x: 1.6, y: 1.97 + i * 1.2, w: 3.5, h: 0.4, fontSize: 16, bold: true, color: C.deep });
  text(s, d, { x: 1.6, y: 2.37 + i * 1.2, w: 3.5, h: 0.45, fontSize: 13, color: C.mute });
});
table(s, [
  ['Kode', 'Tujuan data mining', 'Teknik'],
  ['DM-1', 'Memprediksi skor kecemasan (0–10) dari faktor gaya hidup & akademik', 'Regresi Random Forest'],
  ['DM-2', 'Mengidentifikasi faktor paling berpengaruh', 'Feature importance & korelasi'],
  ['DM-3', 'Prediksi kecemasan menjadi kriteria SPK', 'Integrasi RF → TOPSIS'],
  ['DM-4', 'Menyesuaikan model dengan siswa SMA', 'Pelatihan ulang dengan kuesioner'],
], { x: 5.6, y: 1.85, w: 7.15, colW: [0.8, 4.1, 2.25], fontSize: 12, rowH: 0.5 });
card(s, 5.6, 4.75, 7.15, 1.6, C.mint);
text(s, 'Tujuan bisnis', { x: 5.85, y: 4.85, w: 6.7, h: 0.35, fontSize: 15, bold: true, color: C.deep });
text(s, '1) deteksi dini tanpa menanyakan gejala langsung · 2) menyusun prioritas siswa yang ditangani lebih dulu · 3) merekomendasikan penanganan beserta alasannya', { x: 5.85, y: 5.25, w: 6.7, h: 1.0, fontSize: 13 });
text(s, 'Bukti: PPT-Doc_CRISP-DM/fase1-business-understanding.md', { x: 0.6, y: 6.55, w: 12, h: 0.35, fontFace: 'Consolas', fontSize: 11, color: C.teal });
footer(s, n);
s.addNotes('Minggu 1 (±45 detik). Tiga keterbatasan cara lama, lalu empat tujuan data mining. DM-3 adalah titik temu Data Mining dan SPK.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 1 · Kriteria dan label penanganan', '8 kriteria TOPSIS (sesuai notebook langkah 3) dan 5 label');
table(s, [
  ['Kriteria', 'Jenis', 'Makna "lebih urgen"'],
  ['Jam belajar per hari', 'benefit', 'makin panjang'],
  ['Nilai rata-rata rapor', 'cost', 'makin rendah'],
  ['Prediksi kecemasan (RF)', 'benefit', 'makin tinggi'],
  ['Jam tidur', 'cost', 'makin sedikit'],
  ['Hari olahraga per minggu', 'cost', 'makin jarang'],
  ['Tekanan finansial', 'benefit', 'makin tinggi'],
  ['Ekspektasi keluarga', 'benefit', 'makin tinggi'],
  ['Skor burnout', 'benefit', 'makin tinggi'],
], { x: 0.6, y: 1.8, w: 6.4, colW: [2.9, 1.3, 2.2], fontSize: 13, rowH: 0.48 });
const labels = [['Konseling', 'Ci di 20% teratas'], ['Olahraga', 'aktivitas fisik rendah'], ['Belajar', 'jam belajar berlebih / nilai rendah'], ['Tidur', 'kurang tidur'], ['Chill/Healing', 'prioritas rendah, wellness']];
labels.forEach(([h, d], i) => {
  card(s, 7.4, 1.8 + i * 0.95, 5.35, 0.82, i === 0 ? C.mint : C.ice);
  text(s, h, { x: 7.65, y: 1.92 + i * 0.95, w: 2.0, h: 0.5, fontSize: 16, bold: true, color: i === 0 ? C.coral : C.teal });
  text(s, d, { x: 9.7, y: 1.95 + i * 0.95, w: 2.95, h: 0.55, fontSize: 13, color: C.mute });
});
text(s, 'Target keberhasilan: MAE < baseline · R² ≥ 0,60 · faktor dominan masuk akal · ≥ 90% label stabil saat bobot ±10%', { x: 0.6, y: 6.25, w: 12.1, h: 0.5, fontSize: 13, italic: true, color: C.teal });
footer(s, n);
s.addNotes('Minggu 1 (±45 detik). Benefit = makin tinggi makin urgen, cost = makin rendah makin urgen. Lima label nanti ditentukan di Minggu 4 lewat Ci TOPSIS dan aturan kuartil.');

// ═════════════ MINGGU 2 ═════════════
divider(2, 'Data Understanding', 'Data apa yang dipakai, seperti apa bentuknya, dan apakah layak?',
  ['Dataset Kaggle Student Mental Health & Burnout: 1 juta baris → sampel 20.000', 'Rancangan kuesioner Google Form untuk siswa SMA (±50 butir)', 'Statistik deskriptif, cek nilai hilang, dan korelasi awal'],
  'Minggu 2 (±20 detik). Di atas rumusan Minggu 1, kita memahami datanya.'); next();

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 2 · Sumber data', 'Kaggle untuk pralatih, kuesioner riil untuk menyesuaikan dengan siswa SMA');
card(s, 0.6, 1.8, 6.0, 4.95);
text(s, 'Kaggle — Student Mental Health & Burnout', { x: 0.85, y: 1.95, w: 5.6, h: 0.45, fontFace: H, fontSize: 18, bold: true, color: C.deep });
s.addText('20.000 × 20', { x: 0.85, y: 2.45, w: 5.5, h: 0.8, fontFace: H, fontSize: 40, bold: true, color: C.teal, margin: 0, isTextBox: true });
text(s, 'sampel 2% (random_state=42) dari 1.000.000 baris · usia 17–29 · tanpa nilai hilang & duplikat', { x: 0.85, y: 3.25, w: 5.5, h: 0.6, fontSize: 13, color: C.mute });
table(s, [
  ['Peran kolom', 'Kolom'],
  ['Fitur (11)', 'age, gender, study_hours, academic_performance, exam_pressure, stress_level, sleep_hours, physical_activity, financial_stress, family_expectation, burnout_score'],
  ['Target', 'anxiety_score (0–10)'],
  ['Dibuang: hasil/leakage', 'depression_score, mental_health_index, risk_level, dropout_risk'],
  ['Tidak dipakai', 'academic_year, social_support, screen_time, internet_usage'],
], { x: 0.85, y: 3.95, w: 5.5, colW: [1.55, 3.95], fontSize: 10.5 });
card(s, 6.9, 1.8, 5.85, 4.95, C.mint);
text(s, 'Kuesioner Google Form — siswa SMA', { x: 7.15, y: 1.95, w: 5.4, h: 0.45, fontFace: H, fontSize: 18, bold: true, color: C.deep });
s.addText('±50 butir', { x: 7.15, y: 2.45, w: 5, h: 0.8, fontFace: H, fontSize: 40, bold: true, color: C.teal, margin: 0, isTextBox: true });
bullets(s, ['Domain: kebiasaan belajar, tidur, media sosial, tekanan keluarga, aktivitas fisik, kelelahan, pertemanan, pola makan',
  '5 butir Psikologis (P01–P05) membentuk target kecemasan, tidak pernah menjadi fitur',
  'Data pribadi (tanggal lahir, nama sekolah, nama teman) dibuang segera',
  'Jumlah respons: ⟦ISI⟧ · bersifat rahasia, tidak masuk repositori'], { x: 7.15, y: 3.35, w: 5.4, h: 3.3, fontSize: 13 });
footer(s, n);
s.addNotes('Minggu 2 (±1 menit). Kaggle besar tapi populasinya mahasiswa; kuesioner sesuai SMA tapi lebih kecil. Empat kolom hasil dibuang karena turunan langsung dari kondisi mental (label leakage).');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 2 · Eksplorasi data', 'Distribusi 8 kriteria dan korelasi dengan skor kecemasan');
img(s, path.join(NB, 'criteria_hist.png'), 0.6, 1.75, 7.6);
text(s, 'Keluaran notebook (Viz 2): histogram 8 kriteria pada 10.000 siswa', { x: 0.6, y: 5.2, w: 7.6, h: 0.3, fontSize: 11, italic: true, color: C.mute });
const corr = [['Tingkat stres', 0.761], ['Burnout', 0.674], ['Tekanan finansial', 0.360], ['Tekanan ujian', 0.351], ['Jam belajar', 0.272], ['Ekspektasi keluarga', 0.260], ['Nilai rapor', 0.056], ['Aktivitas fisik', -0.122], ['Jam tidur', -0.205]].reverse();
s.addChart(pres.charts.BAR, [{ name: 'r', labels: corr.map(c => c[0]), values: corr.map(c => c[1]) }], {
  x: 8.4, y: 1.65, w: 4.4, h: 3.9, barDir: 'bar', chartColors: [C.teal], showValue: true, dataLabelFormatCode: '0.00', dataLabelFontSize: 9,
  showTitle: true, title: 'Korelasi dengan anxiety_score', titleFontSize: 12, titleColor: C.deep, showLegend: false,
  valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, catAxisLabelFontSize: 10, catAxisLabelPos: 'low' });
card(s, 0.6, 5.65, 12.15, 1.15, C.mint);
text(s, 'Temuan awal: stres dan burnout paling berkaitan dengan kecemasan; tidur dan aktivitas fisik berkorelasi negatif (kurang tidur/olahraga → lebih cemas). Rata-rata anxiety_score 3,01 (SD 1,52, rentang 0–9,1); gender seimbang (Female 9.632 · Male 9.561 · Other 807).', { x: 0.85, y: 5.75, w: 11.7, h: 1.0, fontSize: 13 });
footer(s, n);
s.addNotes('Minggu 2 (±1 menit). Korelasi Pearson dari 20.000 baris. Arah korelasi sesuai jenis kriteria yang ditetapkan di Minggu 1: cost (tidur, olahraga) negatif.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 2 · Bukti: pengambilan & pemeriksaan data', 'Potongan kode asli dari notebook kelompok (Google Colab)');
code(s, 'code/EskulSPK2026_Week8_TOPSIS_fix.ipynb · "Download Dataset & Prep"', [
  'path = kagglehub.dataset_download(',
  '    "sharmajicoder/student-mental-health-and-burnout")',
  'path += "/student_mental_health_burnout_1M.csv"',
  'file = pd.read_csv(path)            # 1.000.000 × 20',
  '',
  '# Sample 2% (20k) of the data randomly',
  'train_df = file.sample(frac=0.02, random_state=42)',
  'print(train_df.isnull().sum())      # semua 0',
  "train_df.to_csv('/content/gdrive/MyDrive/EskulSPK2026/dataset.csv')",
], 0.6, 1.8, 7.0, 3.9, 12);
card(s, 7.9, 1.8, 4.85, 4.95, C.mint);
text(s, 'Di mana buktinya', { x: 8.15, y: 1.95, w: 4.4, h: 0.4, fontFace: H, fontSize: 17, bold: true, color: C.deep });
bullets(s, ['Notebook Minggu 5–8 di folder code/ (sel 3–16), lengkap dengan output yang sudah dijalankan',
  'app/data/dataset.csv: sampel 20.000 baris hasil langkah ini',
  'app/spk/data.py: download_sample() dan load_dataset(), versi skrip dari sel notebook',
  'PPT-Doc_CRISP-DM/fase2-data-understanding.md: kamus data lengkap'], { x: 8.15, y: 2.45, w: 4.45, h: 4.2, fontSize: 13 });
text(s, 'Ulangi: python scripts/train.py --stage kaggle (unduh, sampel 2%, simpan dataset.csv)', { x: 0.6, y: 5.95, w: 7.0, h: 0.6, fontFace: 'Consolas', fontSize: 11, color: C.teal });
footer(s, n);
s.addNotes('Bukti Minggu 2 (±30 detik). Tunjukkan bahwa sampel 20.000 baris dibuat dengan random_state tetap sehingga dapat direproduksi.');

// ═════════════ MINGGU 3 ═════════════
divider(3, 'Data Preparation', 'Menyiapkan data agar siap dimodelkan dan bebas kebocoran label',
  ['Sampling 20.000 → 10.000 baris, lalu pembagian latih 80% / uji 20%', 'Label encoding gender (Female=0, Male=1, Other=2)', 'Pemetaan jawaban kuesioner → 11 fitur dengan skala Kaggle'],
  'Minggu 3 (±20 detik). Di atas data yang sudah dipahami, kita menyiapkannya untuk model.'); next();

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 3 · Langkah persiapan data', 'Kaggle: siap pakai · Kuesioner: diubah ke skala yang sama dengan Kaggle');
const prep = [['Sampling', '20.000 → 10.000 baris (frac 0,5, random_state 42)'], ['Encoding', 'gender: Female 0 · Male 1 · Other 2 (LabelEncoder)'], ['Split', '80% latih (8.000) · 20% uji (2.000)'], ['Cek nilai hilang', 'tidak ada; disiapkan imputasi median'], ['Anti-leakage', 'butir P01–P05 hanya membentuk target']];
prep.forEach(([h, d], i) => {
  badge(s, i + 1, 0.6, 1.9 + i * 0.95, 0.55);
  text(s, h, { x: 1.3, y: 1.88 + i * 0.95, w: 4.6, h: 0.35, fontSize: 15, bold: true, color: C.deep });
  text(s, d, { x: 1.3, y: 2.22 + i * 0.95, w: 4.6, h: 0.5, fontSize: 13, color: C.mute });
});
table(s, [
  ['Jawaban kuesioner', 'Fitur model'],
  ['"1 jam 30 menit"', 'jam belajar / tidur = 1,5'],
  ['Tertekan ujian (Likert 1–5)', 'exam_pressure 1–10'],
  ['Tugas bersamaan, waktu kurang, tugas terlambat, belajar larut', 'stress_level 0–10'],
  ['Uang saku cukup (dibalik)', 'financial_stress 0–10'],
  ['Takut kecewakan ortu, tuntutan nilai', 'family_expectation 0–10'],
  ['Sulit bagi waktu, kelelahan, hilang minat', 'burnout_score 0–10'],
  ['5 butir Psikologis (konsentrasi dibalik)', 'TARGET anxiety_score 0–10'],
], { x: 6.2, y: 1.85, w: 6.55, colW: [3.9, 2.65], fontSize: 12, rowH: 0.55 });
footer(s, n);
s.addNotes('Minggu 3 (±1 menit). Tekankan anti-leakage: P01–P05 membentuk target, jadi tidak boleh ikut menjadi fitur. Rumus pemetaan yang sama dipakai saat pelatihan ulang dan di aplikasi.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 3 · Bukti: kode persiapan data', 'Notebook kelompok (sel "Konversi Kategori ke Numerik" dan "Preparation")');
code(s, 'Notebook · Label Encoding (Minggu 3) & sampling', [
  'le_gender = LabelEncoder()',
  'file["gender_encoded"] = le_gender.fit_transform(file["gender"])',
  '',
  '# Sample 50% (10k) of the data randomly',
  'rf_df = file.sample(frac=0.5, random_state=42)',
  '',
  "target = 'anxiety_score'",
  "features = ['age', 'gender', 'study_hours_per_day', ... 11 fitur]",
  'X = df_ml[features].copy(); y = df_ml[target]',
  "X['gender'] = le_gender.fit_transform(X['gender'])",
  'X_train, X_test, y_train, y_test = train_test_split(',
  '    X, y, test_size=0.2, random_state=42)   # (8000, 11) (2000, 11)',
], 0.6, 1.8, 7.0, 4.55, 11.5);
card(s, 7.9, 1.8, 4.85, 4.95, C.mint);
text(s, 'Skrip pemrosesan data', { x: 8.15, y: 1.95, w: 4.4, h: 0.4, fontFace: H, fontSize: 17, bold: true, color: C.deep });
bullets(s, ['app/spk/data.py: encode_gender(), validate_values() (cek rentang & tipe)',
  'app/spk/gform.py + gform_mapping.json: ekspor Google Form → 11 fitur + target, buang data pribadi',
  'app/scripts/inspect_gform.py: cek pemetaan kolom sebelum dilatih',
  'app/spk/model.py: split() sama persis dengan notebook',
  'app/tests/test_gform.py: uji setiap opsi jawaban kuesioner'], { x: 8.15, y: 2.45, w: 4.45, h: 4.25, fontSize: 12.5 });
footer(s, n);
s.addNotes('Bukti Minggu 3 (±30 detik). Kode notebook dipindahkan ke skrip agar bisa dipakai ulang untuk data kuesioner riil.');

// ═════════════ MINGGU 4 ═════════════
divider(4, 'Modeling', 'Membangun model prediksi (Data Mining) dan model keputusan (SPK)',
  ['M1 Random Forest Regressor memprediksi anxiety_score', 'M2 Faktor dominan (feature importance) & perbandingan algoritma', 'M3 Rencana pelatihan ulang dengan data kuesioner riil', 'M4 TOPSIS: nilai preferensi Ci dan aturan label penanganan'],
  'Minggu 4 (±20 detik). Ini fokus minggu ini; empat modul dibahas satu per satu.'); next();

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 4 · Gambaran modeling', 'Prediksi RF menjadi salah satu kriteria TOPSIS: titik temu Data Mining dan SPK');
const mods = [['M1', 'Random Forest', '11 fitur → anxiety_score'], ['M2', 'Faktor dominan', 'feature importance'], ['M3', 'Pelatihan ulang', 'Kaggle → data riil (7 strategi)'], ['M4', 'TOPSIS', 'Ci + label penanganan']];
mods.forEach(([k, h, d], i) => {
  const x = 0.6 + i * 3.15;
  card(s, x, 1.9, 2.75, 2.1, i === 0 || i === 3 ? C.mint : C.ice);
  text(s, k, { x: x + 0.2, y: 2.05, w: 2.3, h: 0.4, fontSize: 14, bold: true, color: C.coral });
  text(s, h, { x: x + 0.2, y: 2.45, w: 2.4, h: 0.5, fontFace: H, fontSize: 20, bold: true, color: C.deep });
  text(s, d, { x: x + 0.2, y: 3.05, w: 2.4, h: 0.8, fontSize: 13, color: C.mute });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.8, y: 2.8, w: 0.3, h: 0.35, fill: { color: C.teal }, line: { color: C.teal } });
});
card(s, 0.6, 4.35, 12.15, 2.4);
text(s, 'Alur', { x: 0.85, y: 4.5, w: 3, h: 0.4, fontFace: H, fontSize: 17, bold: true, color: C.deep });
text(s, 'jawaban siswa → 11 fitur → Random Forest → prediksi kecemasan (rf_anxiety_score) → 8 kriteria TOPSIS → Ci (kedekatan ke siswa paling urgen) → peringkat prioritas → aturan label → 1 dari 5 penanganan', { x: 0.85, y: 4.95, w: 11.7, h: 0.8, fontSize: 15 });
text(s, 'Mengapa digabung? Prediksi RF memberi angka kecemasan tanpa menanyakan gejala langsung; TOPSIS menggabungkannya dengan 7 faktor lain agar urutan prioritas tidak bergantung pada satu angka saja.', { x: 0.85, y: 5.8, w: 11.7, h: 0.85, fontSize: 13, color: C.mute });
footer(s, n);
s.addNotes('Minggu 4 (±45 detik). Empat modul. M1 dan M4 adalah inti minggu ini; M3 menunggu data kuesioner riil terkumpul.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 4 · M1 Random Forest Regressor', 'Target kontinu → regresi · dilatih pada 8.000 baris, diuji pada 2.000 baris');
table(s, [
  ['Parameter', 'Nilai', 'Alasan'],
  ['n_estimators', '200', 'prediksi stabil'],
  ['max_depth', '10', 'mencegah menghafal data latih'],
  ['min_samples_leaf', '2', 'daun minimal 2 sampel'],
  ['max_features', 'sqrt', '±3 fitur per pemisahan, pohon beragam'],
  ['random_state', '42', 'dapat direproduksi'],
], { x: 0.6, y: 1.8, w: 6.1, colW: [1.9, 0.9, 3.3], fontSize: 12.5, rowH: 0.45 });
const met = [['0,7668', 'MAE'], ['0,9546', 'RMSE'], ['0,6136', 'R²'], ['1,2370', 'MAE baseline']];
met.forEach(([v, l], i) => {
  card(s, 0.6 + i * 1.55, 4.75, 1.42, 1.35, i === 3 ? C.ice : C.mint);
  text(s, v, { x: 0.6 + i * 1.55, y: 4.9, w: 1.42, h: 0.55, fontFace: H, fontSize: 22, bold: true, color: i === 3 ? C.mute : C.teal, align: 'center' });
  text(s, l, { x: 0.6 + i * 1.55, y: 5.5, w: 1.42, h: 0.4, fontSize: 12, color: C.mute, align: 'center' });
});
text(s, 'Rata-rata meleset ±0,77 poin pada skala 0–10; model menjelaskan 61% variasi skor.', { x: 0.6, y: 6.25, w: 6.1, h: 0.5, fontSize: 13, color: C.ink });
img(s, path.join(NB, 'rf_actual_vs_pred.png'), 7.2, 1.7, 5.0, 4.75);
text(s, 'Keluaran notebook: aktual vs prediksi (data uji)', { x: 7.2, y: 6.5, w: 5.5, h: 0.3, fontSize: 11, italic: true, color: C.mute });
footer(s, n);
s.addNotes('M1 (±1,5 menit). Jelaskan parameter dan metrik. Angka MAE 0,7668 / R² 0,6136 adalah output notebook dan direproduksi persis oleh uji otomatis aplikasi.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 4 · M2 Faktor dominan & perbandingan algoritma', 'Apakah Random Forest pilihan yang tepat?');
img(s, path.join(NB, 'rf_importance.png'), 0.6, 1.75, 6.3);
text(s, 'Keluaran notebook: feature importance (Gini)', { x: 0.6, y: 5.75, w: 6.3, h: 0.3, fontSize: 11, italic: true, color: C.mute });
table(s, [
  ['Algoritma', 'MAE CV', 'R² uji'],
  ['Baseline rata-rata', '1,224', '−0,002'],
  ['Decision Tree', '0,881', '0,496'],
  ['Random Forest (dipakai)', '0,779', '0,614'],
  ['Gradient Boosting', '0,773', '0,616'],
  ['Regresi linear', '0,768', '0,625'],
], { x: 7.2, y: 1.8, w: 5.55, colW: [2.75, 1.4, 1.4], fontSize: 12.5, rowH: 0.45 });
card(s, 7.2, 4.65, 5.55, 2.1, C.mint);
text(s, 'Stres (0,43) dan burnout (0,30) = 73% kepentingan; gender hanya 0,35%. RF setara regresi linear & gradient boosting (selisih ≤ 0,012) dan dipertahankan karena data kuesioner ordinal/non-linear dan mendukung warm start untuk M3.', { x: 7.4, y: 4.78, w: 5.15, h: 1.9, fontSize: 13 });
footer(s, n);
s.addNotes('M2 (±1 menit). Jujur: regresi linear sedikit lebih akurat pada Kaggle karena datanya cenderung linear. Perbandingan dijalankan dengan scripts/train.py --stage compare (validasi silang 5-fold).');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 4 · M3 Rencana pelatihan ulang dengan data riil', 'Model dipralatih di Kaggle (mahasiswa), lalu disesuaikan ke siswa SMA');
table(s, [
  ['Kode', 'Strategi', 'Penjelasan'],
  ['S0', 'Kaggle saja', 'model M1 tanpa pelatihan ulang (pembanding)'],
  ['S1', 'Data riil saja', 'RF baru hanya dari kuesioner'],
  ['S2 (w = 1/10/50)', 'Gabungan berbobot', '8.000 baris Kaggle + data riil berbobot w'],
  ['S3 (+200/+600)', 'Warm start', '200 pohon Kaggle + pohon baru dari data riil'],
], { x: 0.6, y: 1.8, w: 7.6, colW: [1.7, 2.0, 3.9], fontSize: 13, rowH: 0.55 });
card(s, 8.5, 1.8, 4.25, 3.05, C.mint);
text(s, 'Cara memilih', { x: 8.75, y: 1.95, w: 3.8, h: 0.4, fontFace: H, fontSize: 17, bold: true, color: C.deep });
text(s, 'Validasi silang 5-fold × 2 pada 80% data riil; MAE terendah dipakai, lalu dicek pada 20% holdout.', { x: 8.75, y: 2.45, w: 3.85, h: 2.2, fontSize: 13 });
card(s, 0.6, 5.0, 12.15, 1.75);
text(s, 'Status: pipeline siap dan sudah diuji dengan data sintetis. Hasil menunggu data kuesioner riil (⟦ISI: jumlah respons, strategi terpilih, MAE⟧).', { x: 0.85, y: 5.15, w: 11.7, h: 0.7, fontSize: 14 });
text(s, 'python scripts/train.py --stage real --gform data/private/gform_raw.csv', { x: 0.85, y: 5.95, w: 11.7, h: 0.4, fontFace: 'Consolas', fontSize: 12, color: C.teal });
footer(s, n);
s.addNotes('M3 (±45 detik). Belum ada angka karena data riil masih dikumpulkan; tunjukkan bahwa langkahnya sudah siap dan otomatis.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 4 · M4 TOPSIS (notebook langkah 3–10)', 'Alternatif = siswa · bobot sama 1/8 · populasi = 10.000 siswa sampel RF');
const steps = [
  ['Matriks keputusan', '10.000 × 8 kriteria'],
  ['Normalisasi vektor', 'r = x / √Σx²'],
  ['Terbobot', 'v = w · r, w = 0,125'],
  ['Solusi ideal', 'A+ = maks benefit / min cost; A− sebaliknya'],
  ['Jarak', 'D+ = √Σ(v − A+)², D− = √Σ(v − A−)²'],
  ['Nilai preferensi', 'Ci = D− / (D+ + D−); Ci tinggi = lebih urgen'],
  ['Ranking & label', 'Ci 20% teratas → Konseling; lalu aturan kuartil'],
];
steps.forEach(([h, d], i) => {
  badge(s, i + 1, 0.6, 1.85 + i * 0.68, 0.48);
  text(s, h, { x: 1.25, y: 1.88 + i * 0.68, w: 2.3, h: 0.45, fontSize: 14, bold: true, color: C.deep });
  text(s, d, { x: 3.55, y: 1.9 + i * 0.68, w: 3.6, h: 0.5, fontSize: 13 });
});
table(s, [
  ['Urutan', 'Syarat', 'Label'],
  ['1', 'Ci ≥ persentil 80', 'Konseling'],
  ['2', 'aktivitas fisik < Q1', 'Olahraga'],
  ['3', 'jam belajar > Q3 atau nilai < Q1', 'Belajar'],
  ['4', 'jam tidur < Q1', 'Tidur'],
  ['5', 'tidak ada syarat', 'Chill/Healing'],
], { x: 7.5, y: 1.85, w: 5.25, colW: [0.85, 2.85, 1.55], fontSize: 12.5, rowH: 0.5 });
card(s, 7.5, 5.15, 5.25, 1.6, C.mint);
text(s, 'A+ = profil siswa paling urgen, A− = paling tidak urgen. Label = syarat pertama yang terpenuhi.', { x: 7.7, y: 5.28, w: 4.85, h: 1.4, fontSize: 13 });
footer(s, n);
s.addNotes('M4 (±1,5 menit). TOPSIS menentukan urutan prioritas dan kelompok Konseling (20% Ci teratas). Label lain memakai kuartil sehingga menyasar masalah yang paling menonjol.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 4 · Hasil TOPSIS pada 10.000 siswa', 'Keluaran notebook Minggu 8 (langkah 9–11)');
img(s, path.join(NB, 'topsis_ci_dist.png'), 0.6, 1.75, 5.9);
img(s, path.join(NB, 'topsis_labels.png'), 6.85, 1.75, 5.9);
const stat = [['0,853', 'Ci tertinggi (siswa 15427)'], ['0,458', 'ambang Konseling (persentil 80)'], ['2.000', 'Konseling (20%)']];
stat.forEach(([v, l], i) => {
  card(s, 0.6 + i * 2.05, 5.85, 1.9, 0.95, C.mint);
  text(s, v, { x: 0.6 + i * 2.05, y: 5.88, w: 1.9, h: 0.45, fontFace: H, fontSize: 20, bold: true, color: C.teal, align: 'center' });
  text(s, l, { x: 0.65 + i * 2.05, y: 6.35, w: 1.8, h: 0.4, fontSize: 10, color: C.mute, align: 'center' });
});
text(s, 'Belajar 2.774 · Chill/Healing 2.688 · Konseling 2.000 · Olahraga 1.724 · Tidur 814', { x: 6.85, y: 6.0, w: 5.9, h: 0.6, fontSize: 13, bold: true, color: C.deep });
footer(s, n);
s.addNotes('Hasil (±1 menit). Sebaran Ci condong ke kanan: sebagian besar siswa Ci 0,25–0,45; hanya sedikit yang sangat urgen. Jumlah label persis seperti output notebook.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Minggu 4 · Contoh perhitungan: siswa STU01115', 'Baris indeks 1114 di notebook · Ci = 0,361205 (sama dengan output langkah 9)');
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
[['D+', '0,005276'], ['D−', '0,002983'], ['Ci', '0,361']].forEach(([k, v], i) => {
  card(s, 8.7 + i * 1.37, 1.8, 1.25, 1.35, i === 2 ? C.mint : C.ice);
  text(s, k, { x: 8.7 + i * 1.37, y: 1.9, w: 1.25, h: 0.4, fontSize: 15, bold: true, color: C.mute, align: 'center' });
  text(s, v, { x: 8.7 + i * 1.37, y: 2.35, w: 1.25, h: 0.6, fontSize: i === 2 ? 22 : 15, bold: true, color: C.teal, align: 'center', fontFace: H });
});
card(s, 8.7, 3.35, 4.05, 3.45);
text(s, 'Aturan label', { x: 8.95, y: 3.5, w: 3.6, h: 0.4, fontFace: H, fontSize: 16, bold: true, color: C.deep });
bullets(s, ['Ci 0,361 < 0,458 → bukan Konseling', 'Olahraga 3,27 ≥ Q1 1,99 → bukan Olahraga', 'Belajar 4,07 ≤ Q3 6,34 & nilai 73,5 ≥ Q1 67,2 → bukan Belajar', 'Tidur 5,24 < Q1 5,48 → label TIDUR'], { x: 8.95, y: 3.95, w: 3.65, h: 2.8, fontSize: 13 });
footer(s, n);
s.addNotes('Contoh (±1 menit). Satu baris: r = 4,072 / 540,43 = 0,007535; v = 0,125 × r = 0,000942. D+ besar terutama karena burnout siswa ini rendah. Ci di persentil 48 → bukan prioritas utama; masalah spesifiknya kurang tidur.');

s = pres.addSlide(); s.background = { color: C.white }; next();
title(s, 'Bukti pengerjaan Minggu 1–4', 'Di mana setiap hasil bisa diperiksa dan dijalankan ulang');
table(s, [
  ['Minggu', 'Notebook Week8 (code/)', 'Skrip & berkas di app/', 'Dokumen'],
  ['1 · Business Understanding', '—', 'spk/config.py (kriteria, jenis, bobot)', 'fase1-business-understanding.md'],
  ['2 · Data Understanding', 'sel 3–16: unduh Kaggle, sampel 2%, info, cek missing', 'spk/data.py · data/dataset.csv', 'fase2-data-understanding.md'],
  ['3 · Data Preparation', 'sel 17–31: label encoding, sampel 50%, fitur/target, split 80/20', 'spk/data.py · spk/gform.py + gform_mapping.json · scripts/inspect_gform.py', 'fase3-data-preparation.md'],
  ['4 · Modeling', 'sel 32–35: RF + metrik + importance; sel 36–73: TOPSIS langkah 1–12', 'spk/model.py · spk/topsis.py · spk/retrain.py · scripts/train.py · models/*.joblib', 'fase4-modeling.md'],
], { x: 0.6, y: 1.75, w: 12.15, colW: [2.2, 3.7, 3.85, 2.4], fontSize: 11.5, rowH: 0.75 });
card(s, 0.6, 5.65, 7.2, 1.15, C.mint);
text(s, 'Uji otomatis: app/tests/test_topsis.py memastikan kode menghasilkan angka yang sama dengan output notebook (MAE 0,7668, Ci 0,852575, jumlah label).', { x: 0.8, y: 5.75, w: 6.85, h: 1.0, fontSize: 12.5 });
code(s, 'Jalankan ulang (dari folder app/)', ['python scripts/train.py --stage kaggle', 'python scripts/train.py --stage compare', 'python -m pytest -q'], 8.05, 5.65, 4.7, 1.15, 10.5);
footer(s, n);
s.addNotes('Bukti (±45 detik). Notebook Colab berisi output yang sudah dijalankan; skrip di app/ adalah versi rapi dari sel notebook. Riwayat commit Git menunjukkan siapa mengerjakan apa.');

s = pres.addSlide(); s.background = { color: C.deep }; next();
s.addText('Ringkasan & langkah berikutnya', { x: 0.8, y: 0.6, w: 11, h: 0.9, fontFace: H, fontSize: 36, bold: true, color: C.white, margin: 0, isTextBox: true });
const done = ['Minggu 1–3: masalah, kriteria, data Kaggle 20.000 baris, dan data siap model (8.000 latih / 2.000 uji)', 'Minggu 4: Random Forest MAE 0,767 · R² 0,614; stres & burnout faktor dominan', 'Minggu 4: TOPSIS menghasilkan Ci, peringkat, dan 5 label; contoh perhitungan cocok dengan notebook'];
done.forEach((t, i) => { badge(s, '✓', 0.8, 1.8 + i * 0.95, 0.55, C.teal); text(s, t, { x: 1.6, y: 1.85 + i * 0.95, w: 11, h: 0.8, fontSize: 17, color: C.white }); });
text(s, 'Berikutnya', { x: 0.8, y: 4.75, w: 6, h: 0.5, fontFace: H, fontSize: 20, bold: true, color: C.mint });
text(s, 'Fase 5 Evaluation: uji sensitivitas bobot (notebook langkah 13), pelatihan ulang dengan data kuesioner riil, cek keadilan per gender · Fase 6 Deployment: aplikasi Streamlit', { x: 0.8, y: 5.25, w: 11.5, h: 0.9, fontSize: 16, color: C.mint });
timeline(s, 5, 6.35, true);
s.addNotes('Penutup (±30 detik). Ringkas yang sudah selesai dan sebutkan rencana Fase 5–6. Buka tanya jawab.');

fs.mkdirSync(path.dirname(OUT), { recursive: true });
pres.writeFile({ fileName: OUT }).then(f => console.log('->', f));
