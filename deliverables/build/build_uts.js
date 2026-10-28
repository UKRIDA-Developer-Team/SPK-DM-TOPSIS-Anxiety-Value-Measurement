// Laporan UTS SPK -> deliverables/uts/Laporan-UTS-SPK-TOPSIS-Kecemasan.docx
// Format (RubrikPenilaianUTSSPKUkrida20261): docx, Times New Roman 12 (page numbers too), line spacing 1.15,
// justified, A4, one column, margins left 4 cm and right/top/bottom 3 cm. Harvard references with hanging indent.
// Source: deliverables/uts/laporan-uts.md; {{TAB_*}} tables are computed from deliverables/uts/uts_data.json
// and checked against the app's own results before anything is written.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, LevelFormat, Footer, PageNumber,
  NumberFormat, TabStopType, PageBreak,
} = require('docx');
const md = require('./md2docx');
const { GROUP, LEADER, MEMBERS } = require('./team');

const DIR = path.resolve(__dirname, '..', 'uts');
const OUT = path.join(DIR, 'Laporan-UTS-SPK-TOPSIS-Kecemasan.docx');
const PY = path.resolve(__dirname, '..', '..', 'app', '.venv', 'bin', 'python');
const cm = c => Math.round(c * 567);
const PAGE_W = 11906, PAGE_H = 16838;
const MARGIN = { left: cm(4), right: cm(3), top: cm(3), bottom: cm(3), header: cm(1.5), footer: cm(1.5) };
const FONT = 'Times New Roman', SIZE = 24, LINE = 276;   // 12 pt, 1.15 spacing

const TITLE = 'SPK TOPSIS Kecemasan Siswa';
const SUBTITLE = 'Sistem Pendukung Keputusan Prioritas dan Rekomendasi Penanganan Kecemasan Siswa SMA Berbasis Random Forest dan Metode TOPSIS';

md.configure({
  font: FONT, size: SIZE, tableSize: 18, contentW: PAGE_W - MARGIN.left - MARGIN.right,
  maxImgHpx: Math.round(8.0 * 96), para: { spacing: { line: LINE, after: 100 } },
  listSpacing: { line: LINE, after: 40 }, tableHead: 'E7E6E6', tableBorder: '000000',
  captionRun: { size: 22 }, imgScale: 1, codeFont: FONT, keepNextPattern: /^Tabel \d+\./,
});

// ---------- TOPSIS, same steps as app/spk/topsis.py ----------
const D = JSON.parse(fs.readFileSync(path.join(DIR, 'uts_data.json'), 'utf8'));
const CRIT = D.criteria, ALTS = D.alternatives, STU = D.students, REF = D.reference;
const CODES = CRIT.map((_, j) => `C${j + 1}`);
const ALT_ID = { Counseling: 'Konseling', Exercise: 'Olahraga', Study: 'Belajar', Sleep: 'Tidur', Relaxation: 'Chill/Healing' };
const CRIT_ID = ['Jam belajar', 'Nilai rapor', 'Prediksi kecemasan', 'Jam tidur', 'Aktivitas fisik',
  'Tekanan finansial', 'Ekspektasi keluarga', 'Burnout'];
const PROFILES = ['A', 'B', 'C'];
const benefit = c => D.criteria_type[c] === 'benefit';
const xval = (s, c) => (c === 'rf_anxiety_score' ? s.rf_score : s.features[c]);
const rval = (s, c) => Math.min(Math.max(xval(s, c), REF[c].min), REF[c].max) / REF[c].norm;

function topsis(s, p) {
  const w = D.weights[p], out = { r: {}, v: {}, pos: {}, neg: {}, sqp: {}, sqn: {} };
  let dp = 0, dn = 0;
  for (const c of CRIT) {
    const hi = w[c] * REF[c].max / REF[c].norm, lo = w[c] * REF[c].min / REF[c].norm;
    out.r[c] = rval(s, c); out.v[c] = w[c] * out.r[c];
    [out.pos[c], out.neg[c]] = benefit(c) ? [hi, lo] : [lo, hi];
    out.sqp[c] = (out.v[c] - out.pos[c]) ** 2; out.sqn[c] = (out.v[c] - out.neg[c]) ** 2;
    dp += out.sqp[c]; dn += out.sqn[c];
  }
  out.dPlus = Math.sqrt(dp); out.dMinus = Math.sqrt(dn); out.ci = out.dMinus / (out.dPlus + out.dMinus);
  const f = s.features, q = c => REF[c];
  out.flags = {
    Counseling: out.ci >= D.ci_q80[p],
    Exercise: f.physical_activity < q('physical_activity').q25,
    Study: f.study_hours_per_day > q('study_hours_per_day').q75 || f.academic_performance < q('academic_performance').q25,
    Sleep: f.sleep_hours < q('sleep_hours').q25,
  };
  out.label = ['Counseling', 'Exercise', 'Study', 'Sleep'].find(a => out.flags[a]) || 'Relaxation';
  out.also = ['Exercise', 'Study', 'Sleep'].filter(a => out.flags[a] && a !== out.label);
  return out;
}

