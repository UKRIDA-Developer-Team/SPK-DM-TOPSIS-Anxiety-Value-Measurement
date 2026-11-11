"""Weekly deck 11 November 2026 on the Slidesgo "Anxiety Disorder" template.

Same 16 messages as build_minggu11.js, filled into the template's own slides so its fonts, colours and
illustrations stay as designed. Unused template slides are dropped; the "Thanks!" slide with the Slidesgo
credits is kept (required by the free licence). Charts are native PowerPoint charts in the template palette
(the template's own charts are pictures). Numbers come from branch `mike` (47a7f46):
models/model_comparison.json and PPT-Doc_CRISP-DM/fase1, fase2, fase5.
"[isi]" marks values the team fills in by hand (questionnaire target, responses so far, closing date).

    python build_minggu11_template.py        (needs python-pptx and Pillow)

The template itself is not in the repository (Slidesgo licence): download it as PowerPoint from
https://slidesgo.com/theme/anxiety-disorder and save it as deliverables/ppt/template/anxiety-disorder-slidesgo.pptx.
-> deliverables/ppt/Minggu-11-11-Progres-BU-DU-template.pptx
"""
import copy
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "ppt" / "template" / "anxiety-disorder-slidesgo.pptx"
SHOTS = ROOT / "ppt" / "minggu-11-11"
OUT = ROOT / "ppt" / "Minggu-11-11-Progres-BU-DU-template.pptx"
FILL = "[isi]"

# template palette (theme2) and fonts
NAVY, SALMON, SALMON_L, PEACH, BLUE, BLUE_L = "3B4C6D", "EE876D", "F2A38F", "FCC4B6", "6085CA", "B6DBF2"
BODY_FONT = "Krub"

def crops():
    """Portrait crops of the app screenshots, sized to the template's photo frames."""
    from PIL import Image
    drawer, kelas = SHOTS / "app_drawer_portrait.png", SHOTS / "app_kelas_portrait.png"
    src = Image.open(SHOTS / "app_siswa.png")                        # 2800x1720, drawer at x >= 1920
    src.crop((1920, 0, 2800, round(880 / (3.08 / 4.40)))).save(drawer)
    k = Image.open(SHOTS / "app_kelas.png")
    k.crop((0, 0, round(k.height * 4.86 / 5.32), k.height)).save(kelas)


if not TEMPLATE.exists():
    raise SystemExit(f"Template missing: download 'Anxiety Disorder' (PowerPoint) from "
                     f"https://slidesgo.com/theme/anxiety-disorder to {TEMPLATE}")
crops()
prs = Presentation(TEMPLATE)
T = {i + 1: s for i, s in enumerate(prs.slides)}          # template slides by their original number

# new order: template slide numbers, one per deck slide (17 = credits / thanks)
ORDER = [1, 4, 16, 15, 17, 19, 8, 5, 13, 12, 24, 10, 25, 9, 22, 28, 31]


# ---------- helpers ----------

def shape(slide, sid):
    def walk(shapes):
        for s in shapes:
            if s.shape_id == sid:
                return s
            if s.shape_type == 6:
                hit = walk(s.shapes)
                if hit is not None:
                    return hit
    found = walk(slide.shapes)
    if found is None:
        raise KeyError(f"shape {sid} not on slide")
    return found


def put(slide, sid, *paras):
    """Replace a shape's text paragraph by paragraph, keeping each paragraph's first-run formatting."""
    tf = shape(slide, sid).text_frame
    body = tf._txBody
    ps = body.findall(qn("a:p"))
    while len(ps) < len(paras):                    # clone the last paragraph for extra lines
        body.append(copy.deepcopy(ps[-1]))
        ps = body.findall(qn("a:p"))
    for p in ps[len(paras):]:
        body.remove(p)
    for p, text in zip(body.findall(qn("a:p")), paras):
        runs = p.findall(qn("a:r"))
        for extra in runs[1:] + p.findall(qn("a:br")):
            p.remove(extra)
        if runs:
            runs[0].find(qn("a:t")).text = text
        else:
            r = p.makeelement(qn("a:r"), {})
            t = r.makeelement(qn("a:t"), {})
            t.text = text
            r.append(t)
            end = p.find(qn("a:endParaRPr"))
            (end.addprevious(r) if end is not None else p.append(r))


