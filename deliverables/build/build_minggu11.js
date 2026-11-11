// Weekly deck, 11 November 2026: progress this week (questionnaire live, Fase 5 evaluation on branch `mike`)
// plus a review of Business Understanding and Data Understanding.
// -> deliverables/ppt/Minggu-11-11-Progres-BU-DU.pptx
// Numbers come from branch `mike` (47a7f46): models/model_comparison.json, PPT-Doc_CRISP-DM/fase1, fase2, fase5.
// ⟦ISI⟧ marks values the team fills in by hand (questionnaire target, responses so far, closing date).
const path = require('path');
const pptxgen = require('pptxgenjs');
const { kit } = require('./ppt_kit');
const { GROUP, MEMBERS } = require('./team');

const ROOT = path.resolve(__dirname, '..');
const SHOTS = path.join(ROOT, 'ppt', 'minggu-11-11');
const OUT = path.join(ROOT, 'ppt', 'Minggu-11-11-Progres-BU-DU.pptx');

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.author = GROUP;
pres.title = 'Progres Minggu Ini & Peninjauan Ulang BU/DU';
const { C, H, W, title, badge, card, text, bullets, img, footer, table } = kit(pres, `${GROUP} · SPK TOPSIS Kecemasan Siswa · 11 November 2026`);
const FILL = '⟦ISI⟧';

const chartBase = () => ({
  catAxisLabelColor: C.ink, valAxisLabelColor: C.mute, catAxisLabelFontFace: 'Calibri', valAxisLabelFontFace: 'Calibri',
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, dataLabelFontFace: 'Calibri', dataLabelFontSize: 12, dataLabelColor: C.ink,
  valGridLine: { color: 'E3ECEA', size: 0.75 }, catGridLine: { style: 'none' }, showLegend: false,
  titleFontFace: 'Calibri', titleFontSize: 14, titleColor: C.deep, showTitle: true,
});

let n = 0;
const content = () => { const s = pres.addSlide(); s.background = { color: C.white }; n++; return s; };
const circle = (s, x, y, d, color, tr) => s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color, transparency: tr }, line: { color, transparency: 100 } });
const stat = (s, value, label, x, y, w, color = C.deep, size = 40) => {
  text(s, value, { x, y, w, h: 0.75, fontFace: H, fontSize: size, bold: true, color, valign: 'bottom' });
  text(s, label, { x, y: y + 0.8, w, h: 0.6, fontSize: 13, color: C.mute });
};
const chip = (s, label, x, y, ok) => {
  const fill = ok === true ? C.teal : ok === false ? C.coral : C.grey;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.75, h: 0.34, rectRadius: 0.17, fill: { color: fill }, line: { color: fill } });
  text(s, label, { x, y, w: 1.75, h: 0.34, fontSize: 11, bold: true, color: C.white, align: 'center', valign: 'middle' });
};

// 1 ── Title ───────────────────────────────────────────────
let s = pres.addSlide(); s.background = { color: C.deep }; n++;
circle(s, 9.6, -1.2, 5.2, C.teal, 55);
circle(s, 10.9, 3.9, 3.2, C.mint, 80);
text(s, 'LAPORAN MINGGUAN · 11 NOVEMBER 2026', { x: 0.8, y: 1.2, w: 9, h: 0.4, fontSize: 14, bold: true, color: C.mint, charSpacing: 2 });
s.addText('Progres minggu ini & kembali ke dasar', { x: 0.8, y: 1.75, w: 9.5, h: 1.6, fontFace: H, fontSize: 46, bold: true, color: C.white, margin: 0, isTextBox: true, valign: 'top' });
text(s, 'Kuesioner mulai disebar, evaluasi model diperluas, lalu meninjau ulang Business Understanding dan Data Understanding', { x: 0.8, y: 3.45, w: 8.8, h: 0.9, fontSize: 19, color: C.mint });
text(s, 'SPK TOPSIS Kecemasan Siswa', { x: 0.8, y: 4.45, w: 8, h: 0.4, fontSize: 16, bold: true, color: C.white });
text(s, `${GROUP}: ` + MEMBERS.map(m => m[0]).join(' · '), { x: 0.8, y: 5.5, w: 10.5, h: 0.4, fontSize: 15, color: C.white });
text(s, 'Universitas Kristen Krida Wacana · 2026', { x: 0.8, y: 5.95, w: 10, h: 0.4, fontSize: 13, color: C.mint });
s.addNotes('Pembukaan (±30 detik). Dua bagian: (1) apa yang kami kerjakan minggu ini, (2) kembali ke dasar: memastikan pemahaman masalah (BU) dan data (DU) sudah benar sebelum data riil masuk.');

