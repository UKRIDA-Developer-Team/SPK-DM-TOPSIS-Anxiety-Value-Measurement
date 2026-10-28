"""The one table format the rest of the app accepts: one row per student.

    student_id | age | gender | study_hours_per_day | ... | burnout_score | [anxiety_score] | [source]

Every loader (synthetic data, a CSV/Excel table, a questionnaire export, later a database) must
produce this format through `validate()`. TOPSIS and the model never see raw files.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from ..criteria import FEATURE_BY_KEY, FEATURE_KEYS, GENDERS, NUMERIC_FEATURES, TARGET

ID = "student_id"
SOURCE = "source"
GENDER_ALIASES = {"male": "Male", "laki-laki": "Male", "laki laki": "Male", "l": "Male", "m": "Male",
                  "female": "Female", "perempuan": "Female", "p": "Female", "f": "Female",
                  "other": "Other", "lainnya": "Other"}


@dataclass
class StudentData:
    frame: pd.DataFrame                 # index = student_id; the 11 features [+ anxiety_score, source]
    name: str                           # short name shown in the UI
    description: str
    is_dummy: bool = False
    report: dict = field(default_factory=dict)

    @property
    def has_measured_anxiety(self) -> bool:
        return TARGET in self.frame and self.frame[TARGET].notna().any()


def validate(raw: pd.DataFrame, id_prefix: str = "S") -> tuple[pd.DataFrame, dict]:
    """Check and clean a student table. Returns (clean frame, report).

    Rows with a missing or out-of-range feature are dropped and listed in the report, never
    filled in: a guessed value would change a student's rank without anyone noticing.
    """
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]
    missing_cols = [c for c in FEATURE_KEYS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"kolom tidak ditemukan: {', '.join(missing_cols)}. Kolom yang dibutuhkan: "
                         f"{', '.join(FEATURE_KEYS)} (ditambah {ID} dan {TARGET} bila ada)")

    if ID in df.columns:
        ids = df[ID].astype(str).str.strip()
        if ids.duplicated().any():
            raise ValueError(f"{ID} ganda: {', '.join(ids[ids.duplicated()].unique()[:5])}")
    else:
        ids = pd.Series([f"{id_prefix}{i + 1:04d}" for i in range(len(df))], index=df.index)
    df.index = pd.Index(ids, name=ID)

    report: dict = {"rows_in": int(len(df)), "invalid": {}}
    out = pd.DataFrame(index=df.index)
    gender = df["gender"].astype(str).str.strip().str.lower().map(GENDER_ALIASES)
    gender = gender.where(gender.isin(GENDERS))
    out["gender"] = gender
    for key in NUMERIC_FEATURES:
        f = FEATURE_BY_KEY[key]
        values = pd.to_numeric(df[key], errors="coerce")
        out[key] = values.where(values.between(f.low, f.high))
    out = out[list(FEATURE_KEYS)]
    if TARGET in df.columns:
        target = pd.to_numeric(df[TARGET], errors="coerce")
        out[TARGET] = target.where(target.between(0, 10))
    if SOURCE in df.columns:
        out[SOURCE] = df[SOURCE].astype(str)

    bad = out[list(FEATURE_KEYS)].isna()
    for key in FEATURE_KEYS:
        n = int(bad[key].sum())
        if n:
            report["invalid"][key] = n
    dropped = bad.any(axis=1)
    report["dropped_ids"] = out.index[dropped].tolist()
    report["rows_out"] = int((~dropped).sum())
    out = out[~dropped]
    if out.empty:
        raise ValueError("tidak ada baris yang valid; periksa rentang nilai dan kolom gender")
    return out, report
