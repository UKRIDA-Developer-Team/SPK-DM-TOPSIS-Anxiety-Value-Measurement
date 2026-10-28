"""Figures for the PKM-KC proposal (Gambar 1 and 2). Run: app/.venv/bin/python deliverables/build/pkm_figures.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "pkm" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"]})
DEEP, TEAL, MINT, ICE, CORAL = "#0F4C5C", "#1B7A8C", "#D8EFEC", "#F2F8F7", "#E36414"


def box(ax, x, y, w, h, title, body, fill=ICE, edge=TEAL, title_color=DEEP):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc=fill, ec=edge, lw=1.2))
    ax.text(x + w / 2, y + h - 0.13, title, ha="center", va="top", fontsize=10.5, weight="bold", color=title_color)
    ax.text(x + w / 2, y + h - 0.47, body, ha="center", va="top", fontsize=9, color="#1E2A30", linespacing=1.25)


def arrow(ax, a, b, color=TEAL, style="-|>", ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=12, color=color, lw=1.3, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}"))


def stages():
    """Gambar 1: six stages in two rows of three, with the feedback loop from testing."""
    fig, ax = plt.subplots(figsize=(6.2, 3.3))
    ax.set_xlim(0, 6.2); ax.set_ylim(0, 3.3); ax.axis("off")
    w, h = 1.75, 1.15
    items = [
        ("1. Pengumpulan Data", "Kaggle 20.000 baris\n+ kuesioner siswa SMA"),
        ("2. Persiapan Data", "anonimisasi, pembersihan,\n11 fitur + label"),
        ("3. Random Forest", "pralatih Kaggle,\nlatih ulang data riil"),
        ("4. TOPSIS", "Ci terhadap A+/A−,\nperingkat + label"),
        ("5. Konstruksi Aplikasi", "web Streamlit\ndua bahasa"),
        ("6. Pengujian", "teknis, sensitivitas,\nkeadilan, pengguna"),
    ]
    pos = [(0.1, 1.95), (2.22, 1.95), (4.35, 1.95), (4.35, 0.35), (2.22, 0.35), (0.1, 0.35)]
    for i, ((t, b), (x, y)) in enumerate(zip(items, pos)):
        hl = i == 3
        box(ax, x, y, w, h, t, b, fill=MINT if hl else ICE, edge=CORAL if hl else TEAL)
    arrow(ax, (1.87, 2.52), (2.2, 2.52)); arrow(ax, (3.99, 2.52), (4.33, 2.52))
    arrow(ax, (5.22, 1.93), (5.22, 1.52))
    arrow(ax, (4.33, 0.92), (3.99, 0.92)); arrow(ax, (2.2, 0.92), (1.87, 0.92))
    arrow(ax, (0.98, 1.52), (0.98, 1.93), color=CORAL, ls="--")
    ax.text(1.05, 1.72, "umpan balik", fontsize=8.5, style="italic", color=CORAL, va="center")
    fig.tight_layout(pad=0.1)
    fig.savefig(OUT / "gambar1_tahapan.png", dpi=220)
    plt.close(fig)


def architecture():
    """Gambar 2: offline training vs online app; what moves between them."""
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    ax.set_xlim(0, 6.4); ax.set_ylim(0, 3.9); ax.axis("off")
    for x, w, label in ((0.05, 2.2, "Pelatihan (luring)"), (3.35, 3.0, "Aplikasi web (daring)")):
        ax.add_patch(FancyBboxPatch((x, 0.05), w, 3.55, boxstyle="round,pad=0.02,rounding_size=0.05", fc="white", ec="#9AA9A6", lw=1, ls="--"))
        ax.text(x + w / 2, 3.72, label, ha="center", fontsize=10, style="italic", color=DEEP)
    box(ax, 0.2, 2.45, 1.9, 0.95, "Data sekunder", "Kaggle 20.000 baris")
    box(ax, 0.2, 1.3, 1.9, 0.95, "Data primer", "Google Form siswa SMA\n(rahasia, tanpa identitas)")
    box(ax, 0.2, 0.2, 1.9, 0.9, "Skrip pelatihan", "RF + 7 strategi latih ulang")
    arrow(ax, (1.15, 2.43), (1.15, 2.27)); arrow(ax, (1.15, 1.28), (1.15, 1.12))
    box(ax, 2.4, 1.35, 0.8, 1.2, "Artefak", "model RF\n+ referensi\nTOPSIS", fill=MINT)
    arrow(ax, (2.1, 0.65), (2.55, 1.33)); arrow(ax, (3.2, 1.95), (3.5, 1.95))
    steps = [("Antarmuka", "kuesioner / unggah berkas"), ("Pemetaan", "jawaban → 11 fitur"), ("Prediksi", "Random Forest → skor 0–10"),
             ("TOPSIS", "Ci, peringkat, aturan label"), ("Penjelasan", "langkah hitung & sensitivitas")]
    for i, (t, b) in enumerate(steps):
        y = 3.0 - i * 0.68
        hl = t == "TOPSIS"
        ax.add_patch(FancyBboxPatch((3.5, y), 2.7, 0.52, boxstyle="round,pad=0.02,rounding_size=0.05",
                                    fc=MINT if hl else ICE, ec=CORAL if hl else TEAL, lw=1.1))
        ax.text(3.62, y + 0.26, t, va="center", fontsize=9.5, weight="bold", color=DEEP)
        ax.text(4.55, y + 0.26, b, va="center", fontsize=8.6, color="#1E2A30")
        if i < len(steps) - 1:
            arrow(ax, (4.85, y - 0.02), (4.85, y - 0.14))
    fig.tight_layout(pad=0.1)
    fig.savefig(OUT / "gambar2_arsitektur.png", dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    stages()
    architecture()
    print("->", OUT)