// 2 ── This week at a glance ───────────────────────────────
s = content();
title(s, 'Ringkasan minggu ini', 'Data riil mulai dikumpulkan; semua yang dibutuhkan untuk mengolahnya sudah siap');
const week = [
  ['Kuesioner disetujui & disebar', 'Pengumpulan jawaban siswa SMA sedang berjalan', true],
  ['Perbandingan 5 algoritma', 'RF, regresi linear, gradient boosting, decision tree, baseline'],
  ['Uji stabilitas bobot', '99,1% label tetap saat bobot diubah acak ±10%'],
  ['Pemeriksaan keadilan gender', 'Selisih MAE antar gender hanya 0,034'],
  ['Siap untuk data riil', 'Cek kualitas kuesioner + 7 strategi latih ulang'],
  ['Dokumen & aplikasi sinkron', 'CRISP-DM fase 1–6, Laporan Teknis DM · 63/63 tes lulus'],
];
week.forEach(([h, d, hot], i) => {
  const x = 0.6 + (i % 3) * 4.1, y = 1.9 + Math.floor(i / 3) * 2.2;
  card(s, x, y, 3.9, 1.95, hot ? C.mint : C.ice);
  badge(s, i + 1, x + 0.25, y + 0.25, 0.55, hot ? C.coral : C.teal);
  text(s, h, { x: x + 0.95, y: y + 0.25, w: 2.8, h: 0.6, fontSize: 16, bold: true, color: hot ? C.coral : C.deep, valign: 'middle' });
  text(s, d, { x: x + 0.25, y: y + 1.0, w: 3.45, h: 0.8, fontSize: 14, color: C.ink });
});
text(s, 'Poin 2–6: commit 47a7f46 di branch mike (11/11)', { x: 0.6, y: 6.45, w: 12, h: 0.35, fontSize: 12, italic: true, color: C.mute });
footer(s, n);
s.addNotes('Ringkasan (±1 menit). Kabar utama: kuesioner sudah disetujui dan sudah mulai disebar ke siswa. Survei belum ditutup, jadi belum ada hasil data riil. Lima poin lainnya adalah persiapan agar data riil langsung bisa diolah begitu survei ditutup.');

// 3 ── Data collection started ─────────────────────────────
s = content();
title(s, 'Pengumpulan data riil dimulai', 'Hambatan izin kuesioner sudah selesai; jawaban siswa mulai masuk');
const stages = [['Disusun', 'kuesioner ±50 butir'], ['Disetujui', 'izin keluar minggu ini'], ['Disebar', 'sekolah, media sosial, teman'], ['Ditutup', 'menunggu target'], ['Diolah', 'cek kualitas → latih ulang']];
const sx = 0.9, sstep = 2.55;
s.addShape(pres.shapes.LINE, { x: sx + 0.3, y: 2.35, w: sstep * 4, h: 0, line: { color: C.line, width: 2.5 } });
stages.forEach(([h, d], i) => {
  const done = i < 2, now = i === 2;
  badge(s, done ? '✓' : i + 1, sx + i * sstep, 2.05, 0.6, now ? C.coral : done ? C.teal : C.grey);
  text(s, h, { x: sx + i * sstep - 0.5, y: 2.8, w: 1.6, h: 0.35, fontSize: 15, bold: true, color: now ? C.coral : done ? C.deep : C.mute, align: 'center' });
  text(s, d, { x: sx + i * sstep - 0.6, y: 3.15, w: 1.8, h: 0.6, fontSize: 12, color: C.mute, align: 'center' });
});
text(s, 'kita di sini', { x: sx + 2 * sstep - 0.5, y: 1.62, w: 1.6, h: 0.3, fontSize: 12, bold: true, italic: true, color: C.coral, align: 'center' });
[[FILL, 'respons masuk sejauh ini'], [FILL, 'target jumlah respons'], [FILL, 'rencana survei ditutup']].forEach(([v, l], i) => {
  card(s, 0.6 + i * 2.75, 4.2, 2.55, 2.0);
  stat(s, v, l, 0.85 + i * 2.75, 4.35, 2.1, C.coral, 34);
});
card(s, 8.95, 4.2, 3.8, 2.0, C.mint);
text(s, 'Privasi jawaban', { x: 9.2, y: 4.35, w: 3.4, h: 0.35, fontSize: 15, bold: true, color: C.deep });
bullets(s, ['Nama, sekolah, tanggal lahir dibuang saat impor', 'Ekspor mentah tidak masuk repositori', 'Hanya angka turunan yang disimpan'], { x: 9.2, y: 4.8, w: 3.4, h: 1.35, fontSize: 13 });
footer(s, n);
s.addNotes('Pengumpulan data (±1,5 menit). Sebutkan angka respons saat ini, target, dan tanggal tutup (isi kotak ⟦ISI⟧ sebelum presentasi; bila belum pasti, katakan "pengumpulan masih berjalan"). Tekankan privasi: data pribadi dibuang otomatis oleh spk/data/questionnaire.py.');