// every student, every profile: must match what the app computed
const T3 = {};
let maxDiff = 0;
for (const s of STU) {
  T3[s.id] = {};
  for (const p of PROFILES) {
    const t = topsis(s, p), a = s.app[p];
    maxDiff = Math.max(maxDiff, Math.abs(t.ci - a.preference), Math.abs(t.dPlus - a.d_plus), Math.abs(t.dMinus - a.d_minus));
    if (t.label !== a.label) throw new Error(`label mismatch ${s.id} ${p}: ${t.label} vs ${a.label}`);
    T3[s.id][p] = t;
  }
  if ((s.rf_percentile >= D.safety_percentile) !== s.safety) throw new Error(`safety mismatch ${s.id}`);
}
if (maxDiff > 1e-9) throw new Error(`TOPSIS differs from the app by ${maxDiff}`);
const TA = s => T3[s.id].A;
const byCi = [...STU].sort((p, q) => TA(q).ci - TA(p).ci);

// ---------- tables ----------
const f = (x, d = 4) => x.toFixed(d).replace('.', ',').replace(/^-/, '−');
const row = cells => `| ${cells.join(' | ')} |`;
const tbl = (head, rows) => [row(head), row(head.map(() => '---')), ...rows.map(row)].join('\n');
const yes = b => (b ? 'ya' : '–');
const xfmt = (s, c) => f(xval(s, c), c === 'rf_anxiety_score' ? 4 : 2);
const safetyLabel = 'Konseling + rujukan profesional';
const sum = a => a.reduce((t, x) => t + x, 0);

const TABLES = {
  TAB_W: tbl(['Profil', ...CODES, 'Jumlah', 'Ambang P80'], PROFILES.map(p => [
    p, ...CRIT.map(c => f(D.weights[p][c], 3)), f(sum(CRIT.map(c => D.weights[p][c])), 2), f(D.ci_q80[p], 6)])),
  TAB_X: tbl(['ID', ...CODES], STU.map(s => [s.id, ...CRIT.map(c => xfmt(s, c))])),
  TAB_REF: tbl(['Kode', 'Kriteria', 'Jenis', 'Norma √Σx²', 'Min', 'Maks', 'Q1', 'Q3'], CRIT.map((c, j) => [
    CODES[j], CRIT_ID[j], D.criteria_type[c], f(REF[c].norm), f(REF[c].min), f(REF[c].max), f(REF[c].q25), f(REF[c].q75)])),
  TAB_R: tbl(['ID', ...CODES], STU.map(s => [s.id, ...CRIT.map(c => f(TA(s).r[c], 6))])),
  TAB_V: tbl(['ID', ...CODES], STU.map(s => [s.id, ...CRIT.map(c => f(TA(s).v[c], 6))])),
  TAB_IDEAL: (() => {
    const t = TA(STU[0]);
    return tbl(['Solusi', ...CODES], [['A⁺', ...CRIT.map(c => f(t.pos[c], 6))], ['A⁻', ...CRIT.map(c => f(t.neg[c], 6))]]);
  })(),
  TAB_D: tbl(['Peringkat', 'ID', 'D⁺', 'D⁻', 'Cᵢ', 'Persentil Cᵢ populasi'], byCi.map((s, k) => [
    String(k + 1), s.id, f(TA(s).dPlus, 6), f(TA(s).dMinus, 6), `**${f(TA(s).ci, 6)}**`, f(s.app.A.percentile, 1)])),
  TAB_LABEL: tbl(['ID', 'Cᵢ', 'A1 Cᵢ ≥ P80', 'A2 olahraga < Q1', 'A3 belajar > Q3 / nilai < Q1', 'A4 tidur < Q1', 'Label', 'Area lain'],
    STU.map(s => {
      const t = TA(s);
      return [s.id, f(t.ci, 6), yes(t.flags.Counseling), yes(t.flags.Exercise), yes(t.flags.Study), yes(t.flags.Sleep),
        `**${ALT_ID[t.label]}**`, t.also.map(a => ALT_ID[a]).join(', ') || '–'];
    })),
  TAB_S01: (() => {
    const s = STU[0], t = TA(s);
    const rows = CRIT.map((c, j) => [`${CODES[j]} ${CRIT_ID[j]} (${benefit(c) ? 'B' : 'C'})`, xfmt(s, c), f(REF[c].norm),
      f(t.r[c], 6), f(t.v[c], 6), f(t.pos[c], 6), f(t.neg[c], 6), f(t.sqp[c] * 1e6, 3), f(t.sqn[c] * 1e6, 3)]);
    rows.push(['**Jumlah**', '', '', '', '', '', '', `**${f(sum(CRIT.map(c => t.sqp[c])) * 1e6, 3)}**`,
      `**${f(sum(CRIT.map(c => t.sqn[c])) * 1e6, 3)}**`]);
    rows.push(['**√Jumlah**', '', '', '', '', '', '', `**D⁺ = ${f(t.dPlus, 6)}**`, `**D⁻ = ${f(t.dMinus, 6)}**`]);
    return tbl(['Kriteria', 'x', 'Norma', 'r', 'v = 0,125·r', 'A⁺', 'A⁻', '(v−A⁺)² ×10⁻⁶', '(v−A⁻)² ×10⁻⁶'], rows);
  })(),
  TAB_FINAL: tbl(['Prioritas', 'ID', 'Cᵢ', 'Label TOPSIS', 'Area lain', 'Persentil prediksi', 'Aturan pengaman', 'Rekomendasi akhir'],
    byCi.map((s, k) => {
      const t = TA(s), safe = s.rf_percentile >= D.safety_percentile;
      return [String(k + 1), s.id, f(t.ci, 4), ALT_ID[t.label], t.also.map(a => ALT_ID[a]).join(', ') || '–',
        f(s.rf_percentile, 1), safe ? 'YA' : 'tidak', safe ? `**${safetyLabel}**` : ALT_ID[t.label]];
    })),
};