def remove(slide, *sids):
    for sid in sids:
        el = shape(slide, sid)._element
        el.getparent().remove(el)


def replace_picture(slide, sid, image):
    old = shape(slide, sid)
    x, y, w, h = old.left, old.top, old.width, old.height
    old._element.getparent().remove(old._element)
    slide.shapes.add_picture(str(image), x, y, w, h)


def place(slide, sid, x=None, w=None, y=None):
    sh = shape(slide, sid)
    if x is not None:
        sh.left = Inches(x)
    if w is not None:
        sh.width = Inches(w)
    if y is not None:
        sh.top = Inches(y)


def font_size(slide, sid, pt):
    for p in shape(slide, sid).text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(pt)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def num(v, digits):
    return f"{v:.{digits}f}".replace(".", ",").replace("-", "−")


def bar_chart(slide, x, y, w, h, labels, values, colors, digits, vmin=None, vmax=None):
    data = CategoryChartData()
    data.categories = labels
    data.add_series("nilai", values)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), data)
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name, ch.font.size, ch.font.color.rgb = BODY_FONT, Pt(10), RGBColor.from_string(NAVY)
    plot = ch.plots[0]
    plot.gap_width = 45
    plot.vary_by_categories = False
    cat, val = ch.category_axis, ch.value_axis
    cat.reverse_order = True                        # first category on top
    cat.format.line.color.rgb = RGBColor.from_string(NAVY)
    cat.has_major_gridlines = False
    val.visible = False
    val.has_major_gridlines = False
    if vmin is not None:
        val.minimum_scale = vmin
    if vmax is not None:
        val.maximum_scale = vmax
    ser = plot.series[0]
    ser.invert_if_negative = False
    for i, (v, c) in enumerate(zip(values, colors)):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(c)
        lab = pt.data_label
        lab.has_text_frame = True
        lab.text_frame.text = num(v, digits)
        lab.position = XL_LABEL_POSITION.OUTSIDE_END
        run = lab.text_frame.paragraphs[0].runs[0]
        run.font.size, run.font.name = Pt(10), BODY_FONT
        run.font.color.rgb = RGBColor.from_string(NAVY)
    return gf


def ring(slide, pie_sid, fraction):
    """The template's progress rings: a white pie over a coloured disc; its sweep is the value."""
    end = round(((270 + 360 * fraction) % 360) * 60000)
    gds = shape(slide, pie_sid)._element.findall(".//" + qn("a:gd"))
    for gd in gds:
        if gd.get("name") == "adj1":
            gd.set("fmla", "val 16200000")
        elif gd.get("name") == "adj2":
            gd.set("fmla", f"val {end}")


def recolor(slide, sid, hexcolor):
    s = shape(slide, sid)
    s.fill.solid()
    s.fill.fore_color.rgb = RGBColor.from_string(hexcolor)


# ---------- 1 cover (t1) ----------
s = T[1]
put(s, 345, "Progres", "minggu ini")
font_size(s, 345, 44)
put(s, 346, "& kembali ke dasar: business dan data understanding")
notes(s, "Pembukaan (±30 detik). Dua bagian: (1) apa yang kami kerjakan minggu ini, (2) kembali ke dasar: "
         "memastikan pemahaman masalah (BU) dan data (DU) sudah benar sebelum data riil masuk.")

# ---------- 2 this week (t4) ----------
s = T[4]
put(s, 394, "Ringkasan minggu ini")
items = [(401, 403, 402, "Kuesioner", "Disetujui & mulai disebar"),
         (404, 406, 405, "5 algoritma", "RF tetap dipakai, selisih 0,006"),
         (407, 409, 408, "Stabilitas bobot", "99,1% label tetap (±10%)"),
         (395, 397, 396, "Keadilan gender", "Selisih MAE hanya 0,034"),
         (398, 400, 399, "Siap data riil", "Cek kualitas + 7 strategi latih ulang"),
         (410, 412, 411, "Dokumen sinkron", "CRISP-DM, laporan DM, 63/63 tes")]