// 4 ── 5 algorithms ────────────────────────────────────────
s = content();
title(s, 'Perbandingan 5 algoritma', 'MAE pada 4.000 data uji Kaggle: makin pendek makin baik');
const algos = [['Baseline rata-rata', 1.217], ['Decision Tree', 0.8212], ['Random Forest (dipakai)', 0.7657], ['Regresi linear', 0.7600], ['Gradient Boosting', 0.7598]];
s.addChart(pres.charts.BAR, [{ name: 'MAE uji', labels: algos.map(a => a[0]), values: algos.map(a => a[1]) }], {
  x: 0.5, y: 1.75, w: 7.2, h: 4.9, barDir: 'bar', ...chartBase(), title: 'MAE (poin kecemasan, skala 0–10)',
  chartColors: [C.grey, C.teal, C.coral, C.teal, C.teal], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.000',
  valAxisMinVal: 0, valAxisMaxVal: 1.4, valAxisLabelFormatCode: '0.0', catAxisOrientation: 'maxMin', barGapWidthPct: 60,
});
card(s, 8.1, 1.85, 4.65, 1.55, C.mint);
stat(s, '0,006', 'selisih MAE RF dengan yang terbaik (±0,8%): praktis setara', 8.35, 1.85, 4.2, C.deep, 36);
text(s, 'Kenapa tetap Random Forest', { x: 8.1, y: 3.7, w: 4.65, h: 0.4, fontSize: 16, bold: true, color: C.deep });
bullets(s, [
  'Semua model kuat (R² ≈ 0,60) jauh di atas baseline (MAE 1,217)',
  'RF menangkap hubungan non-linear tanpa asumsi, penting untuk data riil yang belum tentu linear',
  'Feature importance RF dipakai untuk menjelaskan faktor dominan',
  'Perbandingan diulang setelah data riil masuk',
], { x: 8.1, y: 4.15, w: 4.65, h: 2.5, fontSize: 14 });
footer(s, n);
s.addNotes('Perbandingan algoritma (±1,5 menit). Jujur: regresi linear dan gradient boosting sedikit lebih baik di data Kaggle, tetapi selisihnya 0,006 MAE, tidak berarti secara praktis. Data Kaggle sintetis dan cenderung linear; data riil siswa belum tentu begitu. Sumber: models/model_comparison.json (scripts/train_model.py --stage compare).');

// 5 ── Stable and fair ─────────────────────────────────────
s = content();
title(s, 'Stabil terhadap bobot, adil antar gender', 'Diuji pada 20.000 data referensi (stabilitas) dan 4.000 data uji (keadilan)');
text(s, 'Bobot diubah acak 100×', { x: 0.6, y: 1.8, w: 5.8, h: 0.4, fontSize: 16, bold: true, color: C.deep });
[['99,1%', 'label saran tetap saat bobot ±10%', C.deep], ['98,3%', 'label saran tetap saat bobot ±20%', C.deep], ['97,8%', 'kelompok Konseling tetap (±10%)', C.teal], ['≤ 0,9%', 'label berubah bila satu bobot digeser ±10%', C.teal]].forEach(([v, l, c], i) => {
  const x = 0.6 + (i % 2) * 2.95, y = 2.3 + Math.floor(i / 2) * 1.95;
  card(s, x, y, 2.75, 1.75);
  stat(s, v, l, x + 0.2, y + 0.1, 2.4, c, 34);
});
text(s, 'Target S1: ≥ 90% label tetap. Tercapai.', { x: 0.6, y: 6.25, w: 5.8, h: 0.35, fontSize: 13, italic: true, color: C.teal });
s.addChart(pres.charts.BAR, [{ name: 'MAE', labels: ['Female (n 1.901)', 'Male (n 1.896)', 'Other (n 203)'], values: [0.783, 0.749, 0.758] }], {
  x: 6.85, y: 1.75, w: 5.9, h: 3.6, barDir: 'col', ...chartBase(), title: 'MAE prediksi kecemasan per gender',
  chartColors: [C.teal], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.000',
  valAxisMinVal: 0, valAxisMaxVal: 1, valAxisLabelFormatCode: '0.0', barGapWidthPct: 80,
});
card(s, 6.95, 5.5, 5.8, 1.15, C.mint);
text(s, 'Selisih MAE maks. 0,034. Sebaran saran juga hampir sama: Konseling 19,3–20,2%, rujukan 8,6–10,2% per gender. Kelompok < 5 siswa disembunyikan.', { x: 7.15, y: 5.6, w: 5.4, h: 0.95, fontSize: 13 });
footer(s, n);
s.addNotes('Stabilitas & keadilan (±1,5 menit). Bobot sama rata adalah asumsi; uji ini menunjukkan hasil hampir tidak berubah bila bobot digeser, jadi pilihan bobot tidak menentukan hasil secara berlebihan. Keadilan: model tidak lebih buruk untuk satu gender. Sumber: PPT-Doc_CRISP-DM/fase5-evaluation.md §3.2 dan §4.');

