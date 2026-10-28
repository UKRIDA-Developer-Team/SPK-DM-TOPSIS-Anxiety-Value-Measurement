"""How much do rankings and labels depend on the weights?

For each criterion c and change d in DELTAS: w'_c = w_c * (1 + d), then all weights are rescaled
to sum to 1, and the full TOPSIS + rules are run again on the same group (same quartiles; the
Konseling cut is recomputed from the new Ci, since it is defined as the top 20%).
"""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

from . import recommend
from .criteria import CRITERIA, KINDS
from .pipeline import CohortResult, criteria_matrix
from .topsis import normalize_weights, topsis
from .weights import spearman

DELTAS = (-0.20, -0.10, 0.10, 0.20)


def perturb(weights: Mapping[str, float], key: str, delta: float) -> dict[str, float]:
    w = dict(weights)
    w[key] = w[key] * (1 + delta)
    return normalize_weights(w, list(weights)).to_dict()


def _rerun(base: CohortResult, weights: dict[str, float]):
    res = topsis(criteria_matrix(base.students), weights, KINDS)
    thr = recommend.Thresholds(**{**base.thresholds.__dict__,
                                  "counseling_ci": float(np.quantile(res.closeness, 1 - base.thresholds.counseling_share))})
    recs = recommend.recommend(base.students, res.closeness, thr, detail=False)
    return res, recs


def scenarios(base: CohortResult):
    for c in CRITERIA:
        for d in DELTAS:
            w = perturb(base.weights, c.key, d)
            yield c, d, w, *_rerun(base, w)


def group(base: CohortResult) -> pd.DataFrame:
    """Per scenario: rank agreement with the base ranking and share of labels unchanged."""
    rows = []
    base_label = base.recs["label"]
    base_top = set(base.recs.index[base.recs["counseling"]])
    for c, d, _, res, recs in scenarios(base):
        top = set(recs.index[recs["counseling"]])
        rows.append({"code": c.code, "criterion": c.label, "delta": d,
                     "spearman": spearman(base.topsis.closeness, res.closeness),
                     "labels_unchanged": float((recs["label"] == base_label).mean()),
                     "konseling_kept": len(top & base_top) / max(1, len(base_top))})
    return pd.DataFrame(rows)


def student(base: CohortResult, student_id: str) -> pd.DataFrame:
    """Per scenario: one student's Ci, rank and label, and whether the label changed."""
    rows = []
    base_label = base.recs.at[student_id, "label"]
    for c, d, _, res, recs in scenarios(base):
        label = recs.at[student_id, "label"]
        rows.append({"code": c.code, "criterion": c.label, "delta": d,
                     "closeness": float(res.closeness[student_id]), "rank": int(res.rank[student_id]),
                     "label": recommend.INTERVENTIONS[label].label, "changed": label != base_label})
    return pd.DataFrame(rows)