for i, (n_id, t_id, d_id, t, d) in enumerate(items, 1):
    put(s, n_id, str(i)); put(s, t_id, t); put(s, d_id, d)
notes(s, "Ringkasan (±1 menit). Kabar utama: kuesioner sudah disetujui dan mulai disebar; survei belum ditutup, "
         "jadi belum ada hasil data riil. Poin 2–6 (commit 47a7f46, branch mike) menyiapkan pengolahan data riil.")

# ---------- 3 data collection (t16 big number) ----------
s = T[16]
put(s, 701, FILL)
put(s, 702, f"respons kuesioner sudah masuk. Izin keluar minggu ini; survei masih berjalan (target {FILL}, ditutup {FILL})")
notes(s, "Pengumpulan data (±1,5 menit). Isi angka [isi] sebelum presentasi; bila belum pasti, katakan 'pengumpulan "
         "masih berjalan'. Tahap: disusun → disetujui → disebar (sekarang) → ditutup → diolah. Privasi: nama, "
         "sekolah dan tanggal lahir dibuang saat impor; ekspor mentah tidak masuk repositori.")

# ---------- 4 five algorithms (t15) ----------
s = T[15]
put(s, 685, "Perbandingan 5 algoritma")
put(s, 687, "MAE uji, makin kecil makin baik")
place(s, 687, x=0.75, w=4.95, y=1.2)
remove(s, 684, 686)
algos = [("Baseline", 1.217, PEACH), ("Decision tree", 0.821, BLUE_L), ("Random forest", 0.766, SALMON),
         ("Regresi linear", 0.760, BLUE_L), ("Gradient boosting", 0.760, BLUE_L)]
bar_chart(s, 0.75, 1.55, 4.95, 3.3, [a[0] for a in algos], [a[1] for a in algos], [a[2] for a in algos], 3,
          vmin=0, vmax=1.45)
put(s, 692, "Hampir setara"); put(s, 691, "RF 0,766 vs terbaik 0,760")
put(s, 694, "Tetap RF"); put(s, 693, "Non-linear & faktornya bisa dijelaskan")
put(s, 696, "Diulang"); put(s, 695, "Setelah survei ditutup, di data riil")
notes(s, "Perbandingan algoritma (±1,5 menit). Jujur: regresi linear dan gradient boosting sedikit lebih baik di data "
         "Kaggle, tetapi selisihnya 0,006 MAE. Semua R² ≈ 0,60, jauh di atas baseline (MAE 1,217). Data Kaggle "
         "sintetis dan cenderung linear; data riil belum tentu. Sumber: models/model_comparison.json.")

# ---------- 5 stable and fair (t17 key numbers) ----------
s = T[17]
put(s, 721, "Stabil terhadap bobot, adil antar gender")
put(s, 726, "99,1%"); put(s, 727, "label saran tetap, bobot diubah acak ±10%")
put(s, 723, "98,3%"); put(s, 724, "tetap saat bobot ±20%")
put(s, 728, "0,034"); put(s, 729, "selisih MAE gender")
notes(s, "Stabilitas & keadilan (±1,5 menit). Bobot diubah acak 100× pada 20.000 data referensi: 99,1% label tetap "
         "(±10%), 98,3% (±20%); kelompok Konseling tetap 97,8%; satu bobot digeser ±10% mengubah ≤ 0,9% saran. "
         "Target S1 ≥ 90% tercapai. Keadilan (4.000 data uji): MAE female 0,783, male 0,749, other 0,758; sebaran "
         "saran hampir sama. Sumber: fase5-evaluation.md §3.2 dan §4.")