// 6 ── Ranking matches measured anxiety ────────────────────
s = content();
title(s, 'Peringkat TOPSIS sejalan dengan kecemasan terukur', 'Apakah siswa yang diprioritaskan memang yang lebih cemas? (2.000 data uji)');
card(s, 0.6, 1.85, 2.9, 2.0); stat(s, '0,71', 'korelasi Spearman skor TOPSIS vs kecemasan terukur', 0.8, 1.95, 2.5, C.deep, 44);
card(s, 3.7, 1.85, 2.9, 2.0); stat(s, '61%', 'siswa 20% paling cemas tertangkap di 20% teratas (acak: 20%)', 3.9, 1.95, 2.5, C.coral, 44);
text(s, 'Bobot berbasis data: ρ 0,74 · tertangkap 59%. Selisih kecil, jadi bawaan tetap sama rata.', { x: 0.6, y: 4.05, w: 6.0, h: 0.7, fontSize: 13, italic: true, color: C.teal });
card(s, 0.6, 4.9, 6.0, 1.75, C.mint);
text(s, 'Catatan C2 (nilai rapor)', { x: 0.85, y: 5.0, w: 5.5, h: 0.35, fontSize: 15, bold: true, color: C.deep });
text(s, 'Hubungannya dengan kecemasan lemah (ρ +0,05). Arah cost tetap dipakai karena saran Belajar bergantung padanya; akan dicek ulang pada data SMA.', { x: 0.85, y: 5.4, w: 5.5, h: 1.15, fontSize: 13 });
table(s, [
  ['Kriteria', 'Arah', 'ρ', 'Hasil'],
  ['C1 Jam belajar', 'benefit', '+0,24', 'sesuai'],
  ['C2 Nilai rapor', 'cost', '+0,05', 'lemah'],
  ['C3 Prediksi kecemasan', 'benefit', '+0,76', 'sesuai'],
  ['C4 Jam tidur', 'cost', '−0,21', 'sesuai'],
  ['C5 Hari olahraga', 'cost', '−0,10', 'sesuai'],
  ['C6 Tekanan finansial', 'benefit', '+0,35', 'sesuai'],
  ['C7 Ekspektasi keluarga', 'benefit', '+0,24', 'sesuai'],
  ['C8 Kelelahan', 'benefit', '+0,68', 'sesuai'],
], { x: 7.0, y: 1.85, w: 5.75, colW: [2.55, 1.1, 0.9, 1.2], fontSize: 13, rowH: 0.53 });
footer(s, n);
s.addNotes('Validasi (±1,5 menit). TOPSIS tidak pernah melihat skor kecemasan asli, tetapi urutannya berkorelasi 0,71 dengan kecemasan terukur, dan 61% siswa paling cemas masuk 20% teratas, tiga kali lipat dari pemilihan acak. Tabel kanan: 7 dari 8 kriteria arahnya sesuai data. Sumber: fase5-evaluation.md §3.1.');

// 7 ── Ready for real data ─────────────────────────────────
s = content();
title(s, 'Siap mengolah data riil', 'Begitu survei ditutup, alurnya sudah tersedia dan teruji');
const flow = [
  ['Ekspor Google Form', 'CSV/Excel → scripts/inspect_questionnaire.py'],
  ['Cek kualitas', 'duplikat, straight-lining, nilai di luar rentang, Cronbach\'s alpha'],
  ['Petakan ke fitur', '±50 butir → 11 fitur + skor kecemasan terukur'],
  ['Pilih strategi latih ulang', '7 strategi (S0–S3), validasi silang, MAE terendah'],
  ['Evaluasi & perbarui app', 'train_model.py --stage real → target D4'],
];
flow.forEach(([h, d], i) => {
  const y = 1.8 + i * 0.97;
  badge(s, i + 1, 0.6, y + 0.05, 0.55, i === 1 ? C.coral : C.teal);
  if (i < flow.length - 1) s.addShape(pres.shapes.LINE, { x: 0.875, y: y + 0.62, w: 0, h: 0.38, line: { color: C.line, width: 2 } });
  text(s, h, { x: 1.35, y: y, w: 4.8, h: 0.35, fontSize: 15, bold: true, color: C.deep });
  text(s, d, { x: 1.35, y: y + 0.36, w: 4.9, h: 0.5, fontSize: 12, color: C.mute });
});
const shot = img(s, path.join(SHOTS, 'app_siswa_crop.png'), 6.55, 1.8, 6.2, 4.2);
text(s, 'Aplikasi (branch mike): daftar prioritas dan panel siswa. Baru minggu ini: catatan kualitas saat unggah, evaluasi batch berlabel, tabel stabilitas per siswa.', { x: 6.55, y: 1.8 + shot.h + 0.15, w: 6.2, h: 0.7, fontSize: 12, color: C.mute });
footer(s, n);
s.addNotes('Kesiapan data riil (±1,5 menit). Lima langkah ini sudah ada kodenya dan diuji dengan data kuesioner sintetis. Strategi latih ulang: S0 tanpa latih ulang, S1 hanya data riil, S2 gabungan dengan bobot data riil 1/10/50, S3 menambah pohon (200/600) pada data riil; dipilih yang MAE validasi silangnya terendah.');

// 8 ── Divider ─────────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.deep }; n++;
circle(s, 10.2, -1.4, 4.6, C.teal, 55);
text(s, 'BAGIAN 2', { x: 0.8, y: 1.5, w: 9, h: 0.4, fontSize: 14, bold: true, color: C.mint, charSpacing: 2 });
s.addText('Kembali ke dasar', { x: 0.8, y: 2.0, w: 10, h: 1.0, fontFace: H, fontSize: 44, bold: true, color: C.white, margin: 0, isTextBox: true });
text(s, 'Sebelum data riil masuk, kami memastikan masalah dan data sudah dipahami dengan benar', { x: 0.8, y: 3.05, w: 10.5, h: 0.6, fontSize: 18, color: C.mint });
[['Business Understanding', 'masalah · siapa memutuskan apa · kriteria keberhasilan'], ['Data Understanding', 'sumber data · kamus data · apa kata data · kuesioner']].forEach(([h, d], i) => {
  badge(s, i + 1, 0.8, 4.2 + i * 0.85, 0.5, C.teal);
  text(s, h, { x: 1.5, y: 4.15 + i * 0.85, w: 8, h: 0.35, fontSize: 17, bold: true, color: C.white });
  text(s, d, { x: 1.5, y: 4.5 + i * 0.85, w: 9, h: 0.35, fontSize: 14, color: C.mint });
});
s.addNotes('Peralihan (±15 detik).');