let core = fs.readFileSync(path.join(DIR, 'laporan-uts.md'), 'utf8');
core = core.replace(/\{\{(TAB_\w+)\}\}/g, (_, k) => { if (!TABLES[k]) throw new Error(`no table ${k}`); return TABLES[k]; });
fs.writeFileSync(path.join(DIR, 'laporan-uts.compiled.md'), core);

// ---------- front matter ----------
const T = (text, o = {}) => new TextRun({ text, font: FONT, size: SIZE, ...o });
const P = (children, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, ...o, children });

function cover() {
  return [
    P([T('LAPORAN UJIAN TENGAH SEMESTER', { bold: true, size: 28 })], { spacing: { before: 600, after: 120 } }),
    P([T('SISTEM PENDUKUNG KEPUTUSAN', { bold: true, size: 28 })], { spacing: { after: 900 } }),
    P([T(TITLE, { bold: true, size: 36 })], { spacing: { after: 240 } }),
    P([T(SUBTITLE, { size: 26 })], { spacing: { line: LINE, after: 1400 } }),
    P([T(`Disusun oleh: ${GROUP}`, { bold: true })], { spacing: { after: 200 } }),
    ...MEMBERS.map(([n, nim]) => P([T(`${n}  (${nim})${n === LEADER ? '  – ketua' : ''}`)], { spacing: { after: 60 } })),
    P([T('UNIVERSITAS KRISTEN KRIDA WACANA', { bold: true })], { spacing: { before: 1800, after: 60 } }),
    P([T('JAKARTA', { bold: true })], { spacing: { after: 60 } }),
    P([T('2026', { bold: true })]),
  ];
}

function frontList(title, entries, first) {
  const out = [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: first ? 0 : 360, after: 240 },
    children: [T(title, { bold: true })] })];
  entries.forEach(e => out.push(new Paragraph({
    spacing: { line: LINE, after: 40 }, indent: { left: e.level === 2 ? 360 : 0 },
    tabStops: [{ type: TabStopType.RIGHT, position: md.ST.contentW, leader: 'dot' }],
    children: [T(e.title, { bold: e.level === 1 }), T(`\t${e.page}`)],
  })));
  return out;
}

function collect() {
  const toc = md.headingsOf(core, 2);
  const lines = core.split('\n');
  const figs = lines.map(l => l.match(/^!\[(Gambar \d+\..*)\]/)).filter(Boolean).map(m => ({ title: m[1], level: 3 }));
  const tabs = lines.map(l => l.match(/^(Tabel \d+\..*)$/)).filter(Boolean).map(m => ({ title: m[1], level: 3 }));
  return { toc, figs, tabs };
}