# ---------- 6 ranking matches measured anxiety (t19 rings) ----------
s = T[19]
put(s, 757, "Peringkat sejalan dengan kecemasan")
put(s, 751, "0,71"); put(s, 753, "Korelasi"); put(s, 752, "skor TOPSIS vs kecemasan terukur")
put(s, 748, "61%"); put(s, 750, "Tertangkap"); put(s, 749, "siswa paling cemas masuk 20% teratas")
put(s, 754, "7/8"); put(s, 756, "Arah sesuai"); put(s, 755, "kriteria sejalan; C2 nilai rapor lemah")
ring(s, 740, 0.71); ring(s, 746, 0.61); ring(s, 743, 7 / 8)
notes(s, "Validasi (±1,5 menit, 2.000 data uji). TOPSIS tidak pernah melihat skor kecemasan asli, tetapi urutannya "
         "berkorelasi 0,71 (Spearman) dengan kecemasan terukur; 61% siswa paling cemas masuk 20% teratas, tiga kali "
         "lipat pemilihan acak (20%). Bobot berbasis data: ρ 0,74, tertangkap 59%, jadi bawaan tetap sama rata. "
         "Arah kriteria: 7 dari 8 sesuai; C2 nilai rapor lemah (ρ +0,05), dicek ulang pada data SMA.")

# ---------- 7 ready for real data (t8) ----------
s = T[8]
put(s, 478, "Siap mengolah data riil")
put(s, 481, "Cek kualitas"); put(s, 480, "Duplikat, straight-lining, alpha")
put(s, 483, "Latih ulang"); put(s, 482, "11 fitur; pilih 1 dari 7 strategi")
put(s, 485, "Evaluasi"); put(s, 484, "Ukur D4, perbarui aplikasi")
replace_picture(s, 479, SHOTS / "app_drawer_portrait.png")
notes(s, "Kesiapan data riil (±1,5 menit). Kode sudah ada dan diuji dengan kuesioner sintetis: "
         "scripts/inspect_questionnaire.py lalu scripts/train_model.py --stage real. Strategi: S0 tanpa latih ulang, "
         "S1 hanya data riil, S2 gabungan (bobot data riil 1/10/50), S3 menambah pohon (200/600); dipilih MAE validasi "
         "silang terendah. Gambar: panel siswa di aplikasi (branch mike).")

# ---------- 8 section divider (t5) ----------
s = T[5]
put(s, 422, "Kembali ke dasar")
put(s, 423, "2")
put(s, 424, "Business & data understanding sebelum data riil masuk")
notes(s, "Peralihan (±15 detik). Bagian 2: Business Understanding lalu Data Understanding.")

# ---------- 9 BU: problem (t13) ----------
s = T[13]
put(s, 629, "Masalahnya nyata dan terukur")
for t_id, d_id, t, d in [(631, 630, "1 dari 7", "remaja punya gangguan mental"),
                         (633, 632, "±1 dari 3", "remaja Indonesia; cemas terbanyak"),
                         (635, 634, "2,6%", "yang mengakses layanan"),
                         (637, 636, "1 : 150", "rasio guru BK : siswa"),
                         (639, 638, "Reaktif", "bertindak setelah gejala"),
                         (641, 640, "Subjektif", "tanpa kriteria tertulis")]:
    put(s, t_id, t); put(s, d_id, d)
notes(s, "Masalah (±1,5 menit). Baris atas: kebutuhannya besar (WHO 2025; I-NAMHS 2022). Baris bawah: kenapa cara "
         "sekarang tidak cukup (rasio guru BK, Permendikbud 2014; reaktif; subjektif). Karena itu guru BK perlu alat "
         "untuk memutuskan siapa didahulukan.")

# ---------- 10 BU: who decides what (t12 timeline) ----------
s = T[12]
put(s, 597, "Siapa memutuskan apa")
for lab_id, n in [(616, "1"), (617, "2"), (618, "3"), (624, "4")]:
    put(s, lab_id, n)