// 9 ── BU: problem ─────────────────────────────────────────
s = content();
title(s, 'BU · Masalahnya nyata dan terukur', 'Kecemasan remaja tinggi, tetapi yang tertangani sangat sedikit');
[['1 dari 7', 'remaja 10–19 tahun mengalami gangguan mental (WHO, 2025)', C.deep], ['±1 dari 3', 'remaja Indonesia 10–17 tahun punya masalah kesehatan mental; kecemasan paling banyak (I-NAMHS, 2022)', C.deep], ['2,6%', 'dari mereka yang pernah mengakses layanan atau konseling (I-NAMHS, 2022)', C.coral], ['1 : 150', 'rasio guru BK terhadap siswa yang ditetapkan (Kemendikbud, 2014)', C.teal]].forEach(([v, l, c], i) => {
  const x = 0.6 + i * 3.1;
  card(s, x, 1.85, 2.9, 2.35);
  stat(s, v, l, x + 0.2, 1.95, 2.55, c, 40);
});
text(s, 'Akibatnya, penjaringan di sekolah', { x: 0.6, y: 4.5, w: 12, h: 0.4, fontSize: 16, bold: true, color: C.deep });
[['Kapasitas terbatas', 'guru BK tidak bisa mengenali kondisi tiap siswa secara rutin'], ['Reaktif', 'penanganan baru dimulai setelah gejala tampak atau nilai turun'], ['Subjektif', 'urutan & bentuk penanganan tanpa kriteria tertulis']].forEach(([h, d], i) => {
  const x = 0.6 + i * 4.1;
  badge(s, i + 1, x, 5.05, 0.5, C.coral);
  text(s, h, { x: x + 0.65, y: 5.0, w: 3.3, h: 0.35, fontSize: 15, bold: true, color: C.deep });
  text(s, d, { x: x + 0.65, y: 5.38, w: 3.3, h: 0.9, fontSize: 13, color: C.mute });
});
footer(s, n);
s.addNotes('Masalah (±1,5 menit). Angka dari laporan UTS/PKM (WHO 2025; I-NAMHS 2022; Permendikbud 2014). Pesannya: kebutuhannya besar, layanannya kecil, jadi guru BK perlu alat untuk memutuskan siapa didahulukan.');

// 10 ── BU: who decides what ───────────────────────────────
s = content();
title(s, 'BU · Siapa memutuskan apa', 'Data mining mendiagnosis, TOPSIS menyusun urutan, aturan memilih tindakan, guru BK memutuskan');
const pipe = [
  ['Kuesioner', '11 jawaban per siswa', C.mute],
  ['Random Forest', 'perkiraan kecemasan → kriteria C3', C.teal],
  ['TOPSIS', '8 kriteria → skor prioritas (Ci) & urutan siswa', C.deep],
  ['Aturan saran', 'Konseling, Olahraga, Belajar, Tidur, Chill + rujukan', C.teal],
  ['Guru BK', 'keputusan akhir', C.coral],
];
pipe.forEach(([h, d, c], i) => {
  const x = 0.6 + i * 2.5;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.9, w: 2.2, h: 1.8, rectRadius: 0.12, fill: { color: c }, line: { color: c } });
  text(s, h, { x: x + 0.15, y: 2.0, w: 1.9, h: 0.45, fontSize: 16, bold: true, color: C.white, align: 'center' });
  text(s, d, { x: x + 0.15, y: 2.5, w: 1.9, h: 1.1, fontSize: 12, color: C.white, align: 'center' });
  if (i < pipe.length - 1) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.23, y: 2.65, w: 0.24, h: 0.3, fill: { color: C.line }, line: { color: C.line } });
});
table(s, [
  ['Unsur SPK', 'Di proyek kami'],
  ['Alternatif', 'para siswa dalam satu kelas/kelompok (bukan jenis penanganan)'],
  ['Kriteria', 'C1–C8: jam belajar, nilai rapor, prediksi kecemasan, tidur, olahraga, finansial, keluarga, kelelahan'],
  ['Keputusan 1', 'siapa ditangani lebih dulu → urutan TOPSIS, 20% teratas = Konseling'],
  ['Keputusan 2', 'penanganan apa → area paling menonjol; rujukan bila prediksi ≥ 4,53 (10% tertinggi)'],
], { x: 0.6, y: 4.05, w: 12.15, colW: [2.0, 10.15], fontSize: 13, rowH: 0.5 });
footer(s, n);
s.addNotes('Siapa memutuskan apa (±1,5 menit). Poin yang sering ditanyakan: alternatif TOPSIS adalah siswa, bukan 5 jenis penanganan. Penanganan dipilih oleh aturan setelah TOPSIS. Sistem hanya menyarankan; guru BK yang memutuskan.');