async function write(pages) {
  const { toc, figs, tabs } = collect();
  const pg = e => (pages ? (pages[e.title] || '') : '00');
  const front = [
    ...frontList('DAFTAR ISI', [
      { title: 'DAFTAR ISI', level: 1, page: 'i' }, { title: 'DAFTAR GAMBAR', level: 1, page: 'ii' },
      { title: 'DAFTAR TABEL', level: 1, page: 'ii' },
      ...toc.map(e => ({ ...e, page: pg(e) })),
    ], true),
    new Paragraph({ children: [new PageBreak()] }),
    ...frontList('DAFTAR GAMBAR', figs.map(e => ({ ...e, page: pg(e) })), true),
    ...frontList('DAFTAR TABEL', tabs.map(e => ({ ...e, page: pg(e) })), false),
  ];
  const heading = (id, name, lvl, extra = {}) => ({ id, name, basedOn: 'Normal', next: 'Normal', quickFormat: true,
    run: { font: FONT, size: SIZE, bold: true, color: '000000', ...extra.run },
    paragraph: { spacing: { line: LINE, before: extra.before ?? 200, after: 100 }, outlineLevel: lvl, keepNext: true, keepLines: true, ...extra.paragraph } });
  const pageNo = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
    children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: SIZE })] })] });
  const doc = new Document({
    creator: GROUP, title: `Laporan UTS SPK - ${TITLE}`,
    styles: {
      default: { document: { run: { font: FONT, size: SIZE }, paragraph: { spacing: { line: LINE } } } },
      paragraphStyles: [
        heading('Heading1', 'Heading 1', 0, { before: 0, paragraph: { alignment: AlignmentType.CENTER } }),
        heading('Heading2', 'Heading 2', 1),
        heading('Heading3', 'Heading 3', 2, { run: { italics: true } }),
      ],
    },
    numbering: { config: [
      { reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 360 } } } },
        { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: 'numbers', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 360 } } } },
        { level: 1, format: LevelFormat.LOWER_LETTER, text: '%2)', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ] },
    sections: [
      { properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: MARGIN } }, children: cover() },
      { properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: MARGIN,
          pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } },
        footers: { default: pageNo }, children: front },
      { properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: MARGIN,
          pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } },
        footers: { default: pageNo }, children: md.parse(core, DIR, { hanging: /DAFTAR PUSTAKA/ }) },
    ],
  });
  fs.writeFileSync(OUT, await Packer.toBuffer(doc));
}

function pageTexts() {
  const pdf = path.join(os.tmpdir(), `uts-${process.pid}.pdf`);
  execFileSync(path.join(__dirname, 'render.sh'), [OUT, pdf], { stdio: 'ignore' });
  return execFileSync(PY, [path.join(__dirname, 'pdf_pages.py'), pdf], { maxBuffer: 1 << 26 })
    .toString().trim().split('\n').map(l => md.squash(l.split('\t').slice(1).join('\t')));
}

(async () => {
  console.log(`TOPSIS check vs app: 3 profiles × ${STU.length} students, max diff ${maxDiff.toExponential(1)}`);
  await write(null);
  const texts = pageTexts();
  const start = texts.findIndex(t => t.includes('BAB1.PENDAHULUAN') && !t.includes('DAFTARISI'));
  const { toc, figs, tabs } = collect();
  const pages = {};
  let cursor = start;
  for (const e of toc) {
    for (let k = cursor; k < texts.length; k++) if (texts[k].includes(md.squash(e.title))) { pages[e.title] = String(k - start + 1); cursor = k; break; }
  }
  for (const e of [...figs, ...tabs]) {
    // the caption itself, not an in-text mention like "ada pada Tabel 15."
    const full = md.squash(e.title).slice(0, 28), key = md.squash(e.title.split('.')[0] + '.');
    let k = texts.findIndex((t, i) => i >= start && t.includes(full));
    if (k < 0) k = texts.findIndex((t, i) => i >= start && t.includes(key));
    if (k >= 0) pages[e.title] = String(k - start + 1);
  }
  await write(pages);
  console.log(`cover + front matter: ${start} pages; body: ${texts.length - start} pages`);
  const missing = [...toc, ...figs, ...tabs].filter(e => !pages[e.title]).map(e => e.title);
  if (missing.length) console.warn('page not found:', missing);
  console.log('->', OUT);
})();
