"""How much do rankings and labels depend on the weights?

For each criterion c and change d in DELTAS: w'_c = w_c * (1 + d), then all weights are rescaled
to sum to 1, and the full TOPSIS + rules are run again on the same group (same quartiles; the
Konseling cut is recomputed from the new Ci, since it is defined as the top 20%).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import recommend
from .criteria import CRITERIA
from .pipeline import CohortResult
from .topsis import normalize_weights
from .weights import spearman

DELTAS = (-0.20, -0.10, 0.10, 0.20)
_KEYS = [c.key for c in CRITERIA]


def perturb(weights: Mapping[str, float], key: str, delta: float) -> dict[str, float]:
    w = dict(weights)
    w[key] = w[key] * (1 + delta)
    return normalize_weights(w, list(weights)).to_dict()


@dataclass(frozen=True)
class _Prepared:
    index: pd.Index
    sq_best: np.ndarray
    sq_worst: np.ndarray
    non_counseling: np.ndarray
    share: float
    base_ci: pd.Series
    base_labels: np.ndarray
    base_top: np.ndarray


def _prepare(base: CohortResult) -> _Prepared:
    """Precompute weight-independent TOPSIS normalized gaps and non-counseling rule labels."""
    r = base.topsis.normalized[_KEYS].to_numpy(dtype=float)
    is_benefit = np.array([base.topsis.kinds[k] == "benefit" for k in _KEYS])
    r_best = np.where(is_benefit, r.max(axis=0), r.min(axis=0))
    r_worst = np.where(is_benefit, r.min(axis=0), r.max(axis=0))
    sev = recommend.severities(base.students, base.thresholds)
    non_counseling = sev[list(recommend.AREAS)].idxmax(axis=1).where(sev.max(axis=1) > 0, "chill").to_numpy()
    return _Prepared(
        index=base.students.index,
        sq_best=(r - r_best) ** 2,
        sq_worst=(r - r_worst) ** 2,
        non_counseling=non_counseling,
        share=base.thresholds.counseling_share,
        base_ci=base.topsis.closeness,
        base_labels=base.recs["label"].to_numpy(),
        base_top=base.recs["counseling"].to_numpy(dtype=bool),
    )


def _eval_weights(prep: _Prepared, w_vec: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    w2 = w_vec ** 2
    d_best = np.sqrt(prep.sq_best @ w2)
    d_worst = np.sqrt(prep.sq_worst @ w2)
    denom = d_best + d_worst
    ci = np.where(denom > 0, d_worst / np.where(denom > 0, denom, 1.0), 0.5)
    counseling = ci >= np.quantile(ci, 1 - prep.share)
    labels = np.where(counseling, "konseling", prep.non_counseling)
    return ci, counseling, labels


def _weights_vector(weights: Mapping[str, float]) -> np.ndarray:
    norm = normalize_weights(weights, _KEYS)
    return norm.to_numpy(dtype=float)


def group(base: CohortResult) -> pd.DataFrame:
    """Per scenario: rank agreement with the base ranking and share of labels unchanged."""
    prep = _prepare(base)
    base_top_count = max(1, int(prep.base_top.sum()))
    rows = []
    for c in CRITERIA:
        for d in DELTAS:
            w_vec = _weights_vector(perturb(base.weights, c.key, d))
            ci, counseling, labels = _eval_weights(prep, w_vec)
            rows.append({
                "code": c.code, "criterion": c.label, "delta": d,
                "spearman": spearman(prep.base_ci, pd.Series(ci, index=prep.index)),
                "labels_unchanged": float((labels == prep.base_labels).mean()),
                "konseling_kept": float((counseling & prep.base_top).sum() / base_top_count),
            })
    return pd.DataFrame(rows)


def student(base: CohortResult, student_id: str) -> pd.DataFrame:
    """Per scenario: one student's Ci, rank and label, and whether the label changed."""
    prep = _prepare(base)
    pos = prep.index.get_loc(student_id)
    base_label = prep.base_labels[pos]
    rows = []
    for c in CRITERIA:
        for d in DELTAS:
            w_vec = _weights_vector(perturb(base.weights, c.key, d))
            ci, _, labels = _eval_weights(prep, w_vec)
            ranks = pd.Series(ci).round(12).rank(method="dense", ascending=False).astype(int)
            label = str(labels[pos])
            rows.append({
                "code": c.code, "criterion": c.label, "delta": d,
                "closeness": float(ci[pos]), "rank": int(ranks.iloc[pos]),
                "label": recommend.INTERVENTIONS[label].label, "changed": label != base_label,
            })
    return pd.DataFrame(rows)


def stability(base: CohortResult, n: int = 100, pct: float = 0.1, seed: int = 42) -> dict[str, float]:
    """Random simultaneous perturbations U(1 - pct, 1 + pct) across all weights, repeated n times."""
    prep = _prepare(base)
    base_w = _weights_vector(base.weights)
    base_top_count = max(1, int(prep.base_top.sum()))
    rng = np.random.default_rng(seed)
    unchanged, kept, rhos = [], [], []
    for _ in range(n):
        w = base_w * rng.uniform(1 - pct, 1 + pct, size=len(base_w))
        w = w / w.sum()
        ci, counseling, labels = _eval_weights(prep, w)
        unchanged.append(float((labels == prep.base_labels).mean()))
        kept.append(float((counseling & prep.base_top).sum() / base_top_count))
        rhos.append(spearman(prep.base_ci, pd.Series(ci, index=prep.index)))
    return {
        "pct": pct, "iterations": n,
        "labels_unchanged": float(np.mean(unchanged)),
        "labels_min": float(np.min(unchanged)),
        "konseling_kept": float(np.mean(kept)),
        "spearman_mean": float(np.mean(rhos)),
        "spearman_min": float(np.min(rhos)),
    }