// 11 ── BU: success criteria ───────────────────────────────
s = content();
title(s, 'BU · Kriteria keberhasilan', 'Enam tercapai; dua menunggu data riil dan uji pengguna');
const crit = [
  ['D1', 'Model lebih baik dari baseline', 'MAE 0,766 vs 1,217', true],
  ['D2', 'Daya jelaskan model R² ≥ 0,60', 'R² 0,601', true],
  ['D3', 'Faktor dominan masuk akal', 'stres 0,451 · kelelahan 0,309', true],
  ['D4', 'Lebih baik pada data riil SMA', 'data sedang dikumpulkan', null],
  ['S1', '≥ 90% label tetap saat bobot ±10%', '99,1%', true],
  ['S2', 'Setiap saran dapat dijelaskan', 'faktor utama + rincian per kriteria', true],
  ['S3', 'Siswa berisiko tinggi selalu dirujuk', 'ambang ≥ 4,53', true],
  ['S4', 'Skor kebergunaan ≥ 4 (skala 1–5)', 'setelah uji dengan guru BK', null],
];
crit.forEach(([code, what, res, ok], i) => {
  const col = i < 4 ? 0 : 1, row = i % 4, x = 0.6 + col * 6.15, y = 1.85 + row * 1.15;
  card(s, x, y, 5.95, 1.0, ok ? C.ice : 'FDF0E8');
  badge(s, code, x + 0.2, y + 0.2, 0.6, code[0] === 'D' ? C.teal : C.deep);
  text(s, what, { x: x + 1.0, y: y + 0.13, w: 3.0, h: 0.75, fontSize: 14, bold: true, color: C.deep, valign: 'middle' });
  chip(s, ok ? 'tercapai' : 'menunggu', x + 4.05, y + 0.14, ok ? true : false);
  text(s, res, { x: x + 4.05, y: y + 0.52, w: 1.8, h: 0.42, fontSize: 11, color: C.mute });
});
text(s, 'D = data mining · S = SPK', { x: 0.6, y: 6.5, w: 6, h: 0.3, fontSize: 12, italic: true, color: C.mute });
footer(s, n);
s.addNotes('Kriteria keberhasilan (±1 menit). D1–D3 dan S1–S3 tercapai pada data Kaggle. D4 menunggu survei ditutup; S4 menunggu uji pengguna dengan guru BK setelah model dilatih ulang. Sumber: fase1-business-understanding.md §5.');

// 12 ── DU: data sources ───────────────────────────────────
s = content();
title(s, 'DU · Dua sumber data, dua peran', 'Kaggle untuk membangun model awal; kuesioner untuk menyesuaikan ke siswa SMA');
const src = [
  ['Data pralatih (Kaggle)', C.teal, [['Sumber', 'student-mental-health-and-burnout'], ['Ukuran', '1 juta baris → sampel 20.000 × 20'], ['Populasi', 'mahasiswa, usia 17–29'], ['Peran', 'latih 16.000 / uji 4.000 + pembanding'], ['Sifat', 'publik, kemungkinan sintetis']]],
  ['Data riil (kuesioner)', C.coral, [['Sumber', 'Google Form tim, siswa SMA'], ['Ukuran', `${FILL} respons × ±50 butir (berjalan)`], ['Populasi', 'siswa SMA, usia ±15–18'], ['Peran', 'latih ulang & uji model (D4)'], ['Sifat', 'rahasia, tidak masuk repositori']]],
];
src.forEach(([h, c, rows], i) => {
  const x = 0.6 + i * 6.15;
  card(s, x, 1.85, 5.95, 4.3);
  circle(s, x + 0.3, 2.07, 0.4, c, 0);
  text(s, h, { x: x + 0.85, y: 2.05, w: 4.9, h: 0.45, fontSize: 19, bold: true, color: C.deep });
  rows.forEach(([k, v], j) => {
    text(s, k, { x: x + 0.3, y: 2.8 + j * 0.65, w: 1.3, h: 0.5, fontSize: 13, bold: true, color: C.mute });
    text(s, v, { x: x + 1.6, y: 2.8 + j * 0.65, w: 4.2, h: 0.5, fontSize: 14, color: v.includes(FILL) ? C.coral : C.ink });
  });
});
text(s, 'Kaggle besar tetapi bukan populasi sasaran; kuesioner sesuai sasaran tetapi kecil. Karena itu model dilatih dulu di Kaggle, lalu disesuaikan.', { x: 0.6, y: 6.3, w: 12.15, h: 0.5, fontSize: 13, italic: true, color: C.teal });
footer(s, n);
s.addNotes('Sumber data (±1 menit). Sumber: fase2-data-understanding.md §1.');

