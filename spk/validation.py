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

from . import recommend
from .criteria import CRITERIA, KINDS, PREDICTION, TARGET
from .inference import metrics
from .pipeline import criteria_matrix
from .topsis import topsis
from .weights import spearman

WEAK = 0.10   # |rho| below this is reported as "lemah" (no clear relationship either way)
MIN_GROUP = 5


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


def prediction_fairness(students: pd.DataFrame, min_group: int = MIN_GROUP) -> pd.DataFrame:
    """Holdout prediction accuracy across gender groups; groups smaller than `min_group` are suppressed."""
    labeled = students.dropna(subset=[TARGET, PREDICTION, "gender"])
    rows = []
    for gender, group in labeled.groupby("gender", sort=True):
        n = int(len(group))
        if n < min_group:
            rows.append({"gender": str(gender), "n": n, "suppressed": True,
                         "mae": None, "rmse": None, "mean_pred": None, "mean_actual": None})
            continue
        m = metrics(group[TARGET], group[PREDICTION])
        rows.append({
            "gender": str(gender), "n": n, "suppressed": False,
            "mae": m["mae"], "rmse": m["rmse"],
            "mean_pred": float(group[PREDICTION].mean()),
            "mean_actual": float(group[TARGET].mean()),
        })
    return pd.DataFrame(rows)


def recommendation_fairness(students: pd.DataFrame, recs: pd.DataFrame, min_group: int = MIN_GROUP) -> pd.DataFrame:
    """Intervention label and referral shares by gender; groups smaller than `min_group` are suppressed."""
    labels = list(recommend.INTERVENTIONS)
    aligned = recs.reindex(students.index)
    rows = []
    for gender, group in students.dropna(subset=["gender"]).groupby("gender", sort=True):
        n = int(len(group))
        sub = aligned.loc[group.index]
        if n < min_group:
            rows.append({"gender": str(gender), "n": n, "suppressed": True,
                         **{k: None for k in labels}, "referral": None})
            continue
        shares = {k: float((sub["label"] == k).mean()) for k in labels}
        shares["referral"] = float(sub["referral"].mean())
        rows.append({"gender": str(gender), "n": n, "suppressed": False, **shares})
    return pd.DataFrame(rows)


def batch_evaluation(students: pd.DataFrame, closeness: pd.Series, min_rows: int = MIN_GROUP) -> dict[str, float] | None:
    """Evaluate active model and TOPSIS ranking on a batch that includes measured anxiety."""
    if TARGET not in students or PREDICTION not in students:
        return None
    labeled = students.dropna(subset=[TARGET, PREDICTION])
    if len(labeled) < min_rows:
        return None
    m = metrics(labeled[TARGET], labeled[PREDICTION])
    agree = ranking_agreement(closeness.reindex(labeled.index), labeled[TARGET])
    return {
        "n": int(len(labeled)),
        "mae": m["mae"], "rmse": m["rmse"], "r2": m["r2"],
        "spearman": agree["spearman"], "top20_hit": agree["top20_hit"],
    }
