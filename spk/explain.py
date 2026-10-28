"""Plain-language view of a ranking result, for the counselor.

Nothing here changes the decision. It only translates it:
- priority level Tinggi / Sedang / Rendah from the student's place in the group,
- a 0-100 score (Ci x 100),
- the criteria that push the student most toward "needs attention", in words,
- the suggested actions.

Wording rule: results are "perlu perhatian" / "disarankan", never a diagnosis.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import recommend
from .criteria import CRITERIA, PREDICTION
from .pipeline import CohortResult

LEVELS = ("tinggi", "sedang", "rendah")
LEVEL_LABELS = {"tinggi": "Tinggi", "sedang": "Sedang", "rendah": "Rendah"}
DEFAULT_HIGH_SHARE = recommend.COUNSELING_SHARE   # top 20% -> Tinggi (and Konseling)
DEFAULT_MID_SHARE = 0.30                          # next 30% -> Sedang


@dataclass(frozen=True)
class Phrase:
    short: str      # list column, e.g. "Kurang tidur"
    detail: str     # drawer, e.g. "Tidur {x} jam per malam"
    unit: str
    digits: int


# How each criterion reads when it is a reason for attention.
PHRASES = {
    "study_hours_per_day": Phrase("Jam belajar tinggi", "Belajar {x} jam per hari", "jam", 1),
    "academic_performance": Phrase("Nilai rapor rendah", "Nilai rata-rata rapor {x}", "", 1),
    PREDICTION: Phrase("Perkiraan kecemasan tinggi", "Perkiraan tingkat kecemasan {x} dari 10", "", 1),
    "sleep_hours": Phrase("Kurang tidur", "Tidur {x} jam per malam", "jam", 1),
    "physical_activity": Phrase("Jarang berolahraga", "Olahraga {x} hari per minggu", "hari", 1),
    "financial_stress": Phrase("Tekanan keuangan", "Tekanan keuangan {x} dari 10", "", 1),
    "family_expectation": Phrase("Tuntutan keluarga", "Tuntutan keluarga {x} dari 10", "", 1),
    "burnout_score": Phrase("Kelelahan tinggi", "Tingkat kelelahan {x} dari 10", "", 1),
}

ACTIONS = {
    "referral": ("Pertimbangkan rujukan ke psikolog",
                 "Perkiraan tingkat kecemasan termasuk 10% tertinggi. Disarankan berkonsultasi dengan psikolog "
                 "atau layanan kesehatan jiwa."),
    "konseling": ("Jadwalkan konseling individual",
                  "Termasuk prioritas tinggi di {group}. Disarankan ditemui guru BK lebih dulu."),
    "tidur": ("Bicarakan pola tidur", "Jam tidurnya termasuk seperempat terendah di {group}."),
    "olahraga": ("Ajak ikut kegiatan fisik terjadwal", "Hari olahraganya termasuk seperempat terendah di {group}."),
    "belajar": ("Dampingi pengaturan waktu belajar",
                "Jam belajarnya termasuk seperempat tertinggi, atau nilainya seperempat terendah, di {group}."),
    "chill": ("Cukup dipantau", "Tidak ada area yang menonjol. Pantau secara berkala."),
}
PLAIN_LABELS = {PREDICTION: "Perkiraan tingkat kecemasan", "burnout_score": "Kelelahan",
                "financial_stress": "Tekanan keuangan", "family_expectation": "Tuntutan keluarga"}
SHORT_ACTION = {"konseling": "Konseling", "tidur": "Pola tidur", "olahraga": "Kegiatan fisik",
                "belajar": "Waktu belajar", "chill": "Dipantau"}


def fmt(x: float, digits: int = 1) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def levels(closeness: pd.Series, high_share: float = DEFAULT_HIGH_SHARE,
           mid_share: float = DEFAULT_MID_SHARE) -> pd.Series:
    """Tinggi = top `high_share` by Ci, Sedang = the next `mid_share`, Rendah = the rest.

    Uses the same quantile cut as the Konseling rule, so Tinggi and Konseling always coincide
    when high_share equals the counseling share.
    """
    if not 0 < high_share < 1 or not 0 <= mid_share < 1 or high_share + mid_share > 1:
        raise ValueError("level shares must satisfy 0 < tinggi < 1, 0 <= sedang, tinggi + sedang <= 1")
    hi = np.quantile(closeness, 1 - high_share)
    mid = np.quantile(closeness, 1 - high_share - mid_share) if mid_share > 0 else np.inf
    out = pd.Series("rendah", index=closeness.index)
    out[closeness >= mid] = "sedang"
    out[closeness >= hi] = "tinggi"
    return out


def score(closeness: pd.Series) -> pd.Series:
    """0-100, one decimal."""
    return (closeness * 100).round(1)


def driver_shares(res: CohortResult) -> pd.DataFrame:
    """Per student and criterion: share of the distance from the safest profile (D-^2) it accounts for.

    A large share means this criterion is what makes the student look urgent. Rows sum to 1
    (0 for a student identical to the safest profile).
    """
    sq = (res.topsis.weighted - res.topsis.ideal_worst) ** 2
    total = sq.sum(axis=1)
    return sq.div(total.where(total > 0, 1.0), axis=0)


def worse_than_median(res: CohortResult) -> pd.DataFrame:
    """True where a student is on the "needs attention" side of the group median for that criterion.

    Only such criteria are named as reasons: calling study hours "tinggi" for a student with ordinary
    study hours would be wrong, even if that criterion contributes most to a low score.
    """
    x = res.topsis.matrix
    med = x.median()
    return pd.DataFrame({k: (x[k] > med[k]) if kind == "benefit" else (x[k] < med[k])
                         for k, kind in res.topsis.kinds.items()}, index=x.index)


def top_factor(res: CohortResult) -> pd.Series:
    """Short label of each student's main driver, or "–" when nothing is worse than the group median."""
    shares = driver_shares(res).where(worse_than_median(res), 0.0)
    best = shares.idxmax(axis=1).map(lambda k: PHRASES[k].short)
    return best.where(shares.max(axis=1) > 0, "–")


