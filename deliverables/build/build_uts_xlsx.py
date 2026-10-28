"""UTS SPK spreadsheet: the full TOPSIS calculation as traceable Excel formulas.

Input: deliverables/uts/uts_data.json (from uts_data.py). Output: deliverables/uts/Perhitungan-TOPSIS-SPK-Kecemasan.xlsx
Typed values are only: the student inputs, the RF prediction (the data-mining step cannot run in Excel),
the reference statistics of the 10,000-student population, the weights, the reference Counseling
thresholds, and the app's own results (for the check). Everything else is a formula that works in
Excel and Google Sheets.
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "deliverables" / "uts"
D = json.loads((OUT_DIR / "uts_data.json").read_text())
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT_DIR / "Perhitungan-TOPSIS-SPK-Kecemasan.xlsx"
sys.path.insert(0, str(Path(__file__).resolve().parent))
TEAM = json.loads((Path(__file__).resolve().parent / "team.json").read_text())

CRIT, ALTS, STU = D["criteria"], D["alternatives"], D["students"]
NC, NA, NS = len(CRIT), len(ALTS), len(STU)
CODES = [f"C{i + 1}" for i in range(NC)]
ACODES = [f"A{i + 1}" for i in range(NA)]
REF = D["reference"]

CRIT_INFO = {
    "study_hours_per_day": ("Jam belajar per hari", "Makin lama belajar, makin besar beban.", "Korelasi positif dengan kecemasan (r = 0,272)."),
    "academic_performance": ("Nilai rata-rata rapor", "Makin rendah nilai, makin besar kesulitan akademik.", "Kesulitan akademik adalah pemicu kecemasan."),
    "rf_anxiety_score": ("Prediksi skor kecemasan (Random Forest)", "Makin tinggi prediksi, makin urgen.", "Keluaran model data mining; inti masalah."),
    "sleep_hours": ("Jam tidur per malam", "Makin sedikit tidur, makin urgen.", "Korelasi negatif dengan kecemasan (r = -0,205)."),
    "physical_activity": ("Hari olahraga per minggu", "Makin jarang olahraga, makin urgen.", "Korelasi negatif dengan kecemasan (r = -0,122)."),
    "financial_stress": ("Tekanan finansial (0-10)", "Makin tinggi tekanan, makin urgen.", "Korelasi positif dengan kecemasan (r = 0,360)."),
    "family_expectation": ("Ekspektasi keluarga (0-10)", "Makin tinggi tuntutan, makin urgen.", "Korelasi positif dengan kecemasan (r = 0,260)."),
    "burnout_score": ("Skor kelelahan / burnout (0-10)", "Makin lelah, makin urgen.", "Korelasi kuat dengan kecemasan (r = 0,674)."),
}
ALT_INFO = {   # app label -> (nama, syarat aturan label, uraian)
    "Counseling": ("Konseling", "Ci >= ambang 20% teratas (persentil 80)", "Konseling individual dengan guru BK; rujukan profesional bila perlu."),
    "Exercise": ("Olahraga", "hari olahraga < Q1", "Program aktivitas fisik terjadwal."),
    "Study": ("Belajar", "jam belajar > Q3 atau nilai rapor < Q1", "Pelatihan manajemen waktu dan strategi belajar."),
    "Sleep": ("Tidur", "jam tidur < Q1", "Program perbaikan pola tidur (sleep hygiene)."),
    "Relaxation": ("Chill/Healing", "tidak ada syarat di atas yang terpenuhi", "Relaksasi dan wellness umum (prioritas rendah)."),
}
FEATURES = ["age", "gender", "study_hours_per_day", "academic_performance", "exam_pressure", "stress_level",
            "sleep_hours", "physical_activity", "financial_stress", "family_expectation", "burnout_score"]
FEAT_LABEL = {
    "age": "Usia", "gender": "Gender", "study_hours_per_day": "Jam belajar/hari", "academic_performance": "Nilai rapor",
    "exam_pressure": "Tekanan ujian", "stress_level": "Tingkat stres", "sleep_hours": "Jam tidur",
    "physical_activity": "Olahraga (hari/minggu)", "financial_stress": "Tekanan finansial",
    "family_expectation": "Ekspektasi keluarga", "burnout_score": "Burnout",
}
IDX = {c: j for j, c in enumerate(CRIT)}

# ---------- styles ----------
FONT = "Arial"
BLUE, GREEN, BLACK = "0000FF", "008000", "000000"
SUB_FILL = PatternFill("solid", fgColor="DCE6F2")
INPUT_FILL = PatternFill("solid", fgColor="FFFF00")
OK_FILL = PatternFill("solid", fgColor="C6EFCE")
BAD_FILL = PatternFill("solid", fgColor="FFC7CE")
BEST_FILL = PatternFill("solid", fgColor="FFE699")
thin = Side(style="thin", color="A6A6A6")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
NUM4, NUM6 = "0.0000", "0.000000"


def put(ws, ref, value, color=BLACK, bold=False, fmt=None, fill=None, wrap=False, align=None, size=10, italic=False):
    c = ws[ref]
    c.value = value
    c.font = Font(name=FONT, size=size, color=color, bold=bold, italic=italic)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if wrap or align:
        c.alignment = Alignment(wrap_text=wrap, horizontal=align, vertical="top" if wrap else None)
    return c


def header(ws, row, col, labels, fill=SUB_FILL):
    for k, text in enumerate(labels):
        put(ws, f"{L(col + k)}{row}", text, bold=True, fill=fill, wrap=True, align="center").border = BOX


def title(ws, text, sub=None):
    put(ws, "A1", text, bold=True, size=14, color="1F3864")
    if sub:
        put(ws, "A2", sub, italic=True, color="595959")


def boxed(ws, r0, r1, c0, c1):
    for r in range(r0, r1 + 1):
        for c in range(c0, c1 + 1):
            ws.cell(r, c).border = BOX


def note(ws, ref, text):
    ws[ref].comment = Comment(text, "Kelompok 2")


def widths(ws, spec):
    for col, w in spec.items():
        ws.column_dimensions[col].width = w


wb = Workbook()
members = ", ".join(f"{n} ({nim})" for n, nim in TEAM["members"])

# ======================= Petunjuk =======================
ws = wb.active
ws.title = "Petunjuk"
title(ws, "Perhitungan Metode TOPSIS - SPK Prioritas dan Rekomendasi Penanganan Kecemasan Siswa",
      f"{TEAM['group']} - Sistem Pendukung Keputusan, UKRIDA 2026. Spreadsheet ini mereplikasi perhitungan TOPSIS di aplikasi (app/spk/topsis.py).")
rows = [
    ("Anggota", members),
    ("Metode", "TOPSIS (Technique for Order Preference by Similarity to Ideal Solution) dengan normalisasi vektor dan populasi referensi."),
    ("Dua keputusan", "(1) Siapa ditangani lebih dulu: nilai preferensi Ci (kedekatan ke siswa paling urgen A+), diurutkan dari terbesar."),
    ("", "(2) Penanganan apa: aturan label berurutan - Ci di 20% teratas -> Konseling; selain itu area lemah pertama (Olahraga, Belajar, Tidur), sisanya Chill/Healing."),
    ("Alur sheet", "Kriteria -> Alternatif -> Bobot -> Data -> MatriksKeputusan -> Normalisasi -> Terbobot -> SolusiIdeal -> JarakPreferensi -> Label -> StudiKasus -> Rekomendasi -> Validasi"),
    ("", ""),
    ("Legenda warna", ""),
    ("Teks biru", "Nilai yang diketik (input): data siswa, prediksi RF dari aplikasi, statistik populasi referensi, bobot, ambang Konseling, hasil aplikasi untuk pembanding."),
    ("Teks hitam", "Rumus perhitungan di sheet yang sama."),
    ("Teks hijau", "Rumus yang mengambil nilai dari sheet lain."),
    ("Sel kuning", "Pilihan yang boleh diubah: profil bobot (Bobot!C3), siswa studi kasus (StudiKasus!C3), ambang aturan pengaman (Rekomendasi!C3)."),
    ("", ""),
    ("Rumus utama", ""),
    ("Normalisasi vektor", "r_ij = x_ij / sqrt(jumlah_i x_ij^2); x dibatasi ke rentang [min, maks] populasi referensi"),
    ("Matriks terbobot", "v_ij = w_j x r_ij"),
    ("Solusi ideal", "A+_j = maks v_j (benefit) atau min v_j (cost); A-_j = sebaliknya"),
    ("Jarak", "D+_i = sqrt(jumlah_j (v_ij - A+_j)^2);  D-_i = sqrt(jumlah_j (v_ij - A-_j)^2)"),
    ("Nilai preferensi", "Ci = D-_i / (D+_i + D-_i), 0..1; makin besar makin urgen"),
    ("Aturan label", "Ci >= persentil 80 populasi -> Konseling; olahraga < Q1 -> Olahraga; jam belajar > Q3 atau nilai < Q1 -> Belajar; tidur < Q1 -> Tidur; selain itu -> Chill/Healing"),
    ("Aturan pengaman", "Jika persentil prediksi kecemasan >= 90, rekomendasi akhir = Konseling + rujukan profesional."),
    ("", ""),
    ("Catatan", "Prediksi RF (kriteria C3) dihitung model Random Forest di aplikasi lalu disalin sebagai input (Data!N). Model RF tidak dapat dijalankan di Excel."),
    ("", f"Norma, min, maks, Q1, Q3, dan ambang persentil 80 diambil dari populasi referensi {D['reference_n']:,} siswa (sama dengan populasi notebook), bukan dari 10 siswa ini, agar hasil sama dengan aplikasi dan notebook."),
    ("", "Sheet Validasi membandingkan setiap Ci, D+, D-, dan label dengan keluaran aplikasi untuk profil bobot yang dipilih."),
]
for i, (k, v) in enumerate(rows):
    r = 4 + i
    put(ws, f"A{r}", k, bold=True)
    put(ws, f"B{r}", v, color=BLUE if k == "Teks biru" else GREEN if k == "Teks hijau" else BLACK,
        fill=INPUT_FILL if k == "Sel kuning" else None)
widths(ws, {"A": 22, "B": 140})

# ======================= Kriteria =======================
ws = wb.create_sheet("Kriteria")
title(ws, "Kriteria TOPSIS (C1-C8) dan statistik populasi referensi",
      "benefit = makin tinggi makin urgen; cost = makin rendah makin urgen. Urutan sama dengan notebook (langkah 3).")
header(ws, 4, 1, ["Kode", "Kolom data", "Nama kriteria", "Jenis", "Norma sqrt(jumlah x^2)", "Min", "Maks", "Q1", "Q3",
                  "Arti", "Dasar pemilihan"])
for j, c in enumerate(CRIT):
    r = 5 + j
    name, meaning, basis = CRIT_INFO[c]
    put(ws, f"A{r}", CODES[j], bold=True)
    put(ws, f"B{r}", c)
    put(ws, f"C{r}", name)
    put(ws, f"D{r}", D["criteria_type"][c], color=BLUE, align="center")
    for col, key in zip("EFGHI", ("norm", "min", "max", "q25", "q75")):
        put(ws, f"{col}{r}", REF[c][key], color=BLUE, fmt=NUM4)
    put(ws, f"J{r}", meaning, wrap=True)
    put(ws, f"K{r}", basis, wrap=True)
boxed(ws, 4, 4 + NC, 1, 11)
note(ws, "E4", "Sumber: app/models/rf_anxiety_model_metadata.json -> topsis_reference. Dihitung dari populasi 10.000 siswa (sampel RF notebook). C3 = statistik prediksi RF pada populasi itu.")
note(ws, "D4", "Sumber: app/spk/config.py -> CRITERIA_TYPE (sama dengan CRITERIA_CONFIG notebook).")
put(ws, "A14", "Jumlah kriteria", bold=True)
put(ws, "C14", f"=COUNTA(A5:A{4 + NC})", fmt="0")
put(ws, "A15", "Ukuran populasi referensi", bold=True)
put(ws, "C15", D["reference_n"], color=BLUE, fmt="#,##0")
widths(ws, {"A": 7, "B": 22, "C": 34, "D": 10, "E": 14, "F": 10, "G": 10, "H": 10, "I": 10, "J": 36, "K": 40})

# ======================= Alternatif =======================
ws = wb.create_sheet("Alternatif")
title(ws, "Alternatif keputusan",
      "Keputusan 1: alternatif TOPSIS = siswa (sheet Data). Keputusan 2: lima label penanganan, diperiksa berurutan A1 -> A5.")
header(ws, 4, 1, ["Kode", "Label aplikasi", "Nama", "Syarat (diperiksa berurutan)", "Uraian tindakan"])
for k, a in enumerate(ALTS):
    r = 5 + k
    put(ws, f"A{r}", ACODES[k], bold=True)
    put(ws, f"B{r}", a, color=BLUE)
    put(ws, f"C{r}", ALT_INFO[a][0], bold=True)
    put(ws, f"D{r}", ALT_INFO[a][1], wrap=True)
    put(ws, f"E{r}", ALT_INFO[a][2], wrap=True)
boxed(ws, 4, 4 + NA, 1, 5)
widths(ws, {"A": 7, "B": 15, "C": 15, "D": 42, "E": 60})
ALT_NAME_RANGE = f"Alternatif!$C$5:$C${4 + NA}"
ALT_APP_RANGE = f"Alternatif!$B$5:$B${4 + NA}"

# ======================= Bobot =======================
ws = wb.create_sheet("Bobot")
title(ws, "Bobot kriteria w_j per profil dan ambang Konseling",
      "Setiap profil berjumlah 1. Ambang = persentil 80 nilai Ci populasi referensi dengan bobot profil itu.")
put(ws, "A3", "Profil bobot aktif:", bold=True)
put(ws, "C3", "A", color=BLUE, bold=True, fill=INPUT_FILL, align="center")
put(ws, "D3", "Ketik A, B, atau C. A = sama rata (notebook, default), B = berbasis domain, C = entropi (objektif).", italic=True)
dv = DataValidation(type="list", formula1='"A,B,C"', allow_blank=False)
ws.add_data_validation(dv)
dv.add("C3")
header(ws, 5, 1, ["Profil", "Keterangan"] + CODES + ["Jumlah", "Ambang Konseling (P80 Ci)"])
WC0 = 3                      # first criterion column (C)
WLAST = L(WC0 + NC - 1)      # J
WSUM, WTHR = L(WC0 + NC), L(WC0 + NC + 1)   # K, L
desc = {"A": "Sama rata 1/8 (notebook langkah 3)", "B": "Berbasis domain (pertimbangan tim)", "C": "Entropi dari data referensi"}
for i, p in enumerate(("A", "B", "C")):
    r = 6 + i
    put(ws, f"A{r}", p, bold=True, align="center")
    put(ws, f"B{r}", desc[p])
    for j, c in enumerate(CRIT):
        ref = f"{L(WC0 + j)}{r}"
        if p == "A":
            put(ws, ref, "=1/Kriteria!$C$14", color=GREEN, fmt=NUM4)
        else:
            put(ws, ref, D["weights"][p][c], color=BLUE, fmt=NUM4)
    put(ws, f"{WSUM}{r}", f"=SUM({L(WC0)}{r}:{WLAST}{r})", fmt=NUM4, bold=True)
    put(ws, f"{WTHR}{r}", D["ci_q80"][p], color=BLUE, fmt=NUM6)
boxed(ws, 5, 8, 1, WC0 + NC + 1)
note(ws, f"{WTHR}5", "Sumber: topsis_reference.ci di metadata model. Persentil 80 dari Ci 10.000 siswa populasi referensi dengan bobot profil ini. Pada notebook (profil A) = df['preference'].quantile(0.80).")
note(ws, "C7", "Profil B: pertimbangan tim. Prediksi kecemasan terbesar (0,25), lalu burnout (0,20) dan jam tidur (0,15); nilai rapor terkecil (0,05).")
note(ws, "C8", "Profil C: metode entropi pada populasi referensi. p_ij = x_ij / jumlah x; E_j = -(1/ln m) jumlah p ln p; w_j = (1-E_j)/jumlah(1-E_k).")
put(ws, "A10", "Bobot aktif", bold=True, color="1F3864")
header(ws, 11, 1, ["Profil", ""] + CODES + ["Jumlah", "Ambang aktif"])
put(ws, "A12", "=C3", bold=True, align="center")
for j in range(NC):
    col = L(WC0 + j)
    put(ws, f"{col}12", f"=INDEX({col}6:{col}8,MATCH($C$3,$A$6:$A$8,0))", fmt=NUM4, bold=True)
put(ws, f"{WSUM}12", f"=SUM({L(WC0)}12:{WLAST}12)", fmt=NUM4, bold=True)
put(ws, f"{WTHR}12", f"=INDEX({WTHR}6:{WTHR}8,MATCH($C$3,$A$6:$A$8,0))", fmt=NUM6, bold=True)
boxed(ws, 11, 12, 1, WC0 + NC + 1)
widths(ws, {"A": 8, "B": 34, **{L(WC0 + j): 9 for j in range(NC)}, WSUM: 9, WTHR: 16})
W_ACTIVE = lambda j: f"Bobot!${L(WC0 + j)}$12"          # noqa: E731
THR_ACTIVE = f"Bobot!${WTHR}$12"

# ======================= Data =======================
ws = wb.create_sheet("Data")
title(ws, "Data siswa (alternatif keputusan prioritas)",
      "S01-S02 = contoh profil di aplikasi; S03-S10 = baris populasi notebook (S03-S07 = 5 baris pertama yang dicetak notebook). Kolom N = prediksi RF dari aplikasi.")
header(ws, 4, 1, ["ID", "Sumber"] + [FEAT_LABEL[f] for f in FEATURES] + ["Prediksi RF (C3)", "Persentil prediksi RF", "Skor kecemasan aktual"])
for i, s in enumerate(STU):
    r = 5 + i
    put(ws, f"A{r}", s["id"], bold=True)
    put(ws, f"B{r}", s["source"], color=BLUE)
    for k, f in enumerate(FEATURES):
        put(ws, f"{L(3 + k)}{r}", s["features"][f], color=BLUE, fmt=None if f in ("age", "gender") else "0.00")
    put(ws, f"N{r}", s["rf_score"], color=BLUE, fmt=NUM4)
    put(ws, f"O{r}", s["rf_percentile"], color=BLUE, fmt="0.0")
    put(ws, f"P{r}", s["actual_anxiety"] if s["actual_anxiety"] is not None else "-", color=BLUE, fmt="0.00", align="right")
boxed(ws, 4, 4 + NS, 1, 16)
note(ws, "N4", "Keluaran RandomForestRegressor aplikasi (models/rf_anxiety_model.joblib) untuk 11 fitur di kiri. Dihasilkan oleh deliverables/build/uts_data.py.")
note(ws, "O4", "Persentase populasi referensi yang prediksinya lebih rendah. Dipakai untuk aturan pengaman.")
put(ws, f"A{6 + NS}", "Kesalahan absolut rata-rata prediksi RF pada S03-S10 (MAE):", bold=True)
put(ws, f"N{6 + NS}", f"=SUMPRODUCT(ABS(N7:N{4 + NS}-P7:P{4 + NS}))/COUNT(P7:P{4 + NS})", fmt=NUM4)
widths(ws, {"A": 6, "B": 40, **{L(3 + k): 11 for k in range(11)}, "N": 12, "O": 12, "P": 12})

# ======================= shared criterion header =======================
FIRST = 12
LASTR = FIRST + NS - 1
CRIT_SRC = {c: L(3 + FEATURES.index(c)) for c in CRIT if c in FEATURES}
CRIT_SRC["rf_anxiety_score"] = "N"


def crit_header(ws, extra=()):
    labels = ["Kode", "Kriteria", "Jenis", "Norma", "Min", "Maks", *[e[0] for e in extra]]
    srcs = ["A", "C", "D", "E", "F", "G"]
    for i, lab in enumerate(labels):
        put(ws, f"A{4 + i}", lab, bold=True, fill=SUB_FILL)
    for j in range(NC):
        col = L(2 + j)
        for i, src in enumerate(srcs):
            fmt = NUM4 if i >= 3 else None
            put(ws, f"{col}{4 + i}", f"=Kriteria!{src}{5 + j}", color=GREEN, fmt=fmt, wrap=(i == 1),
                bold=(i == 0), align="center" if i in (0, 2) else None)
        for i, (_, formula) in enumerate(extra):
            put(ws, f"{col}{10 + i}", formula(j), color=GREEN, fmt=NUM6)
    boxed(ws, 4, 9 + len(extra), 1, 1 + NC)
    ws.row_dimensions[5].height = 42


def student_ids(ws, src_sheet):
    for i in range(NS):
        put(ws, f"A{FIRST + i}", f"={src_sheet}!A{(5 if src_sheet == 'Data' else FIRST) + i}", color=GREEN, bold=True)


# ======================= MatriksKeputusan =======================
ws = wb.create_sheet("MatriksKeputusan")
title(ws, "Langkah 1 - Matriks keputusan X (siswa x kriteria)", "x_ij = nilai siswa i pada kriteria j, diambil dari sheet Data.")
crit_header(ws)
header(ws, FIRST - 1, 1, ["ID siswa"] + [f"x_i,{c}" for c in CODES])
student_ids(ws, "Data")
for i in range(NS):
    for j, c in enumerate(CRIT):
        put(ws, f"{L(2 + j)}{FIRST + i}", f"=Data!{CRIT_SRC[c]}{5 + i}", color=GREEN, fmt=NUM4)
boxed(ws, FIRST - 1, LASTR, 1, 1 + NC)
widths(ws, {"A": 10, **{L(2 + j): 15 for j in range(NC)}})

# ======================= Normalisasi =======================
ws = wb.create_sheet("Normalisasi")
title(ws, "Langkah 2 - Normalisasi vektor r_ij",
      "r_ij = x_ij / norma_j, dengan x dibatasi ke [min, maks] referensi (MIN/MAX) agar siswa baru tidak melewati solusi ideal.")
crit_header(ws)
header(ws, FIRST - 1, 1, ["ID siswa"] + [f"r_i,{c}" for c in CODES])
student_ids(ws, "MatriksKeputusan")
for i in range(NS):
    r = FIRST + i
    for j in range(NC):
        col = L(2 + j)
        put(ws, f"{col}{r}", f"=MIN(MAX(MatriksKeputusan!{col}{r},{col}$8),{col}$9)/{col}$7", color=GREEN, fmt=NUM6)
boxed(ws, FIRST - 1, LASTR, 1, 1 + NC)
widths(ws, {"A": 10, **{L(2 + j): 15 for j in range(NC)}})

# ======================= Terbobot =======================
ws = wb.create_sheet("Terbobot")
title(ws, "Langkah 3 - Matriks ternormalisasi terbobot v_ij", "v_ij = w_j x r_ij, dengan w_j bobot profil aktif (Bobot!12).")
crit_header(ws, extra=[("Bobot w_j", lambda j: f"={W_ACTIVE(j)}")])
header(ws, FIRST - 1, 1, ["ID siswa"] + [f"v_i,{c}" for c in CODES])
student_ids(ws, "Normalisasi")
for i in range(NS):
    r = FIRST + i
    for j in range(NC):
        col = L(2 + j)
        put(ws, f"{col}{r}", f"={col}$10*Normalisasi!{col}{r}", color=GREEN, fmt=NUM6)
boxed(ws, FIRST - 1, LASTR, 1, 1 + NC)
widths(ws, {"A": 10, **{L(2 + j): 15 for j in range(NC)}})

# ======================= SolusiIdeal =======================
ws = wb.create_sheet("SolusiIdeal")
title(ws, "Langkah 4 - Solusi ideal positif A+ (siswa paling urgen) dan negatif A- (paling tidak urgen)",
      "Dihitung dari populasi referensi: v maks = w x maks/norma, v min = w x min/norma. benefit: A+ = maks, A- = min; cost: sebaliknya.")
crit_header(ws, extra=[("Bobot w_j", lambda j: f"={W_ACTIVE(j)}"),
                       ("v min = w x min/norma", lambda j: f"={L(2 + j)}10*{L(2 + j)}8/{L(2 + j)}7"),
                       ("v maks = w x maks/norma", lambda j: f"={L(2 + j)}10*{L(2 + j)}9/{L(2 + j)}7")])
for i, lab in enumerate(("A+ (solusi ideal positif)", "A- (solusi ideal negatif)")):
    put(ws, f"A{14 + i}", lab, bold=True, fill=BEST_FILL if i == 0 else SUB_FILL)
for j in range(NC):
    col = L(2 + j)
    put(ws, f"{col}14", f'=IF({col}$6="benefit",{col}12,{col}11)', fmt=NUM6, bold=True)
    put(ws, f"{col}15", f'=IF({col}$6="benefit",{col}11,{col}12)', fmt=NUM6, bold=True)
boxed(ws, 14, 15, 1, 1 + NC)
put(ws, "A17", "Pada notebook, A+ dan A- diambil dari maks/min kolom v seluruh 10.000 siswa. Karena w dan norma positif, maks v = w x maks x / norma, "
               "sehingga nilai di sini sama dengan keluaran notebook langkah 7 (profil A).", italic=True)
widths(ws, {"A": 28, **{L(2 + j): 15 for j in range(NC)}})
APOS = lambda j: f"SolusiIdeal!${L(2 + j)}$14"    # noqa: E731
ANEG = lambda j: f"SolusiIdeal!${L(2 + j)}$15"    # noqa: E731
CRANGE = f"$B${{r}}:${L(1 + NC)}${{r}}"

# ======================= JarakPreferensi =======================
ws = wb.create_sheet("JarakPreferensi")
title(ws, "Langkah 5-6 - Jarak Euclidean D+, D- dan nilai preferensi Ci (Keputusan 1: prioritas siswa)",
      "D+ = sqrt(jumlah (v - A+)^2); D- = sqrt(jumlah (v - A-)^2); Ci = D- / (D+ + D-). Peringkat 1 = Ci terbesar = paling urgen.")
header(ws, FIRST - 1, 1, ["ID siswa", "D+ (ke A+)", "D- (ke A-)", "Ci", "Peringkat"])
ROW_V = lambda r: f"Terbobot!$B${r}:${L(1 + NC)}${r}"    # noqa: E731
POS_ROW = f"SolusiIdeal!$B$14:${L(1 + NC)}$14"
NEG_ROW = f"SolusiIdeal!$B$15:${L(1 + NC)}$15"
for i in range(NS):
    r = FIRST + i
    put(ws, f"A{r}", f"=Terbobot!A{r}", color=GREEN, bold=True)
    put(ws, f"B{r}", f"=SQRT(SUMPRODUCT(({ROW_V(r)}-{POS_ROW})^2))", color=GREEN, fmt=NUM6)
    put(ws, f"C{r}", f"=SQRT(SUMPRODUCT(({ROW_V(r)}-{NEG_ROW})^2))", color=GREEN, fmt=NUM6)
    put(ws, f"D{r}", f"=IF(B{r}+C{r}=0,0.5,C{r}/(B{r}+C{r}))", fmt=NUM6, bold=True)
    put(ws, f"E{r}", f"=RANK(D{r},$D${FIRST}:$D${LASTR},0)", fmt="0", align="center")
boxed(ws, FIRST - 1, LASTR, 1, 5)
put(ws, "A4", "Ambang Konseling aktif (P80 Ci referensi):", bold=True)
put(ws, "D4", f"={THR_ACTIVE}", color=GREEN, fmt=NUM6, bold=True)
S0 = LASTR + 3
put(ws, f"A{S0}", "Urutan prioritas penanganan (LARGE + INDEX/MATCH)", bold=True, color="1F3864")
header(ws, S0 + 1, 1, ["Peringkat", "ID siswa", "Ci"])
for k in range(NS):
    r = S0 + 2 + k
    put(ws, f"A{r}", k + 1, align="center")
    put(ws, f"C{r}", f"=LARGE($D${FIRST}:$D${LASTR},A{r})", fmt=NUM6)
    put(ws, f"B{r}", f"=INDEX($A${FIRST}:$A${LASTR},MATCH(C{r},$D${FIRST}:$D${LASTR},0))", bold=True)
boxed(ws, S0 + 1, S0 + 1 + NS, 1, 3)
ws.conditional_formatting.add(f"D{FIRST}:D{LASTR}", CellIsRule(operator="greaterThanOrEqual", formula=["$D$4"], fill=BEST_FILL))
widths(ws, {"A": 12, "B": 14, "C": 14, "D": 14, "E": 11})

# ======================= Label =======================
ws = wb.create_sheet("Label")
title(ws, "Langkah 7 - Aturan label penanganan (Keputusan 2), diperiksa berurutan",
      "Label = syarat pertama yang terpenuhi. Ambang Q1/Q3 dari populasi referensi (Kriteria!H:I); ambang Konseling = P80 Ci profil aktif.")
q = lambda c, which: f"Kriteria!${'H' if which == 'q25' else 'I'}${5 + IDX[c]}"   # noqa: E731
x = lambda c, r: f"MatriksKeputusan!{L(2 + IDX[c])}{r}"                            # noqa: E731
header(ws, FIRST - 1, 1, ["ID siswa", "Ci", "A1 Konseling: Ci >= P80", "A2 Olahraga: olahraga < Q1",
                          "A3 Belajar: belajar > Q3 / nilai < Q1", "A4 Tidur: tidur < Q1", "A5 Chill/Healing: tidak ada",
                          "Label", "Area lain yang juga terpenuhi", "Label tanpa Konseling"])
put(ws, "A4", "Ambang Konseling (P80):", bold=True); put(ws, "D4", f"={THR_ACTIVE}", color=GREEN, fmt=NUM6)
put(ws, "A5", "Q1 olahraga / Q3 belajar / Q1 nilai / Q1 tidur:", bold=True)
for k, (c, w) in enumerate((("physical_activity", "q25"), ("study_hours_per_day", "q75"),
                            ("academic_performance", "q25"), ("sleep_hours", "q25"))):
    put(ws, f"{L(4 + k)}5", f"={q(c, w)}", color=GREEN, fmt=NUM4)
names = [f"INDEX({ALT_NAME_RANGE},{k + 1})" for k in range(NA)]
for i in range(NS):
    r = FIRST + i
    put(ws, f"A{r}", f"=JarakPreferensi!A{r}", color=GREEN, bold=True)
    put(ws, f"B{r}", f"=JarakPreferensi!D{r}", color=GREEN, fmt=NUM6)
    put(ws, f"C{r}", f"=B{r}>=$D$4", align="center")
    put(ws, f"D{r}", f"={x('physical_activity', r)}<$D$5", align="center", color=GREEN)
    put(ws, f"E{r}", f"=OR({x('study_hours_per_day', r)}>$E$5,{x('academic_performance', r)}<$F$5)", align="center", color=GREEN)
    put(ws, f"F{r}", f"={x('sleep_hours', r)}<$G$5", align="center", color=GREEN)
    put(ws, f"G{r}", f"=NOT(OR(C{r},D{r},E{r},F{r}))", align="center")
    put(ws, f"H{r}", f"=IF(C{r},{names[0]},IF(D{r},{names[1]},IF(E{r},{names[2]},IF(F{r},{names[3]},{names[4]}))))", bold=True)
    # every met condition after the label itself (rule order), joined with ", "
    parts = [f'IF(AND({col}{r},H{r}<>{names[k]}),{names[k]}&", ","")' for k, col in enumerate("CDEF")]
    put(ws, f"I{r}", f'=IFERROR(LEFT({"&".join(parts)},LEN({"&".join(parts)})-2),"-")')
    put(ws, f"J{r}", f"=IF(D{r},{names[1]},IF(E{r},{names[2]},IF(F{r},{names[3]},{names[4]})))", color=BLACK)
boxed(ws, FIRST - 1, LASTR, 1, 10)
ws.conditional_formatting.add(f"C{FIRST}:F{LASTR}", CellIsRule(operator="equal", formula=["TRUE"], fill=BEST_FILL))
widths(ws, {"A": 10, "B": 11, "C": 14, "D": 14, "E": 18, "F": 12, "G": 14, "H": 15, "I": 28, "J": 16})
ws.row_dimensions[FIRST - 1].height = 45

# ======================= StudiKasus =======================
ws = wb.create_sheet("StudiKasus")
title(ws, "Studi kasus satu siswa: langkah perhitungan TOPSIS dan uji sensitivitas bobot",
      "Pilih ID siswa di C3. Tabel sama dengan expander 'Langkah perhitungan TOPSIS' dan 'Uji sensitivitas bobot' di aplikasi.")
put(ws, "A3", "ID siswa:", bold=True)
put(ws, "C3", "S01", color=BLUE, bold=True, fill=INPUT_FILL, align="center")
dv2 = DataValidation(type="list", formula1=f"=Data!$A$5:$A${4 + NS}")
ws.add_data_validation(dv2)
dv2.add("C3")
put(ws, "D3", "Baris:", bold=True)
put(ws, "E3", f"=MATCH(C3,MatriksKeputusan!$A${FIRST}:$A${LASTR},0)", fmt="0")
put(ws, "F3", "Profil bobot:", bold=True)
put(ws, "H3", "=Bobot!C3", color=GREEN, bold=True)
header(ws, 5, 1, ["", "Langkah"] + CODES + ["Total"])
steps = [
    ("x (nilai)", lambda j: f"=INDEX(MatriksKeputusan!{L(2 + j)}${FIRST}:{L(2 + j)}${LASTR},$E$3)", NUM4),
    ("jenis", lambda j: f"=Kriteria!D{5 + j}", None),
    ("norma", lambda j: f"=Kriteria!E{5 + j}", NUM4),
    ("r = x/norma", lambda j: f"=INDEX(Normalisasi!{L(2 + j)}${FIRST}:{L(2 + j)}${LASTR},$E$3)", NUM6),
    ("w", lambda j: f"={W_ACTIVE(j)}", NUM4),
    ("v = w x r", lambda j: f"=INDEX(Terbobot!{L(2 + j)}${FIRST}:{L(2 + j)}${LASTR},$E$3)", NUM6),
    ("A+", lambda j: f"={APOS(j)}", NUM6),
    ("A-", lambda j: f"={ANEG(j)}", NUM6),
    ("(v - A+)^2", lambda j: f"=({L(3 + j)}11-{L(3 + j)}12)^2", "0.00E+00"),
    ("(v - A-)^2", lambda j: f"=({L(3 + j)}11-{L(3 + j)}13)^2", "0.00E+00"),
    ("posisi 0=A-, 1=A+", lambda j: f"=IF({L(3 + j)}12={L(3 + j)}13,0,ABS({L(3 + j)}11-{L(3 + j)}13)/ABS({L(3 + j)}12-{L(3 + j)}13))", "0.00"),
]
for i, (lab, fn, fmt) in enumerate(steps):
    r = 6 + i
    put(ws, f"B{r}", lab, bold=True)
    for j in range(NC):
        put(ws, f"{L(3 + j)}{r}", fn(j), color=GREEN, fmt=fmt, align="center" if lab == "jenis" else None)
TOT = L(3 + NC)   # K
put(ws, f"{TOT}14", f"=SUM(C14:{L(2 + NC)}14)", fmt="0.00E+00", bold=True)
put(ws, f"{TOT}15", f"=SUM(C15:{L(2 + NC)}15)", fmt="0.00E+00", bold=True)
boxed(ws, 5, 5 + len(steps), 1, 3 + NC)
put(ws, "A18", "D+ = sqrt(total (v-A+)^2):", bold=True); put(ws, "E18", f"=SQRT({TOT}14)", fmt=NUM6, bold=True)
put(ws, "A19", "D- = sqrt(total (v-A-)^2):", bold=True); put(ws, "E19", f"=SQRT({TOT}15)", fmt=NUM6, bold=True)
put(ws, "A20", "Ci = D- / (D+ + D-):", bold=True); put(ws, "E20", "=E19/(E18+E19)", fmt=NUM6, bold=True, fill=BEST_FILL)
put(ws, "F20", "Cek vs JarakPreferensi:", italic=True)
put(ws, "H20", f'=IF(ABS(E20-INDEX(JarakPreferensi!$D${FIRST}:$D${LASTR},$E$3))<1E-12,"sama","beda")', color=GREEN)
put(ws, "A21", "Label:", bold=True); put(ws, "E21", f"=INDEX(Label!$H${FIRST}:$H${LASTR},$E$3)", color=GREEN, bold=True, fill=BEST_FILL)
put(ws, "A22", "Label bila bukan Konseling:", bold=True); put(ws, "E22", f"=INDEX(Label!$J${FIRST}:$J${LASTR},$E$3)", color=GREEN)

# sensitivity: weight c scaled by (1+d), renormalised; ideal per criterion = w' * (unweighted gap)
T0 = 25
put(ws, f"A{T0}", "Uji sensitivitas bobot (profil A, sama dengan tabel di aplikasi)", bold=True, color="1F3864")
put(ws, f"A{T0 + 1}", "w'_j = w_j (1 + d [j = c]) / (1 + w_c d). Karena v dan A+/A- sebanding dengan w, D+' = sqrt(jumlah w'_j^2 (r_j - a+_j)^2) dengan a+_j = A+_j / w_j. "
                      "Ambang P80 tiap skenario dihitung aplikasi dari 10.000 siswa dengan bobot yang sama (input biru).", italic=True)
put(ws, f"B{T0 + 2}", "Bobot profil A w_j", bold=True)
put(ws, f"B{T0 + 3}", "(r - a+)^2 tanpa bobot", bold=True)
put(ws, f"B{T0 + 4}", "(r - a-)^2 tanpa bobot", bold=True)
put(ws, f"B{T0 + 5}", "indeks kriteria", bold=True)
for j in range(NC):
    col = L(3 + j)
    put(ws, f"{col}{T0 + 2}", f"=Bobot!{L(WC0 + j)}$6", color=GREEN, fmt=NUM4)
    put(ws, f"{col}{T0 + 3}", f"=IF({col}10=0,0,{col}14/{col}10^2)", fmt="0.00E+00")
    put(ws, f"{col}{T0 + 4}", f"=IF({col}10=0,0,{col}15/{col}10^2)", fmt="0.00E+00")
    put(ws, f"{col}{T0 + 5}", j + 1, fmt="0", align="center")
boxed(ws, T0 + 2, T0 + 5, 2, 2 + NC)
put(ws, f"A{T0 + 6}", "Catatan: baris (r - a)^2 memakai bobot aktif di atas; pilih profil A di Bobot!C3 agar sama dengan tabel aplikasi.", italic=True)
H0 = T0 + 8
header(ws, H0, 1, ["No", "Kriteria", "Perubahan d", "D+'", "D-'", "Ci'", "Ambang P80 skenario", "Label'", "Berubah?"])
WROW, GPOS, GNEG, IROW = (f"$C${T0 + k}:${L(2 + NC)}${T0 + k}" for k in (2, 3, 4, 5))
deltas = D["deltas"]
r = H0 + 1
first_s = r
s01 = STU[0]
for j, c in enumerate(CRIT):
    for d in deltas:
        put(ws, f"A{r}", j + 1, align="center")
        put(ws, f"B{r}", f"=INDEX($C$5:${L(2 + NC)}$5,A{r})")
        put(ws, f"C{r}", d, color=BLUE, fmt="+0%;-0%")
        wprime = f"({WROW}*(1+$C{r}*({IROW}=$A{r}))/(1+INDEX({WROW},$A{r})*$C{r}))"
        put(ws, f"D{r}", f"=SQRT(SUMPRODUCT({wprime}^2,{GPOS}))", fmt=NUM6)
        put(ws, f"E{r}", f"=SQRT(SUMPRODUCT({wprime}^2,{GNEG}))", fmt=NUM6)
        put(ws, f"F{r}", f"=E{r}/(D{r}+E{r})", fmt=NUM6)
        put(ws, f"G{r}", D["scenario_q80_A"][f"A|{c}|{d:+.2f}"], color=BLUE, fmt=NUM6)
        put(ws, f"H{r}", f'=IF(F{r}>=G{r},INDEX({ALT_NAME_RANGE},1),$E$22)')
        put(ws, f"I{r}", f'=IF(H{r}=$E$21,"tidak","YA")', align="center")
        r += 1
last_s = r - 1
boxed(ws, H0, last_s, 1, 9)
ws.conditional_formatting.add(f"I{first_s}:I{last_s}", CellIsRule(operator="equal", formula=['"YA"'], fill=BAD_FILL))
put(ws, f"A{r + 1}", "Skenario stabil:", bold=True)
put(ws, f"D{r + 1}", f'=COUNTIF(I{first_s}:I{last_s},"tidak")&" dari "&COUNTA(I{first_s}:I{last_s})&" skenario"', bold=True)
widths(ws, {"A": 6, "B": 22, **{L(3 + j): 12 for j in range(NC)}, TOT: 12})

# ======================= Rekomendasi =======================
ws = wb.create_sheet("Rekomendasi")
title(ws, "Hasil akhir dan interpretasi SPK", "Menggabungkan keputusan 1 (prioritas Ci) dan keputusan 2 (label) dengan aturan pengaman.")
put(ws, "A3", "Ambang aturan pengaman (persentil prediksi RF):", bold=True)
put(ws, "C3", D["safety_percentile"], color=BLUE, bold=True, fill=INPUT_FILL, align="center")
note(ws, "C3", "config.SAFETY_PERCENTILE = 90: siswa dengan prediksi kecemasan di 10% teratas populasi referensi selalu mendapat Konseling + rujukan.")
header(ws, 5, 1, ["ID siswa", "Ci", "Peringkat prioritas", "Prediksi RF", "Persentil RF", "Aturan pengaman?",
                  "Label TOPSIS", "Area lain", "Rekomendasi akhir", "Interpretasi"])
for i in range(NS):
    r = 6 + i
    src = FIRST + i
    put(ws, f"A{r}", f"=JarakPreferensi!A{src}", color=GREEN, bold=True)
    put(ws, f"B{r}", f"=JarakPreferensi!D{src}", color=GREEN, fmt=NUM6)
    put(ws, f"C{r}", f"=JarakPreferensi!E{src}", color=GREEN, fmt="0", align="center")
    put(ws, f"D{r}", f"=Data!N{5 + i}", color=GREEN, fmt="0.00")
    put(ws, f"E{r}", f"=Data!O{5 + i}", color=GREEN, fmt="0.0")
    put(ws, f"F{r}", f'=IF(E{r}>=$C$3,"YA","tidak")', align="center")
    put(ws, f"G{r}", f"=Label!H{src}", color=GREEN, bold=True)
    put(ws, f"H{r}", f"=Label!I{src}", color=GREEN)
    put(ws, f"I{r}", f'=IF(F{r}="YA","Konseling + rujukan profesional",G{r})', bold=True)
    put(ws, f"J{r}",
        f'="Prioritas ke-"&C{r}&" dari "&COUNT($B$6:$B${5 + NS})&" siswa (Ci "&TEXT(B{r},"0.000")&"). "&IF(F{r}="YA",'
        f'"Prediksi kecemasan di atas persentil "&$C$3&": segera konseling dan rujuk.",'
        f'IF(G{r}=INDEX({ALT_NAME_RANGE},1),"Ci di 20% teratas: konseling dengan guru BK.","Program "&G{r}&" sesuai area lemah pertama."))'
        f'&IF(H{r}="-",""," Juga perhatikan: "&H{r}&".")', wrap=True)
boxed(ws, 5, 5 + NS, 1, 10)
ws.conditional_formatting.add(f"F6:F{5 + NS}", CellIsRule(operator="equal", formula=['"YA"'], fill=BAD_FILL))
R0 = 8 + NS
put(ws, f"A{R0}", "Rekapitulasi rekomendasi akhir", bold=True, color="1F3864")
header(ws, R0 + 1, 1, ["Rekomendasi", "Jumlah siswa"])
labels = [ALT_INFO[a][0] for a in ALTS] + ["Konseling + rujukan profesional"]
for k, a in enumerate(labels):
    r = R0 + 2 + k
    put(ws, f"A{r}", a)
    put(ws, f"B{r}", f"=COUNTIF($I$6:$I${5 + NS},A{r})", fmt="0", align="center")
put(ws, f"A{R0 + 2 + len(labels)}", "Total", bold=True)
put(ws, f"B{R0 + 2 + len(labels)}", f"=SUM(B{R0 + 2}:B{R0 + 1 + len(labels)})", fmt="0", bold=True, align="center")
boxed(ws, R0 + 1, R0 + 2 + len(labels), 1, 2)
put(ws, f"A{R0 + 4 + len(labels)}", "Cara membaca: guru BK memanggil siswa berurutan menurut peringkat Ci, memberi program sesuai kolom Rekomendasi akhir, "
                                     "dan juga memperhatikan area lain yang terpenuhi.", italic=True)
widths(ws, {"A": 32, "B": 11, "C": 11, "D": 11, "E": 11, "F": 12, "G": 15, "H": 24, "I": 30, "J": 70})
for i in range(NS):
    ws.row_dimensions[6 + i].height = 30

# ======================= Validasi =======================
ws = wb.create_sheet("Validasi")
title(ws, "Validasi: spreadsheet vs keluaran aplikasi",
      "Tabel kanan (biru) = hasil spk.recommend.assess() di aplikasi untuk 3 profil. Tabel kiri membandingkan dengan profil aktif.")
put(ws, "A3", "Profil bobot aktif:", bold=True)
put(ws, "C3", "=Bobot!C3", color=GREEN, bold=True, align="center")
AP = 14  # N
header(ws, 5, AP, ["Kunci", "Profil", "ID", "D+", "D-", "Ci", "Label (aplikasi)"])
ar = 6
for p in ("A", "B", "C"):
    for s in STU:
        a = s["app"][p]
        put(ws, f"{L(AP)}{ar}", f"={L(AP + 1)}{ar}&{L(AP + 2)}{ar}")
        put(ws, f"{L(AP + 1)}{ar}", p, color=BLUE, align="center")
        put(ws, f"{L(AP + 2)}{ar}", s["id"], color=BLUE)
        put(ws, f"{L(AP + 3)}{ar}", a["d_plus"], color=BLUE, fmt=NUM6)
        put(ws, f"{L(AP + 4)}{ar}", a["d_minus"], color=BLUE, fmt=NUM6)
        put(ws, f"{L(AP + 5)}{ar}", a["preference"], color=BLUE, fmt=NUM6)
        put(ws, f"{L(AP + 6)}{ar}", a["label"], color=BLUE)
        ar += 1
APP_LAST = ar - 1
boxed(ws, 5, APP_LAST, AP, AP + 6)
KEYS = f"${L(AP)}$6:${L(AP)}${APP_LAST}"


def app_val(off, key):
    c = L(AP + off)
    return f"INDEX(${c}$6:${c}${APP_LAST},MATCH({key},{KEYS},0))"


header(ws, 5, 1, ["ID siswa", "Ci (sheet)", "Ci (aplikasi)", "Selisih Ci", "Selisih D+", "Selisih D-",
                  "Label (sheet)", "Label (aplikasi)", "Status"])
for i in range(NS):
    r = 6 + i
    src = FIRST + i
    key = f"$C$3&A{r}"
    put(ws, f"A{r}", f"=JarakPreferensi!A{src}", color=GREEN, bold=True)
    put(ws, f"B{r}", f"=JarakPreferensi!D{src}", color=GREEN, fmt=NUM6)
    put(ws, f"C{r}", "=" + app_val(5, key), fmt=NUM6)
    put(ws, f"D{r}", f"=ABS(B{r}-C{r})", fmt="0.0E+00")
    put(ws, f"E{r}", f"=ABS(JarakPreferensi!B{src}-{app_val(3, key)})", color=GREEN, fmt="0.0E+00")
    put(ws, f"F{r}", f"=ABS(JarakPreferensi!C{src}-{app_val(4, key)})", color=GREEN, fmt="0.0E+00")
    put(ws, f"G{r}", f"=Label!H{src}", color=GREEN)
    put(ws, f"H{r}", f"=INDEX({ALT_NAME_RANGE},MATCH({app_val(6, key)},{ALT_APP_RANGE},0))")
    put(ws, f"I{r}", f'=IF(AND(MAX(D{r}:F{r})<1E-9,G{r}=H{r}),"COCOK","BEDA")', bold=True, align="center")
boxed(ws, 5, 5 + NS, 1, 9)
ws.conditional_formatting.add(f"I6:I{5 + NS}", CellIsRule(operator="equal", formula=['"COCOK"'], fill=OK_FILL))
ws.conditional_formatting.add(f"I6:I{5 + NS}", CellIsRule(operator="equal", formula=['"BEDA"'], fill=BAD_FILL))
put(ws, f"A{7 + NS}", "Kesimpulan:", bold=True)
put(ws, f"C{7 + NS}", f'=COUNTIF(I6:I{5 + NS},"COCOK")&" dari "&COUNTA(A6:A{5 + NS})&" siswa cocok dengan aplikasi (toleransi 1E-9)."', bold=True)
put(ws, f"A{8 + NS}", "Selisih maksimum seluruh nilai:", bold=True)
put(ws, f"C{8 + NS}", f"=MAX(D6:F{5 + NS})", fmt="0.0E+00", bold=True)
widths(ws, {"A": 10, "B": 12, "C": 12, "D": 11, "E": 11, "F": 11, "G": 15, "H": 15, "I": 10,
            L(AP): 8, L(AP + 1): 7, L(AP + 2): 6, L(AP + 3): 11, L(AP + 4): 11, L(AP + 5): 11, L(AP + 6): 15})

for s in wb.worksheets:
    s.sheet_view.showGridLines = s.title != "Petunjuk"
wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
print("->", OUT)
