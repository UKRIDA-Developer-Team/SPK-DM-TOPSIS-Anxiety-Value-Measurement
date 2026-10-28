// Proposal PKM-KC 2026 (format: PKM-KC-2026 panduan, "Sistematika Penulisan Proposal").
// -> deliverables/pkm/Proposal-PKM-KC-TOPSIS.docx
// Two passes: build, render to PDF (render.sh), read the page of every heading/caption, rebuild the lists.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle, ShadingType,
  AlignmentType, LevelFormat, ImageRun, PageBreak, Header, Footer, PageNumber, NumberFormat, TabStopType, Tab,
  HeadingLevel, VerticalAlign, HighlightColor,
} = require('docx');
const { MEMBERS } = require('./team');
const C = require('./pkm_content');

const ROOT = path.resolve(__dirname, '..');
const FIG = path.join(ROOT, 'pkm', 'figures');
const OUT = path.join(ROOT, 'pkm', 'Proposal-PKM-KC-TOPSIS.docx');

const FONT = 'Times New Roman';
const PAGE_W = 11906, PAGE_H = 16838;
const M = { left: 2268, right: 1701, top: 1701, bottom: 1701 };   // 4 cm / 3 cm
const CW = PAGE_W - M.left - M.right;                              // 7937 DXA content width
const LINE = 276;                                                   // 1.15 spacing

// ---------- inline markup: **bold**, *italic*, _{sub}, ^{sup}, ⟦placeholder⟧ ----------
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]+\}|\^\{[^}]+\}|⟦[^⟧]*⟧)/g;
  let last = 0, m;
  const push = (t, o = {}) => t && out.push(new TextRun({ text: t, font: FONT, size: 24, ...base, ...o }));
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index));
    const t = m[0];
    if (t.startsWith('**')) out.push(...runs(t.slice(2, -2), { ...base, bold: true }));
    else if (t.startsWith('*')) out.push(...runs(t.slice(1, -1), { ...base, italics: true }));
    else if (t.startsWith('_{')) push(t.slice(2, -1), { subScript: true });
    else if (t.startsWith('^{')) push(t.slice(2, -1), { superScript: true });
    else push(t, { highlight: HighlightColor.YELLOW });
    last = m.index + t.length;
  }
  push(text.slice(last));
  return out;
}

const para = (text, o = {}) => new Paragraph({
  alignment: o.align || AlignmentType.JUSTIFIED,
  spacing: { line: LINE, after: o.after ?? 60, before: o.before ?? 0 },
  indent: o.indent,
  keepNext: o.keepNext,
  children: Array.isArray(text) ? text : runs(text, o.run),
  ...(o.numbering ? { numbering: o.numbering } : {}),
});

let listId = 0;
// Pass the same `instance` to continue one numbered list across interleaved equations.
const list = (items, kind = 'number', instance = ++listId) => {
  return items.map(t => para(t, { numbering: { reference: kind, level: 0, instance }, after: 30 }));
};

const h1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 120, after: 120, line: LINE }, keepNext: true,
  children: [new TextRun({ text: t, font: FONT, size: 24, bold: true })] });
const h2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 120, after: 60, line: LINE }, keepNext: true,
  children: [new TextRun({ text: t, font: FONT, size: 24, bold: true })] });
// "Start on a new page" instead of a hard break, so a page that is already full never yields an empty page.
const pageBreak = () => new Paragraph({ pageBreakBefore: true, spacing: { before: 0, after: 0, line: 240 },
  children: [new TextRun({ text: '', size: 2 })] });

// Centered equation with its number at the right margin.
const eq = (text, n) => new Paragraph({
  spacing: { line: LINE, before: 40, after: 40 },
  tabStops: [{ type: TabStopType.CENTER, position: Math.round(CW / 2) }, { type: TabStopType.RIGHT, position: CW }],
  children: [new TextRun({ children: [new Tab()], font: FONT }), ...runs(text), new TextRun({ children: [new Tab(), `(${n})`], font: FONT, size: 24 })],
});

const caption = text => {
  const [label, ...rest] = text.split('. ');
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 120, line: LINE }, keepNext: false,
    children: [new TextRun({ text: `${label}. `, font: FONT, size: 24, bold: true }), ...runs(rest.join('. '))] });
};
const tableCaption = text => {
  const [label, ...rest] = text.split('. ');
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60, line: LINE }, keepNext: true,
    children: [new TextRun({ text: `${label}. `, font: FONT, size: 24, bold: true }), ...runs(rest.join('. '))] });
};

function figure(file, widthCm) {
  const data = fs.readFileSync(path.join(FIG, file));
  const pw = data.readUInt32BE(16), ph = data.readUInt32BE(20);
  const width = Math.round(widthCm / 2.54 * 96);
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 0 }, keepNext: true,
    children: [new ImageRun({ type: 'png', data, transformation: { width, height: Math.round(width * ph / pw) },
      altText: { title: file, description: file, name: file } })] });
}

const border = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const borders = { top: border, bottom: border, left: border, right: border };
// rows: array of arrays of strings; widths in DXA summing to CW (or less, centered).
// keepTogether: every row but the last keeps with the next, so short tables never split across pages.
function table(rows, widths, { header = true, size = 22, align = [], keepTogether = true } = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: widths, alignment: AlignmentType.CENTER,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: header && i === 0, cantSplit: true,
      children: r.map((c, j) => new TableCell({
        borders, width: { size: widths[j], type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER,
        margins: { top: 40, bottom: 40, left: 90, right: 90 },
        shading: header && i === 0 ? { fill: 'D9E2F3', type: ShadingType.CLEAR, color: 'auto' } : undefined,
        children: String(c).split('\n').map(line => new Paragraph({
          alignment: header && i === 0 ? AlignmentType.CENTER : (align[j] || AlignmentType.LEFT),
          spacing: { line: 240, after: 0 }, keepNext: keepTogether && i < rows.length - 1,
          children: runs(line, { size, bold: header && i === 0 ? true : undefined }),
        })),
      })),
    })),
  });
}

