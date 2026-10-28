"""Decision rules applied after TOPSIS: one intervention per student, plus a safety referral.

1. Konseling      if Ci is in the top 20% of the group being ranked (Ci >= 80th percentile; the share is
                  configurable and is the same cut as the app's "Tinggi" priority level).
2. Otherwise the student's *dominant* weak area, among those that apply:
       Olahraga   exercise days  < Q1
       Belajar    study hours    > Q3   or   report grade < Q1
       Tidur      sleep hours    < Q1
   "Dominant" = the area where the student is furthest into the tail, measured as the share of
   the tail covered: (Q1 - x) / (Q1 - min) for a "< Q1" test, (x - Q3) / (max - Q3) for "> Q3".
3. Chill/Healing  if no area applies.
Other areas that apply are reported as "area lain".

Safety: predicted anxiety >= the model's referral threshold (90th percentile of predictions on the
reference data, an absolute value) -> "Konseling + rujukan profesional", whatever the label.

Quartiles and the 20% cut are taken from the group being ranked, as in the team's notebook.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .criteria import PREDICTION

COUNSELING_SHARE = 0.20
REFERRAL = "Konseling + rujukan profesional"


@dataclass(frozen=True)
class Intervention:
    key: str
    label: str
    action: str


INTERVENTIONS = {
    "konseling": Intervention("konseling", "Konseling", "Konseling individual dengan guru BK."),
    "olahraga": Intervention("olahraga", "Olahraga", "Program aktivitas fisik terjadwal."),
    "belajar": Intervention("belajar", "Belajar", "Pendampingan manajemen waktu dan strategi belajar."),
    "tidur": Intervention("tidur", "Tidur", "Program perbaikan pola tidur (sleep hygiene)."),
    "chill": Intervention("chill", "Chill/Healing", "Relaksasi dan kegiatan wellness umum (prioritas rendah)."),
}
AREAS = ("olahraga", "belajar", "tidur")   # tie-break order when two areas are equally severe


@dataclass
class Thresholds:
    counseling_ci: float          # 80th percentile of Ci in the group
    exercise_q1: float
    study_q3: float
    grade_q1: float
    sleep_q1: float
    lows: dict[str, float]        # group minimum per tested column
    highs: dict[str, float]       # group maximum per tested column
    referral: float               # absolute predicted-anxiety threshold
    counseling_share: float = COUNSELING_SHARE

    def rows(self) -> list[tuple[str, str, float]]:
        return [("Konseling", "Cᵢ ≥ persentil 80 kelompok", self.counseling_ci),
                ("Olahraga", "Hari olahraga < Q1", self.exercise_q1),
                ("Belajar", "Jam belajar > Q3", self.study_q3),
                ("Belajar", "Nilai rapor < Q1", self.grade_q1),
                ("Tidur", "Jam tidur < Q1", self.sleep_q1),
                ("Rujukan", "Prediksi kecemasan ≥ ambang rujukan", self.referral)]


def thresholds(students: pd.DataFrame, closeness: pd.Series, referral: float,
               share: float = COUNSELING_SHARE) -> Thresholds:
    """share = fraction of the group (top by Ci) that gets Konseling; the app's "Tinggi" priority level."""
    if not 0 < share < 1:
        raise ValueError("counseling share must be between 0 and 1")
    cols = ["physical_activity", "study_hours_per_day", "academic_performance", "sleep_hours"]
    return Thresholds(
        counseling_ci=float(np.quantile(closeness, 1 - share)),
        exercise_q1=float(students["physical_activity"].quantile(0.25)),
        study_q3=float(students["study_hours_per_day"].quantile(0.75)),
        grade_q1=float(students["academic_performance"].quantile(0.25)),
        sleep_q1=float(students["sleep_hours"].quantile(0.25)),
        lows={c: float(students[c].min()) for c in cols},
        highs={c: float(students[c].max()) for c in cols},
        referral=float(referral),
        counseling_share=float(share),
    )


def _below(x: pd.Series, q: float, low: float) -> pd.Series:
    """Severity of x < q: 0 when not below, else the share of [low, q) covered, in (0, 1]."""
    span = q - low
    sev = (q - x) / span if span > 0 else pd.Series(1.0, index=x.index)
    return sev.where(x < q, 0.0).clip(0, 1)


def _above(x: pd.Series, q: float, high: float) -> pd.Series:
    span = high - q
    sev = (x - q) / span if span > 0 else pd.Series(1.0, index=x.index)
    return sev.where(x > q, 0.0).clip(0, 1)


def severities(students: pd.DataFrame, t: Thresholds) -> pd.DataFrame:
    """Per student and area: 0 = rule not met, >0 = how far into the tail (bigger = more severe)."""
    return pd.DataFrame({
        "olahraga": _below(students["physical_activity"], t.exercise_q1, t.lows["physical_activity"]),
        "belajar": pd.concat([
            _above(students["study_hours_per_day"], t.study_q3, t.highs["study_hours_per_day"]),
            _below(students["academic_performance"], t.grade_q1, t.lows["academic_performance"]),
        ], axis=1).max(axis=1),
        "tidur": _below(students["sleep_hours"], t.sleep_q1, t.lows["sleep_hours"]),
    }, index=students.index)


def recommend(students: pd.DataFrame, closeness: pd.Series, t: Thresholds, detail: bool = True) -> pd.DataFrame:
    """students must hold the features and the predicted anxiety column.

    detail=False skips the per-student "area lain" lists (used by the sensitivity reruns).
    """
    sev = severities(students, t)
    counseling = closeness >= t.counseling_ci
    dominant = sev[list(AREAS)].idxmax(axis=1).where(sev.max(axis=1) > 0, "chill")
    label = dominant.where(~counseling, "konseling")
    also = [[] for _ in range(len(students))]
    if detail:
        values, labels = sev[list(AREAS)].to_numpy(), label.to_numpy()
        order = np.argsort(-values, axis=1, kind="stable")      # most severe first, ties in AREAS order
        also = [[AREAS[j] for j in order[r] if values[r, j] > 0 and AREAS[j] != labels[r]]
                for r in range(len(values))]
    referral = students[PREDICTION] >= t.referral
    final = label.map(lambda k: INTERVENTIONS[k].label).where(~referral, REFERRAL)
    return pd.DataFrame({
        "counseling": counseling,
        "sev_olahraga": sev["olahraga"], "sev_belajar": sev["belajar"], "sev_tidur": sev["tidur"],
        "label": label,
        "label_text": label.map(lambda k: INTERVENTIONS[k].label),
        "also": also,
        "referral": referral,
        "final": final,
    }, index=students.index)