// 13 ── DU: data dictionary ────────────────────────────────
s = content();
title(s, 'DU · Kamus data', '20 kolom Kaggle: 11 fitur model, 1 target, 8 dibuang');
table(s, [
  ['Fitur model', 'Rata-rata', 'Kriteria'],
  ['study_hours_per_day', '5,03 jam', 'C1'],
  ['academic_performance', '71,10', 'C2'],
  ['sleep_hours', '6,50 jam', 'C4'],
  ['physical_activity', '3,02 hari', 'C5'],
  ['financial_stress', '5,00 / 10', 'C6'],
  ['family_expectation', '6,00 / 10', 'C7'],
  ['burnout_score', '1,79 / 10', 'C8'],
  ['stress_level · exam_pressure', '4,27 · 6,01', 'hanya RF'],
  ['age · gender', '23,0 · F/M/O', 'hanya RF'],
], { x: 0.6, y: 1.8, w: 6.7, colW: [3.5, 1.8, 1.4], fontSize: 13, rowH: 0.47 });
card(s, 7.7, 1.8, 5.05, 1.35, C.mint);
text(s, 'Target: anxiety_score (0–10)', { x: 7.95, y: 1.9, w: 4.6, h: 0.4, fontSize: 16, bold: true, color: C.deep });
text(s, 'rata-rata 3,01 · std 1,52. Diprediksi RF, hasilnya menjadi C3.', { x: 7.95, y: 2.35, w: 4.6, h: 0.7, fontSize: 13 });
card(s, 7.7, 3.35, 5.05, 1.6, 'FDF0E8');
text(s, 'Dibuang: kebocoran label', { x: 7.95, y: 3.45, w: 4.6, h: 0.4, fontSize: 15, bold: true, color: C.coral });
text(s, 'mental_health_index, depression_score, dropout_risk, risk_level: variabel hasil yang ikut "membocorkan" target', { x: 7.95, y: 3.85, w: 4.6, h: 1.0, fontSize: 13 });
card(s, 7.7, 5.15, 5.05, 1.4);
text(s, 'Dibuang: tidak relevan', { x: 7.95, y: 5.25, w: 4.6, h: 0.4, fontSize: 15, bold: true, color: C.mute });
text(s, 'social_support, screen_time, internet_usage (|r| < 0,01); academic_year (tidak berlaku untuk SMA)', { x: 7.95, y: 5.65, w: 4.6, h: 0.85, fontSize: 13 });
footer(s, n);
s.addNotes('Kamus data (±1,5 menit). 0 nilai hilang, 0 duplikat pada sampel 20.000. Tekankan alasan pembuangan: kebocoran label (variabel hasil) dan korelasi nol. Sumber: fase2-data-understanding.md §2.');

// 14 ── DU: what the data says ─────────────────────────────
s = content();
title(s, 'DU · Apa kata data', 'Korelasi Pearson tiap fitur dengan skor kecemasan (20.000 baris Kaggle)');
const corr = [['Tingkat stres', 0.761], ['Kelelahan (burnout)', 0.674], ['Tekanan finansial', 0.360], ['Tekanan ujian', 0.351], ['Jam belajar', 0.272], ['Ekspektasi keluarga', 0.260], ['Nilai rapor', 0.056], ['Hari olahraga', -0.122], ['Jam tidur', -0.205]];
s.addChart(pres.charts.BAR, [{ name: 'r', labels: corr.map(c => c[0]), values: corr.map(c => c[1]) }], {
  x: 0.5, y: 1.75, w: 7.4, h: 5.0, barDir: 'bar', ...chartBase(), title: 'r dengan anxiety_score',
  chartColors: corr.map(c => c[1] > 0.6 ? C.coral : c[1] < 0 ? C.grey : C.teal), showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.00',
  valAxisMinVal: -0.4, valAxisMaxVal: 1, valAxisLabelFormatCode: '0.0', catAxisOrientation: 'maxMin', barGapWidthPct: 50, catAxisLabelPos: 'low',
});
[['Stres & kelelahan dominan', 'Sejalan dengan feature importance RF (0,451 & 0,309)'], ['Tidur & olahraga melindungi', 'Korelasi negatif: makin cukup, makin rendah kecemasan'], ['Nilai rapor hampir tak berkaitan', 'r 0,06, sama dengan temuan C2 "lemah"']].forEach(([h, d], i) => {
  card(s, 8.25, 1.85 + i * 1.35, 4.5, 1.2, i === 0 ? C.mint : C.ice);
  text(s, h, { x: 8.45, y: 1.95 + i * 1.35, w: 4.1, h: 0.4, fontSize: 15, bold: true, color: C.deep });
  text(s, d, { x: 8.45, y: 2.35 + i * 1.35, w: 4.1, h: 0.6, fontSize: 13, color: C.ink });
});
text(s, 'Data Kaggle kemungkinan sintetis dan berasal dari mahasiswa: semua pola ini akan dicek ulang pada jawaban siswa SMA.', { x: 8.25, y: 5.95, w: 4.5, h: 0.75, fontSize: 12, italic: true, color: C.coral });
footer(s, n);
s.addNotes('Apa kata data (±1,5 menit). Sumber: fase2-data-understanding.md §2.1.');