put(s, 622, "Random forest"); put(s, 619, "Perkiraan kecemasan → C3")
put(s, 601, "TOPSIS"); put(s, 598, "8 kriteria → urutan siswa")
put(s, 621, "Aturan saran"); put(s, 620, "Area menonjol → saran; rujukan ≥ 4,53")
place(s, 622, x=0.77, w=2.13); place(s, 621, x=4.99, w=2.13)
put(s, 599, "Guru BK"); put(s, 600, "Membaca alasan, lalu memutuskan")
notes(s, "Siapa memutuskan apa (±1,5 menit). Alternatif TOPSIS adalah siswa, bukan 5 jenis penanganan. Penanganan "
         "(Konseling, Olahraga, Belajar, Tidur, Chill + rujukan) dipilih aturan setelah TOPSIS. Sistem menyarankan; "
         "guru BK yang memutuskan. Hasil adalah alat skrining, bukan diagnosis.")

# ---------- 11 BU: success criteria (t24 two lists) ----------
s = T[24]
put(s, 881, "Kriteria keberhasilan")
d_rows = ["D1 Lebih baik dari baseline: MAE 0,766 vs 1,217 ✓", "D2 R² ≥ 0,60: 0,601 ✓",
          "D3 Faktor dominan masuk akal: stres, kelelahan ✓", "D4 Lebih baik di data riil SMA: menunggu"]
s_rows = ["S1 ≥ 90% label tetap (bobot ±10%): 99,1% ✓", "S2 Setiap saran dapat dijelaskan ✓",
          "S3 Siswa berisiko tinggi dirujuk (≥ 4,53) ✓", "S4 Skor kebergunaan ≥ 4: menunggu uji guru BK"]
for tbl_id, rows in [(883, d_rows), (885, s_rows)]:
    tbl = shape(s, tbl_id).table
    for r, text in zip(tbl.rows, rows):
        cell = r.cells[0]
        for p in cell.text_frame.paragraphs:
            runs = p.runs
            if runs:
                runs[0].text = text
                for extra in runs[1:]:
                    extra._r.getparent().remove(extra._r)
remove(s, 886, 887, 888, 891, 892)                                   # "don't / do" icons don't apply here
notes(s, "Kriteria keberhasilan (±1 menit). Kiri: data mining (D), kanan: SPK (S). Enam tercapai pada data Kaggle; "
         "D4 menunggu survei ditutup, S4 menunggu uji pengguna dengan guru BK setelah model dilatih ulang. "
         "Sumber: fase1-business-understanding.md §5.")

# ---------- 12 DU: two sources (t10 2x2) ----------
s = T[10]
put(s, 527, "Dua sumber data, dua peran")
put(s, 529, "Kaggle"); put(s, 526, "20.000 baris; mahasiswa; sintetis?")
put(s, 530, "Kuesioner"); put(s, 533, f"{FILL} respons; siswa SMA; berjalan")
put(s, 528, "Pralatih"); put(s, 532, "Latih 16.000, uji 4.000")
put(s, 531, "Latih ulang"); put(s, 534, "Uji D4; data rahasia")
notes(s, "Sumber data (±1 menit). Kaggle (student-mental-health-and-burnout) besar tetapi bukan populasi sasaran; "
         "kuesioner sesuai sasaran tetapi kecil. Karena itu model dilatih dulu di Kaggle, lalu disesuaikan. "
         "Data kuesioner tidak masuk repositori. Sumber: fase2-data-understanding.md §1.")

# ---------- 13 DU: data dictionary (t25 table) ----------
s = T[25]
put(s, 901, "Kamus data")
remove(s, 903, 904, 905, 906, 907, 910, 913, 916, 919, 922, 925, 928, 931, 934, 937, 940, 943, 950, 953, 959)
gf = shape(s, 902)
tbl = gf.table
rows = [["Kolom Kaggle", "Rata-rata", "Peran", "Arah"],
        ["anxiety_score", "3,01 / 10", "target → C3", "benefit"],
        ["study_hours_per_day", "5,03 jam", "C1", "benefit"],
        ["academic_performance", "71,10", "C2", "cost"],
        ["sleep_hours", "6,50 jam", "C4", "cost"],
        ["physical_activity", "3,02 hari", "C5", "cost"],
        ["financial_stress", "5,00 / 10", "C6", "benefit"],
        ["family_expectation", "6,00 / 10", "C7", "benefit"],
        ["burnout_score", "1,79 / 10", "C8", "benefit"]]
