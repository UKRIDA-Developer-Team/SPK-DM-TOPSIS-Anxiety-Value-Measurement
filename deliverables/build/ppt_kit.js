// Shared look for every deck (final presentation and weekly CRISP-DM decks).
const fs = require('fs');
const path = require('path');

const C = { deep: '0F4C5C', teal: '1B7A8C', mint: 'D8EFEC', ice: 'F2F8F7', coral: 'E36414', ink: '1E2A30', mute: '5F6F75', white: 'FFFFFF', line: 'C9DAD7', grey: 'B8C4C2' };
const H = 'Cambria', B = 'Calibri', MONO = 'Consolas';
const W = 13.33;

function kit(pres, footerText) {
  const k = { C, H, B, MONO, W };
  k.title = (slide, text, sub) => {
    slide.addText(text, { x: 0.6, y: 0.35, w: W - 1.2, h: 0.8, fontFace: H, fontSize: 34, bold: true, color: C.deep, margin: 0, isTextBox: true });
    if (sub) slide.addText(sub, { x: 0.6, y: 1.12, w: W - 1.2, h: 0.45, fontFace: B, fontSize: 16, color: C.mute, margin: 0, isTextBox: true });
  };
  k.badge = (slide, n, x, y, d = 0.55, fill = C.teal) => {
    slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
    slide.addText(String(n), { x, y, w: d, h: d, fontFace: B, fontSize: 18, bold: true, color: C.white, align: 'center', valign: 'middle', margin: 0, isTextBox: true });
  };
  k.card = (slide, x, y, w, h, fill = C.ice) => {
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: C.line, width: 0.75 } });
  };
  k.text = (slide, t, o) => slide.addText(t, { fontFace: B, fontSize: 15, color: C.ink, margin: 0, isTextBox: true, valign: 'top', ...o });
  k.bullets = (slide, items, o) => slide.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { fontFace: B, fontSize: 15, color: C.ink, paraSpaceAfter: 6, valign: 'top', isTextBox: true, ...o });
  k.img = (slide, file, x, y, w, maxH) => {
    const buf = fs.readFileSync(file);
    const pw = buf.readUInt32BE(16), ph = buf.readUInt32BE(20);
    let h = w * ph / pw;
    if (maxH && h > maxH) { h = maxH; w = h * pw / ph; }
    slide.addImage({ path: file, x, y, w, h, altText: path.basename(file) });
    return { w, h };
  };
  k.footer = (slide, n) => {
    slide.addText(footerText, { x: 0.6, y: 7.05, w: 8, h: 0.3, fontFace: B, fontSize: 10, color: C.mute, margin: 0, isTextBox: true });
    slide.addText(String(n), { x: W - 1.1, y: 7.05, w: 0.5, h: 0.3, fontFace: B, fontSize: 10, color: C.mute, align: 'right', margin: 0, isTextBox: true });
  };
  k.table = (slide, rows, o) => slide.addTable(rows.map((r, i) => r.map(c => ({ text: String(c), options: {
    bold: i === 0, color: i === 0 ? C.white : C.ink, fill: { color: i === 0 ? C.deep : (i % 2 ? C.ice : C.white) } } }))),
    { fontFace: B, fontSize: 12, border: { type: 'solid', pt: 0.5, color: C.line }, ...o });
  // A code excerpt in a light card; `label` names the file/cell it comes from.
  k.code = (slide, label, lines, x, y, w, h, fontSize = 11) => {
    k.card(slide, x, y, w, h, 'F7F9F9');
    slide.addText(label, { x: x + 0.15, y: y + 0.08, w: w - 0.3, h: 0.3, fontFace: B, fontSize: 11, bold: true, color: C.teal, margin: 0, isTextBox: true });
    slide.addText(lines.join('\n'), { x: x + 0.15, y: y + 0.42, w: w - 0.3, h: h - 0.5, fontFace: MONO, fontSize, color: C.ink, margin: 0, valign: 'top', isTextBox: true });
  };
  return k;
}

module.exports = { kit, C, H, B, W };
