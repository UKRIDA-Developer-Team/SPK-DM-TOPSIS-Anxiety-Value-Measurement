// Laporan Teknis Data Mining (UAS) = cover + daftar isi + CRISP-DM fase 1-6 + lampiran.
// Sources: PPT-Doc_CRISP-DM/fase*.md. Output: deliverables/laporan-dm/Laporan-Teknis-Data-Mining.docx
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const SRC = path.join(ROOT, 'PPT-Doc_CRISP-DM');
const OUT_DIR = path.join(ROOT, 'deliverables', 'laporan-dm');
const { GROUP, MEMBERS } = require('./team');

const phases = [
  'fase1-business-understanding.md', 'fase2-data-understanding.md', 'fase3-data-preparation.md',
  'fase4-modeling.md', 'fase5-evaluation.md', 'fase6-deployment.md',
];

function chapter(file, n) {
  let md = fs.readFileSync(path.join(SRC, file), 'utf8');
  md = md.replace(/^\*\*(Proyek|Metodologi):\*\*.*$/gm, '');          // per-file header lines
  md = md.replace(/^# Fase \d+ — (.+)$/m, `# ${n}. $1`);             // "Fase 1 — X" -> "1. X"
  md = md.replace(/^## (\d+)\. /gm, `## ${n}.$1 `);                  // "## 2. X" -> "## 1.2 X"
  md = md.replace(/^### (\d+)\.(\d+) /gm, `### ${n}.$1.$2 `);         // "### 2.1 X" -> "### 1.2.1 X"
  return md;
}

const intro = `[[TOC]]

[[PAGEBREAK]]

# Pendahuluan

Laporan ini mendokumentasikan teknik Data Mining pada proyek akhir **Sistem Pendukung Keputusan Rekomendasi Penanganan Kecemasan Siswa**. Laporan ini bukan proyek baru. Fokusnya adalah validasi teknis *pipeline* Data Mining dengan metodologi **CRISP-DM** (*Cross-Industry Standard Process for Data Mining*): pemahaman masalah, pemahaman dan persiapan data, pemodelan Random Forest, evaluasi, dan integrasi model ke aplikasi web berbasis Starlette (\`web/app.py\`). Aplikasi tersebut menggabungkan prediksi Data Mining dengan metode SPK TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*).

Bagian bertanda ⟦ISI …⟧ diisi setelah *pipeline* dijalankan pada data kuesioner riil yang bersifat rahasia. Angka agregatnya dihasilkan otomatis oleh \`scripts/train_model.py --stage real\`.

[[PAGEBREAK]]
`;

const lampiran = `[[PAGEBREAK]]

# Lampiran Teknis

## A. Repositori dan Aplikasi

| Item | Tautan / lokasi |
|---|---|
| Repositori GitHub | https://github.com/UKRIDA-Developer-Team/SPK-DM-TOPSIS-Anxiety-Value-Measurement (privat) |
| Aplikasi web | \`web/app.py\` (Starlette + API JSON + \`/cara-perhitungan\`; lihat \`README.md\` & \`docs/APP-EXPLAINED.md\`) |
| Notebook Colab | \`code/EskulSPK2026_Week8_TOPSIS_fix.ipynb\` (Minggu 5–7: tahap sebelumnya) |
| Modul inti | \`spk/\` (logika murni tanpa kode web) dan \`scripts/\` |

## B. Menjalankan Ulang Pipeline

\`\`\`
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/train_model.py --stage synthetic   # model dasar (holdout MAE 0,7657)
.venv/bin/python scripts/train_model.py --stage compare     # perbandingan 5 algoritma
.venv/bin/python scripts/inspect_questionnaire.py data/questionnaire/sample_export_SYNTHETIC.csv
.venv/bin/python scripts/evaluate_model.py data/questionnaire/sample_export_SYNTHETIC.csv
# Dengan data riil di data/questionnaire/private/export.csv:
SPK_REFERENCE_KIND=questionnaire SPK_REFERENCE_PATH=data/questionnaire/private/export.csv \\
  .venv/bin/python scripts/train_model.py --stage real
.venv/bin/python -m pytest                                  # uji otomatis
.venv/bin/python -m uvicorn web.app:app --port 8000
\`\`\`

## C. Versi Pustaka

| Pustaka | Versi |
|---|---|
| Python | 3.12+ |
| scikit-learn | 1.9.1 |
| pandas | 3.0.6 |
| numpy | 2.5.3 |
| joblib | 1.6.0 |
| starlette | 1.7.0 |
| uvicorn | 0.54.0 |
| jinja2 | 3.1.6 |
| openpyxl | 3.1.5 |
`;

const md = intro + phases.map((f, i) => chapter(f, i + 1)).join('\n\n[[PAGEBREAK]]\n\n') + '\n\n' + lampiran;
fs.mkdirSync(OUT_DIR, { recursive: true });
fs.writeFileSync(path.join(OUT_DIR, 'laporan-teknis-dm.md'), md);

let buildWithTocAvailable = true;
try {
  require.resolve('docx');
} catch {
  buildWithTocAvailable = false;
}
if (buildWithTocAvailable) {
  const { build, buildWithToc, coverPage, headingsOf } = require('./md2docx');
  const cover = coverPage({
    kicker: 'LAPORAN TEKNIS DATA MINING (UAS)',
    title: 'Prediksi Kecemasan Siswa dengan Random Forest dan Rekomendasi Penanganan dengan Metode TOPSIS',
    subtitle: 'Dokumentasi pipeline Data Mining dengan metodologi CRISP-DM',
    members: MEMBERS,
    footer: ['Universitas Kristen Krida Wacana', '2026'],
  });
  const docArgs = {
    markdown: md, baseDir: SRC, out: path.join(OUT_DIR, 'Laporan-Teknis-Data-Mining.docx'),
    title: `Laporan Teknis Data Mining — ${GROUP}`, cover,
  };
  buildWithToc(docArgs)
    .catch(() => build({ ...docArgs, toc: headingsOf(md, 2).map(e => ({ ...e, page: '' })) }))
    .then(f => console.log('->', f));
} else {
  console.log('-> updated laporan-teknis-dm.md (install npm dependencies in deliverables/build to rebuild .docx)');
}