tr_list = tbl._tbl.findall(qn("a:tr"))
while len(tr_list) < len(rows):
    tbl._tbl.append(copy.deepcopy(tr_list[-1]))
    tr_list = tbl._tbl.findall(qn("a:tr"))
row_h = Emu(Inches(0.33))
for r_i, (tr, vals) in enumerate(zip(tbl.rows, rows)):
    tr.height = row_h
    for c_i, v in enumerate(vals):
        cell = tr.cells[c_i]
        p = cell.text_frame.paragraphs[0]
        for extra in cell.text_frame.paragraphs[1:]:
            extra._p.getparent().remove(extra._p)
        if p.runs:
            p.runs[0].text = v
            for extra in p.runs[1:]:
                extra._r.getparent().remove(extra._r)
        else:
            p.add_run().text = v
        p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
        for run in p.runs:
            run.font.size = Pt(11)
            run.font.name = BODY_FONT
            run.font.color.rgb = RGBColor.from_string(NAVY)
            run.font.bold = r_i == 0
widths = [Inches(3.3), Inches(1.5), Inches(1.7), Inches(1.4)]
for col, w in zip(tbl.columns, widths):
    col.width = w
gf.left, gf.top = Inches(0.78), Inches(1.15)
tb = s.shapes.add_textbox(Inches(0.78), Inches(4.6), Inches(8.44), Inches(0.5))
tb.text_frame.word_wrap = True
tb.text_frame.text = ("Hanya fitur model (bukan kriteria): stress_level, exam_pressure, age, gender. "
                      "Dibuang: mental_health_index, depression_score, dropout_risk, risk_level (kebocoran label); "
                      "social_support, screen_time, internet_usage, academic_year (tidak relevan)")
for r in tb.text_frame.paragraphs[0].runs:
    r.font.size, r.font.name, r.font.color.rgb = Pt(9), BODY_FONT, RGBColor.from_string(NAVY)
notes(s, "Kamus data (±1,5 menit). 20 kolom Kaggle: 11 fitur model, 1 target, 8 dibuang. 0 nilai hilang, 0 duplikat "
         "pada sampel 20.000. Kebocoran label = variabel hasil yang ikut 'membocorkan' target. Sumber: "
         "fase2-data-understanding.md §2.")

# ---------- 14 DU: what the data says (t9) ----------
s = T[9]
put(s, 507, "Apa kata data")
put(s, 508, "Korelasi dengan kecemasan (r)")
place(s, 508, x=4.25, w=4.9)
remove(s, 506, 509, 519, 520, 521)
corr = [("Stres", 0.761, SALMON), ("Kelelahan", 0.674, SALMON), ("Finansial", 0.360, PEACH), ("Ujian", 0.351, PEACH),
        ("Jam belajar", 0.272, PEACH), ("Keluarga", 0.260, PEACH), ("Nilai rapor", 0.056, BLUE),
        ("Olahraga", -0.122, BLUE_L), ("Tidur", -0.205, BLUE_L)]
bar_chart(s, 4.25, 1.7, 4.9, 3.3, [c[0] for c in corr], [c[1] for c in corr], [c[2] for c in corr], 2,
          vmin=-0.45, vmax=0.95)
put(s, 511, "Stres, kelelahan"); put(s, 510, "r 0,76 dan 0,67: dominan")
put(s, 513, "Tidur, olahraga"); put(s, 512, "Negatif: cukup = lebih tenang")
put(s, 515, "Nilai rapor"); put(s, 514, "r 0,06: hampir tak berkaitan")
for sid in (511, 510, 513, 512, 515, 514):
    place(s, sid, x=0.6, w=3.02)
