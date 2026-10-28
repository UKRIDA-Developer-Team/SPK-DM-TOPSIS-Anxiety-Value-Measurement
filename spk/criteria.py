"""What the app measures: the 11 student features and the 8 TOPSIS criteria built from them.

Everything else (data loaders, model, TOPSIS, rules, web pages) refers to these definitions,
so a column is renamed or a criterion type is changed in one place only.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Kind = Literal["benefit", "cost"]


@dataclass(frozen=True)
class Feature:
    key: str          # column name in the student table
    label: str        # Indonesian label for the UI
    unit: str
    low: float        # plausible range; values outside it are rejected by the data layer
    high: float


# The 11 inputs of the Random Forest, in model order. Ranges cover the synthetic data and the
# questionnaire's answer options.
FEATURES: tuple[Feature, ...] = (
    Feature("age", "Usia", "tahun", 12, 30),
    Feature("gender", "Jenis kelamin", "Male/Female/Other", 0, 0),
    Feature("study_hours_per_day", "Jam belajar per hari", "jam", 0, 14),
    Feature("exam_pressure", "Tekanan ujian", "skala 1–10", 1, 10),
    Feature("academic_performance", "Nilai rata-rata rapor", "0–100", 0, 100),
    Feature("stress_level", "Tingkat stres", "skala 0–10", 0, 10),
    Feature("sleep_hours", "Jam tidur per malam", "jam", 3, 12),
    Feature("physical_activity", "Hari olahraga per minggu", "hari", 0, 7),
    Feature("financial_stress", "Tekanan finansial", "skala 0–10", 0, 10),
    Feature("family_expectation", "Ekspektasi keluarga", "skala 0–10", 0, 10),
    Feature("burnout_score", "Kelelahan (burnout)", "skala 0–10", 0, 10),
)
FEATURE_KEYS: tuple[str, ...] = tuple(f.key for f in FEATURES)
NUMERIC_FEATURES: tuple[str, ...] = tuple(k for k in FEATURE_KEYS if k != "gender")
GENDERS: tuple[str, ...] = ("Female", "Male", "Other")
FEATURE_BY_KEY = {f.key: f for f in FEATURES}

TARGET = "anxiety_score"          # measured anxiety (0–10); used to train and validate, never as a criterion
PREDICTION = "predicted_anxiety"  # Random Forest output (0–10); this one is criterion C3


@dataclass(frozen=True)
class Criterion:
    code: str
    key: str          # column in the decision matrix
    label: str
    unit: str
    kind: Kind        # benefit: higher value = more urgent; cost: lower value = more urgent
    reason: str


# Order and types follow the team's notebook (code/EskulSPK2026_Week8_TOPSIS_fix.ipynb).
CRITERIA: tuple[Criterion, ...] = (
    Criterion("C1", "study_hours_per_day", "Jam belajar per hari", "jam", "benefit",
              "Beban belajar yang panjang menambah tekanan."),
    Criterion("C2", "academic_performance", "Nilai rata-rata rapor", "0–100", "cost",
              "Nilai rendah dianggap tanda kesulitan akademik."),
    Criterion("C3", PREDICTION, "Prediksi kecemasan (Random Forest)", "0–10", "benefit",
              "Inti masalah yang disaring: makin tinggi, makin perlu ditangani."),
    Criterion("C4", "sleep_hours", "Jam tidur per malam", "jam", "cost",
              "Tidur pendek memperburuk kondisi."),
    Criterion("C5", "physical_activity", "Hari olahraga per minggu", "hari", "cost",
              "Jarang olahraga berarti kurang penyaluran stres."),
    Criterion("C6", "financial_stress", "Tekanan finansial", "0–10", "benefit",
              "Tekanan ekonomi menambah beban."),
    Criterion("C7", "family_expectation", "Ekspektasi keluarga", "0–10", "benefit",
              "Tuntutan keluarga yang tinggi menambah tekanan."),
    Criterion("C8", "burnout_score", "Kelelahan (burnout)", "0–10", "benefit",
              "Kelelahan tinggi butuh pemulihan."),
)
CRITERION_KEYS: tuple[str, ...] = tuple(c.key for c in CRITERIA)
CRITERION_BY_CODE = {c.code: c for c in CRITERIA}
CRITERION_BY_KEY = {c.key: c for c in CRITERIA}
KINDS: dict[str, Kind] = {c.key: c.kind for c in CRITERIA}


def label(key: str) -> str:
    """UI label for a feature or criterion column."""
    if key in CRITERION_BY_KEY:
        return CRITERION_BY_KEY[key].label
    if key in FEATURE_BY_KEY:
        return FEATURE_BY_KEY[key].label
    return {TARGET: "Kecemasan terukur"}.get(key, key)