// ---------- front matter: lists with dot leaders ----------
const tocLine = (title, page, indent = 0, bold = false) => new Paragraph({
  spacing: { line: LINE, after: 20 }, indent: { left: indent },
  tabStops: [{ type: TabStopType.RIGHT, position: CW, leader: 'dot' }],
  children: [new TextRun({ text: title, font: FONT, size: 24, bold }), new TextRun({ children: [new Tab(), page], font: FONT, size: 24 })],
});
const centeredTitle = t => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200, line: LINE },
  children: [new TextRun({ text: t, font: FONT, size: 24, bold: true })] });

function frontMatter(pages) {
  const pg = k => pages[k] || '00';
  const out = [centeredTitle('DAFTAR ISI')];
  out.push(tocLine('DAFTAR ISI', 'i'), tocLine('DAFTAR GAMBAR', 'ii'), tocLine('DAFTAR TABEL', 'ii'), tocLine('DAFTAR LAMPIRAN', 'ii'));
  for (const e of C.toc) out.push(tocLine(e.title, pg(e.title), e.level === 2 ? 400 : 0));
  out.push(pageBreak(), centeredTitle('DAFTAR GAMBAR'));
  for (const f of C.figures) out.push(tocLine(f, pg(f)));
  out.push(new Paragraph({ spacing: { after: 200 }, children: [] }), centeredTitle('DAFTAR TABEL'));
  for (const t of C.tables) out.push(tocLine(t, pg(t)));
  out.push(new Paragraph({ spacing: { after: 200 }, children: [] }), centeredTitle('DAFTAR LAMPIRAN'));
  for (const l of C.lampiran) out.push(tocLine(l, pg(l)));
  return out;
}

// ---------- body from pkm_content.js blocks ----------
const H = { para, list, h1, h2, eq, caption, tableCaption, figure, table, pageBreak, CW, runs, AlignmentType };

async function build(pages) {
  listId = 0;
  const doc = new Document({
    creator: 'Kelompok 2', title: C.JUDUL,
    styles: {
      default: { document: { run: { font: FONT, size: 24 }, paragraph: { spacing: { line: LINE } } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
          run: { font: FONT, size: 24, bold: true, color: '000000' }, paragraph: { outlineLevel: 0 } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
          run: { font: FONT, size: 24, bold: true, color: '000000' }, paragraph: { outlineLevel: 1 } },
      ],
    },
    numbering: { config: [
      { reference: 'number', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 400, hanging: 400 } } } }] },
      { reference: 'bullet', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 400, hanging: 400 } } } }] },
      { reference: 'letter', levels: [{ level: 0, format: LevelFormat.LOWER_LETTER, text: '%1.', alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 400, hanging: 400 } } } }] },
    ] },
    sections: [
      { // i, ii, ... bottom right
        properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { ...M, header: 851, footer: 851 },
          pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } },
        footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
          children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 24 })] })] }) },
        children: frontMatter(pages),
      },
      { // 1, 2, ... top right, starting at Bab 1
        properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { ...M, header: 851, footer: 851 },
          pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } },
        headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
          children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 24 })] })] }) },
        footers: { default: new Footer({ children: [new Paragraph({ children: [] })] }) },
        children: C.body(H, MEMBERS),
      },
    ],
  });
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, await Packer.toBuffer(doc));
}

// Page of each heading/caption: first page (after the front matter) with a line starting with it.
function locate(pdf) {
  const text = execFileSync('pdftotext', ['-layout', pdf, '-']).toString();
  const pages = text.split('\f').map(p => p.split('\n').map(l => l.trim().replace(/\s+/g, ' ')));
  const first = pages.findIndex(lines => lines.some(l => l === C.toc[0].title));
  const keys = [...C.toc.map(e => e.title), ...C.figures, ...C.tables, ...C.lampiran];
  const found = {};
  for (const k of keys) {
    const probe = k.replace(/\s+/g, ' ').slice(0, 35);
    for (let i = first; i < pages.length; i++) {
      if (pages[i].some(l => l.startsWith(probe) && !/\.{4,}/.test(l))) { found[k] = String(i - first + 1); break; }
    }
  }
  return { found, first, total: pages.length };
}

(async () => {
  await build({});
  const pdf = path.join(os.tmpdir(), `pkm-${process.pid}.pdf`);
  execFileSync(path.join(__dirname, 'render.sh'), [OUT, pdf], { stdio: 'ignore' });
  const { found } = locate(pdf);
  await build(found);
  execFileSync(path.join(__dirname, 'render.sh'), [OUT, pdf], { stdio: 'ignore' });
  const check = locate(pdf);
  const missing = Object.keys({ ...Object.fromEntries([...C.toc.map(e => e.title), ...C.figures, ...C.tables, ...C.lampiran].map(k => [k, 1])) })
    .filter(k => !check.found[k]);
  if (missing.length) console.warn('Not located:', missing);
  const core = Number(check.found['LAMPIRAN']) - 1;
  console.log(`-> ${OUT}\n   front matter: ${check.first} pages · inti (Bab 1–Daftar Pustaka): ${core} halaman (maks 10) · total ${check.total} halaman`);
  fs.copyFileSync(pdf, OUT.replace(/\.docx$/, '.preview.pdf'));
})();
