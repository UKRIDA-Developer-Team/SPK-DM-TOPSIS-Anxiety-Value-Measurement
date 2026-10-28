"""Figures for the Laporan UTS SPK: decision flow, activity schedule (bar chart), case-study distances.
Run from app/:  .venv/bin/python ../deliverables/build/uts_figures.py
"""
import json
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch  # noqa: E402

DIR = Path(__file__).resolve().parents[1] / "uts"
OUT = DIR / "figures"
OUT.mkdir(parents=True, exist_ok=True)
from matplotlib import font_manager  # noqa: E402

_installed = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next(f for f in ("Times New Roman", "Liberation Serif", "DejaVu Serif") if f in _installed)
TEAL, MINT, GREY, AMBER, CORAL = "#0F4C5C", "#E3F1EF", "#F4F6F6", "#FFF2CC", "#E36414"


def box(ax, x, y, w, h, text, fill=MINT, size=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fill, ec=TEAL, lw=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size)


def arrow(ax, x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=11, color=TEAL, lw=1.1))


def flow():
    """input -> RF -> TOPSIS -> two decisions -> recommendation."""
    fig, ax = plt.subplots(figsize=(6.4, 5.0), dpi=220)
    ax.set_xlim(0, 12.8); ax.set_ylim(-0.1, 9.8); ax.axis("off")
    box(ax, 0.4, 8.2, 5.2, 1.4, "INPUT\nProfil siswa: 11 fitur (kuesioner,\nisian nilai, atau berkas CSV)", size=7.8)
    box(ax, 7.0, 8.2, 5.4, 1.4, "PARAMETER KEPUTUSAN\nBobot A/B/C, populasi referensi\n(norma, min, maks, Q1, Q3, P80), ambang P90", fill=AMBER, size=7.4)
    box(ax, 0.4, 6.0, 5.2, 1.4, "MODEL DATA MINING\nRandom Forest Regressor -> prediksi\nskor kecemasan 0-10 (kriteria C3)", fill=GREY, size=7.8)
    box(ax, 0.4, 3.8, 12.0, 1.4, "MODEL SPK - TOPSIS\nMatriks X (C1-C8) -> normalisasi vektor r -> terbobot v = w r -> A+ / A- -> D+, D- -> Ci = D- / (D+ + D-)",
        size=7.6)
    box(ax, 0.4, 1.9, 5.6, 1.3, "Keputusan 1: prioritas\nurutkan siswa dari Ci terbesar", fill=GREY, size=7.8)
    box(ax, 6.8, 1.9, 5.6, 1.3, "Keputusan 2: label penanganan\nCi >= P80 -> Konseling; lalu aturan kuartil", fill=GREY, size=7.6)
    box(ax, 0.4, 0.0, 5.6, 1.3, "OUTPUT\nPeringkat siswa: siapa\nditangani lebih dulu", size=7.8)
    box(ax, 6.8, 0.0, 5.6, 1.3, "REKOMENDASI\nLabel + area lain + langkah hitung;\npersentil RF >= 90 -> Konseling + rujukan", fill=AMBER, size=7.4)
    arrow(ax, 3.0, 8.2, 3.0, 7.4)
    arrow(ax, 3.0, 6.0, 3.0, 5.2)
    ax.plot([5.6, 6.3, 6.3], [8.9, 8.9, 5.3], color=TEAL, lw=1.1)
    arrow(ax, 6.3, 5.4, 6.3, 5.2)
    ax.text(6.45, 6.7, "7 kriteria\nlangsung", fontsize=7, color=TEAL, va="center")
    arrow(ax, 9.7, 8.2, 9.7, 5.2)
    for x in (3.2, 9.6):
        arrow(ax, x, 3.8, x, 3.2)
        arrow(ax, x, 1.9, x, 1.3)
    fig.tight_layout(pad=0.1)
    fig.savefig(OUT / "gambar_alur.png")
    plt.close(fig)


