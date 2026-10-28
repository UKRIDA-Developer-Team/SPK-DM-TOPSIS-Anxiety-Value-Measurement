"""Data mining part 2: check the model and the decision against measured anxiety.

All checks use the held-out students (model.card["holdout_ids"]): the model never trained on them.

- ranking_agreement(): does a higher Ci go with higher measured anxiety?
      spearman   rank correlation between Ci and measured anxiety
      top20_hit  share of the 20% most anxious students (measured) that are also in the top 20% by Ci
- direction_check(): does the data support each criterion's benefit/cost type?
- compare_profiles(): the two numbers above for several weight settings.
"""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

from .criteria import CRITERIA, KINDS, TARGET
from .pipeline import criteria_matrix
from .topsis import topsis
from .weights import spearman

WEAK = 0.10   # |rho| below this is reported as "lemah" (no clear relationship either way)


def ranking_agreement(closeness: pd.Series, measured: pd.Series) -> dict[str, float]:
    measured = measured.reindex(closeness.index)
    top_ci = closeness >= np.quantile(closeness, 0.8)
    top_true = measured >= np.quantile(measured, 0.8)
    return {"spearman": spearman(closeness, measured),
            "top20_hit": float((top_ci & top_true).sum() / max(1, top_true.sum())),
            "n": int(len(closeness))}


def direction_check(students: pd.DataFrame) -> pd.DataFrame:
    """students: criteria columns + measured anxiety."""
    rows = []
    for c in CRITERIA:
        rho = spearman(students[c.key], students[TARGET])
        expected = 1 if c.kind == "benefit" else -1
        verdict = "lemah" if abs(rho) < WEAK else ("sesuai" if np.sign(rho) == expected else "berlawanan")
        rows.append({"code": c.code, "criterion": c.label, "kind": c.kind,
                     "expected": "+" if expected > 0 else "−", "rho": rho, "verdict": verdict})
    return pd.DataFrame(rows)


def compare_profiles(students: pd.DataFrame, profiles: Mapping[str, Mapping[str, float]]) -> pd.DataFrame:
    """students: criteria columns + measured anxiety. One row per weight profile."""
    rows = []
    for name, weights in profiles.items():
        ci = topsis(criteria_matrix(students), weights, KINDS).closeness
        rows.append({"profile": name, **ranking_agreement(ci, students[TARGET])})
    return pd.DataFrame(rows)