// 15 ── Questionnaire → features ───────────────────────────
s = content();
title(s, 'DU · Dari jawaban kuesioner ke fitur', 'Contoh: tingkat stres dihitung dari 4 butir beban akademik');
const items = [['Terlalu banyak tugas sekolah', '5 tingkat', 'Sering (4)', '0,75'], ['Waktu belajar tidak cukup', '4 tingkat', 'Jarang (2)', '0,33'], ['Tugas terlambat (jumlah)', '4 tingkat', 'Tidak pernah (1)', '0,00'], ['Belajar sampai larut malam', '4 tingkat', '2–3 kali (3)', '0,67']];
table(s, [['Butir', 'Skala', 'Jawaban (contoh)', 'Skala 0–1']].concat(items), { x: 0.6, y: 1.8, w: 7.3, colW: [2.9, 1.1, 1.9, 1.4], fontSize: 13, rowH: 0.5 });
card(s, 0.6, 4.55, 7.3, 1.6, C.mint);
text(s, 'stress_level = rata-rata × 10', { x: 0.85, y: 4.65, w: 6.9, h: 0.4, fontSize: 16, bold: true, color: C.deep });
text(s, '(0,75 + 0,33 + 0,00 + 0,67) / 4 × 10 = 4,4 dari 10. Ini proksi beban akademik, bukan ukuran stres klinis.', { x: 0.85, y: 5.1, w: 6.9, h: 0.95, fontSize: 14 });
text(s, 'Pemetaan lain', { x: 8.3, y: 1.8, w: 4.45, h: 0.4, fontSize: 16, bold: true, color: C.deep });
bullets(s, [
  'Jam belajar, tidur, nilai rapor, hari olahraga: isian langsung',
  'Ekspektasi keluarga: 2 butir (takut mengecewakan, tuntutan nilai)',
  'Kelelahan: 3 butir (membagi waktu, lelah, hilang minat)',
  'Tekanan finansial: uang saku cukup, dibalik',
  'Target: 5 butir psikologis (0–20 → 0–10)',
  'Data pribadi: dibuang',
], { x: 8.3, y: 2.25, w: 4.45, h: 3.9, fontSize: 13 });
text(s, 'Rumus: spk/data/questionnaire.py · derive()', { x: 0.6, y: 6.35, w: 12, h: 0.35, fontFace: 'Consolas', fontSize: 11, color: C.teal });
footer(s, n);
s.addNotes('Kuesioner → fitur (±1,5 menit). Tiap jawaban skala diubah ke 0–1 ((kode − 1)/(jumlah tingkat − 1)), dirata-rata, lalu dikali 10 agar sejajar dengan skala Kaggle. Jawaban contoh bersifat ilustrasi, bukan data responden.');

// 16 ── Next steps ─────────────────────────────────────────
s = pres.addSlide(); s.background = { color: C.deep }; n++;
circle(s, 10.2, -1.4, 4.6, C.teal, 55);
s.addText('Langkah berikutnya', { x: 0.8, y: 0.6, w: 10, h: 0.9, fontFace: H, fontSize: 38, bold: true, color: C.white, margin: 0, isTextBox: true });
const steps = [
  ['Tutup survei', `target ${FILL} respons pada ${FILL}`],
  ['Cek kualitas jawaban', 'reliabilitas tiap konstruk; perhatian khusus ekspektasi keluarga (hanya 2 butir)'],
  ['Cek ulang pola data', 'apakah stres & kelelahan tetap dominan dan nilai rapor tetap lemah pada siswa SMA'],
  ['Latih ulang & evaluasi', 'pilih strategi terbaik, ukur D4, ulangi perbandingan algoritma'],
  ['Validasi manusia', 'konsultasi psikolog & uji aplikasi dengan guru BK (S4)'],
];
steps.forEach(([h, d], i) => {
  const y = 1.75 + i * 0.88;
  badge(s, i + 1, 0.8, y, 0.55, i === 0 ? C.coral : C.teal);
  text(s, h, { x: 1.55, y: y - 0.02, w: 4, h: 0.35, fontSize: 17, bold: true, color: C.white });
  text(s, d, { x: 1.55, y: y + 0.33, w: 7.4, h: 0.45, fontSize: 13, color: C.mint });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.4, y: 1.75, w: 3.35, h: 4.25, rectRadius: 0.12, fill: { color: '15606F' }, line: { color: C.teal } });
text(s, 'Uji coba pipeline', { x: 9.65, y: 1.9, w: 2.9, h: 0.4, fontSize: 15, bold: true, color: C.white });
text(s, 'Cronbach\'s alpha pada data kuesioner SINTETIS (n 250), hanya untuk menguji kode:', { x: 9.65, y: 2.3, w: 2.9, h: 0.9, fontSize: 12, color: C.mint });
[['Kecemasan', '0,84'], ['Stres', '0,73'], ['Kelelahan', '0,64'], ['Keluarga', '0,25']].forEach(([k, v], i) => {
  text(s, k, { x: 9.65, y: 3.3 + i * 0.6, w: 1.8, h: 0.4, fontSize: 14, color: C.white });
  text(s, v, { x: 11.5, y: 3.3 + i * 0.6, w: 1.0, h: 0.4, fontSize: 16, bold: true, color: i === 3 ? 'F4A261' : C.white, align: 'right' });
});
text(s, 'Angka riil menyusul.', { x: 9.65, y: 5.7, w: 2.9, h: 0.3, fontSize: 11, italic: true, color: C.mint });
text(s, 'Terima kasih · pertanyaan?', { x: 0.8, y: 6.45, w: 8, h: 0.45, fontSize: 18, bold: true, color: C.mint });
s.addNotes('Penutup (±1,5 menit). Kotak kanan: angka alpha dari data kuesioner sintetis, bukan responden; ini hanya menunjukkan pemeriksaan reliabilitas sudah berjalan. Konstruk keluarga hanya 2 butir sehingga alpha-nya rawan rendah; bila pada data riil tetap rendah, pertimbangkan memakai butir tunggal atau menambah butir di gelombang berikutnya.');

const STRIP_DIRS = `import sys, zipfile, os
src = sys.argv[1]; tmp = src + '.tmp'
with zipfile.ZipFile(src) as a, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        if not i.filename.endswith('/'): b.writestr(i, a.read(i.filename))
os.replace(tmp, src)`;
// Folder entries in the ZIP break opening through cloud drives (OneDrive/Google Drive); strip them.
pres.writeFile({ fileName: OUT }).then(f => { require('child_process').execFileSync('python3', ['-c', STRIP_DIRS, f]); console.log('wrote', f); });