def drivers(res: CohortResult, sid: str, n: int = 3, group: str = "kelompok") -> list[dict]:
    """Up to n criteria driving one student's score, in words, with the group median for comparison."""
    shares = driver_shares(res).loc[sid].where(worse_than_median(res).loc[sid], 0.0).sort_values(ascending=False)
    out = []
    for key, share in shares.head(n).items():
        if share <= 0:
            break
        p = PHRASES[key]
        value = float(res.topsis.matrix.at[sid, key])
        median = float(res.topsis.matrix[key].median())
        unit = f" {p.unit}" if p.unit else ""
        out.append({"key": key, "label": p.short, "detail": p.detail.format(x=fmt(value, p.digits)),
                    "compare": f"median {group} {fmt(median, p.digits)}{unit}", "share": float(share)})
    return out


def actions(res: CohortResult, sid: str, group: str = "kelompok ini") -> list[dict]:
    rec = res.recs.loc[sid]
    keys = (["referral"] if rec["referral"] else []) + [rec["label"]] + list(rec["also"])
    return [{"key": k, "title": ACTIONS[k][0], "text": ACTIONS[k][1].format(group=group), "primary": i == 0}
            for i, k in enumerate(keys)]


def short_action(res: CohortResult) -> pd.Series:
    rec = res.recs
    base = rec["label"].map(SHORT_ACTION)
    return base.where(~rec["referral"], "Rujukan psikolog")


def criteria_profile(res: CohortResult, sid: str) -> list[dict]:
    """All 8 criteria for one student: value, group median and position in the group.

    `concern` = share of the other students this one is more concerning than on that criterion
    (higher value for "makin tinggi" criteria, lower value for "makin rendah" ones), 0..1.
    """
    x = res.topsis.matrix
    others = x.drop(index=sid)
    worse = worse_than_median(res).loc[sid]
    out = []
    for c in CRITERIA:
        p = PHRASES[c.key]
        v = float(x.at[sid, c.key])
        col = others[c.key]
        concern = (col < v).mean() if c.kind == "benefit" else (col > v).mean()
        out.append({"code": c.code, "label": PLAIN_LABELS.get(c.key, c.label), "unit": p.unit, "digits": p.digits,
                    "direction": "tinggi = perlu perhatian" if c.kind == "benefit" else "rendah = perlu perhatian",
                    "value": v, "median": float(x[c.key].median()),
                    "concern": float(concern) if len(col) else 0.0, "worse": bool(worse[c.key])})
    return out