def gantt():
    """Dates follow the group's logbook (Logbook SPK x DM Kelompok 2) and the course weeks."""
    tasks = [
        ("Inisiasi: logbook, pembagian tugas, cari dataset", "2026-09-01", "2026-09-08", True),
        ("Minggu 2: business understanding", "2026-09-09", "2026-09-16", True),
        ("Minggu 3: data understanding", "2026-09-17", "2026-09-23", True),
        ("Minggu 4: data preparation, bersihkan data kuesioner", "2026-09-24", "2026-09-29", True),
        ("Aplikasi TOPSIS & repositori", "2026-09-26", "2026-09-27", True),
        ("Minggu 5: modeling (RF + TOPSIS)", "2026-09-30", "2026-10-06", True),
        ("Minggu 6: evaluation & draf proposal PKM", "2026-10-07", "2026-10-12", True),
        ("Laporan UTS, spreadsheet, README", "2026-10-13", "2026-10-14", True),
        ("Minggu 7: deployment aplikasi", "2026-10-14", "2026-10-21", False),
        ("Data riil: latih ulang, konsultasi psikologi, uji pengguna", "2026-10-15", "2026-11-11", False),
    ]
    fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=220)
    for i, (name, s, e, done) in enumerate(tasks):
        s, e = date.fromisoformat(s), date.fromisoformat(e)
        ax.barh(i, (e - s).days + 1, left=mdates.date2num(s), height=0.6,
                color=TEAL if done else "white", edgecolor=TEAL, hatch=None if done else "///", lw=1)
    ax.set_yticks(range(len(tasks)), [t[0] for t in tasks], fontsize=7)
    ax.invert_yaxis()
    ax.xaxis_date()
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.tick_params(axis="x", labelsize=7)
    ax.grid(axis="x", color="#DDDDDD", lw=0.6)
    ax.set_axisbelow(True)
    due = mdates.date2num(date(2026, 10, 14))
    ax.axvline(due, color="#B8860B", lw=1, ls="--")
    ax.text(due + 0.4, -0.55, "batas UTS 14/10", fontsize=6.5, color="#B8860B")
    ax.legend(handles=[Patch(fc=TEAL, ec=TEAL, label="selesai"), Patch(fc="white", ec=TEAL, hatch="///", label="rencana")],
              fontsize=7, loc="lower left", frameon=False)
    ax.set_xlabel("Tanggal (2026)", fontsize=7.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "gambar_jadwal.png")
    plt.close(fig)


def case_s01():
    """Per-criterion squared distance of S01 to A+ and A- (profile A): what drives D+ and D-."""
    d = json.loads((DIR / "uts_data.json").read_text())
    s = d["students"][0]
    w = d["weights"]["A"]
    names = ["C1 Jam belajar", "C2 Nilai rapor", "C3 Prediksi kecemasan", "C4 Jam tidur", "C5 Olahraga",
             "C6 Tekanan finansial", "C7 Ekspektasi keluarga", "C8 Burnout"]
    plus, minus = [], []
    for c in d["criteria"]:
        ref = d["reference"][c]
        x = s["rf_score"] if c == "rf_anxiety_score" else s["features"][c]
        x = min(max(x, ref["min"]), ref["max"])
        v = w[c] * x / ref["norm"]
        hi, lo = w[c] * ref["max"] / ref["norm"], w[c] * ref["min"] / ref["norm"]
        ap, an = (hi, lo) if d["criteria_type"][c] == "benefit" else (lo, hi)
        plus.append((v - ap) ** 2 * 1e6)
        minus.append((v - an) ** 2 * 1e6)
    fig, ax = plt.subplots(figsize=(6.4, 2.9), dpi=220)
    y = range(len(names))
    ax.barh([i - 0.2 for i in y], plus, height=0.38, color=CORAL, label="(v - A+)²  (menambah D+)")
    ax.barh([i + 0.2 for i in y], minus, height=0.38, color=TEAL, label="(v - A-)²  (menambah D-)")
    ax.set_yticks(list(y), names, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Kuadrat jarak per kriteria (× 1e-6)", fontsize=7.5)
    ax.tick_params(axis="x", labelsize=7)
    ax.legend(fontsize=7, frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    ax.grid(axis="x", color="#DDDDDD", lw=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "gambar_jarak_s01.png")
    plt.close(fig)


flow()
gantt()
case_s01()
print("->", OUT)