recolor(s, 516, SALMON); recolor(s, 517, BLUE_L); recolor(s, 518, BLUE)
notes(s, "Apa kata data (±1,5 menit). Korelasi Pearson pada 20.000 baris Kaggle. Stres dan kelelahan sejalan dengan "
         "feature importance RF (0,451 dan 0,309). Nilai rapor hampir tak berkaitan, sama dengan temuan C2 'lemah'. "
         "Data Kaggle kemungkinan sintetis dan dari mahasiswa, jadi semua pola dicek ulang pada siswa SMA. "
         "Sumber: fase2-data-understanding.md §2.1.")

# ---------- 15 DU: questionnaire → features (t22) ----------
s = T[22]
put(s, 799, "Dari jawaban ke fitur: tingkat stres")
put(s, 830, "Banyak tugas"); put(s, 829, "Sering (4 dari 5) → 0,75")
put(s, 833, "Waktu kurang"); put(s, 832, "Jarang (2 dari 4) → 0,33")
put(s, 837, "Tugas terlambat"); put(s, 836, "Tidak pernah (1 dari 4) → 0,00")
put(s, 840, "Belajar larut"); put(s, 839, "2–3 kali (3 dari 4) → 0,67")
for sid in (830, 833):
    place(s, sid, x=0.3, w=2.5)
for sid in (837, 840):
    place(s, sid, w=2.5)
tb = s.shapes.add_textbox(Inches(1.5), Inches(4.55), Inches(7.0), Inches(0.4))
tb.text_frame.text = "stress_level = rata-rata × 10 = 4,4 / 10 (proksi beban akademik)"
p = tb.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
for r in p.runs:
    r.font.size, r.font.name, r.font.bold = Pt(12), BODY_FONT, True
    r.font.color.rgb = RGBColor.from_string(NAVY)
notes(s, "Kuesioner → fitur (±1,5 menit). Tiap jawaban diubah ke 0–1 ((kode − 1)/(jumlah tingkat − 1)), dirata-rata, "
         "lalu dikali 10 agar sejajar dengan skala Kaggle. Pemetaan lain: jam belajar, tidur, nilai rapor, hari "
         "olahraga diisi langsung; ekspektasi keluarga 2 butir; kelelahan 3 butir; tekanan finansial dari uang saku "
         "(dibalik); target dari 5 butir psikologis. Data pribadi dibuang. Jawaban contoh adalah ilustrasi.")

# ---------- 16 next steps (t28) ----------
s = T[28]
put(s, 1052, "Langkah berikutnya")
put(s, 1053, f"Survei ditutup (target {FILL} respons, {FILL}),",
    "lalu:",
    "Cek reliabilitas, terutama ekspektasi keluarga",
    "Cek ulang pola data pada siswa SMA",
    "Latih ulang, ukur D4, ulangi perbandingan algoritma",
    "Konsultasi psikolog & uji aplikasi dengan guru BK (S4)")
replace_picture(s, 1054, SHOTS / "app_kelas_portrait.png")
notes(s, "Penutup (±1,5 menit). Uji coba pipeline pada kuesioner SINTETIS (n 250), hanya menguji kode: Cronbach's "
         "alpha kecemasan 0,84, stres 0,73, kelelahan 0,64, keluarga 0,25. Konstruk keluarga hanya 2 butir sehingga "
         "alpha-nya rawan rendah; bila tetap rendah di data riil, pertimbangkan butir tunggal atau menambah butir. "
         "Gambar: daftar prioritas kelas di aplikasi.")

# ---------- 17 thanks + credits (t31, required by the Slidesgo licence) ----------
s = T[31]
put(s, 1082, "Terima kasih!")
put(s, 1083, "Ada pertanyaan?")
notes(s, "Slide ini wajib dipertahankan (atribusi Slidesgo untuk pengguna gratis).")

# ---------- reorder and drop unused template slides ----------
lst = prs.slides._sldIdLst
ids = list(lst)
keep = [ids[n - 1] for n in ORDER]
for el in ids:
    lst.remove(el)
for el in keep:
    lst.append(el)
for el in ids:
    if el not in keep:
        prs.part.drop_rel(el.rId)

prs.save(OUT)
print("wrote", OUT)
