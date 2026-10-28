"""TOPSIS (Hwang & Yoon, 1981), every step kept so it can be shown and checked.

Input:  a decision matrix (rows = alternatives, columns = criteria), one weight and one type
        (benefit/cost) per criterion.
Output: a TopsisResult holding the normalized matrix, weighted matrix, ideal solutions,
        distances, closeness coefficient Ci and rank.

This module knows nothing about students, files or labels. It ranks whatever matrix it gets.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

KINDS = ("benefit", "cost")


@dataclass
class TopsisResult:
    matrix: pd.DataFrame        # X: raw decision matrix
    norms: pd.Series            # sqrt(sum_i x_ij^2) per criterion
    normalized: pd.DataFrame    # R: r_ij = x_ij / norm_j
    weights: pd.Series          # w_j, sum = 1
    weighted: pd.DataFrame      # V: v_ij = w_j * r_ij
    ideal_best: pd.Series       # A+: best value per criterion (max for benefit, min for cost)
    ideal_worst: pd.Series      # A-: worst value per criterion
    d_best: pd.Series           # D+_i: distance to A+
    d_worst: pd.Series          # D-_i: distance to A-
    closeness: pd.Series        # Ci = D- / (D+ + D-), 0..1, higher = closer to A+
    rank: pd.Series             # 1 = highest Ci; ties share the best rank (1, 2, 2, 4)
    kinds: dict[str, str]
    warnings: list[str] = field(default_factory=list)

    def table(self) -> pd.DataFrame:
        """D+, D-, Ci and rank per alternative, sorted by rank."""
        out = pd.DataFrame({"d_best": self.d_best, "d_worst": self.d_worst,
                            "closeness": self.closeness, "rank": self.rank})
        return out.sort_values(["rank", "closeness"], ascending=[True, False], kind="stable")

    def steps(self, alternative) -> pd.DataFrame:
        """Every intermediate value for one alternative, one row per criterion."""
        v = self.weighted.loc[alternative]
        return pd.DataFrame({
            "kind": pd.Series(self.kinds),
            "x": self.matrix.loc[alternative],
            "norm": self.norms,
            "r": self.normalized.loc[alternative],
            "w": self.weights,
            "v": v,
            "a_best": self.ideal_best,
            "a_worst": self.ideal_worst,
            "sq_best": (v - self.ideal_best) ** 2,
            "sq_worst": (v - self.ideal_worst) ** 2,
        })


def normalize_weights(weights: Mapping[str, float], criteria) -> pd.Series:
    """Validate weights for the given criteria and rescale them to sum to 1."""
    criteria = list(criteria)
    missing = [c for c in criteria if c not in weights]
    extra = [c for c in weights if c not in criteria]
    if missing or extra:
        raise ValueError(f"weights do not match the criteria (missing {missing}, unknown {extra})")
    w = pd.Series({c: float(weights[c]) for c in criteria})
    if not np.isfinite(w).all():
        raise ValueError("weights must be finite numbers")
    if (w < 0).any():
        raise ValueError(f"weights must not be negative: {w[w < 0].to_dict()}")
    if w.sum() <= 0:
        raise ValueError("at least one weight must be positive")
    return w / w.sum()


def topsis(matrix: pd.DataFrame, weights: Mapping[str, float], kinds: Mapping[str, str]) -> TopsisResult:
    """Run TOPSIS on `matrix`. Columns must match the keys of `weights` and `kinds`."""
    if matrix.empty:
        raise ValueError("the decision matrix has no alternatives")
    if matrix.index.has_duplicates:
        raise ValueError("alternative IDs must be unique")
    criteria = list(matrix.columns)
    bad_kind = {c: kinds.get(c) for c in criteria if kinds.get(c) not in KINDS}
    if bad_kind:
        raise ValueError(f"every criterion needs kind 'benefit' or 'cost': {bad_kind}")
    x = matrix.apply(pd.to_numeric, errors="coerce").astype(float)
    if x.isna().any().any():
        rows = x.index[x.isna().any(axis=1)].tolist()[:5]
        raise ValueError(f"the decision matrix has missing or non-numeric values (e.g. rows {rows})")
    w = normalize_weights(weights, criteria)
    warnings: list[str] = []

    # Step 1-2: vector normalization. A column of zeros has no direction; its r stays 0.
    norms = np.sqrt((x ** 2).sum(axis=0))
    zero = norms[norms == 0].index.tolist()
    if zero:
        warnings.append(f"criteria with all-zero values were ignored: {zero}")
    r = x.div(norms.where(norms > 0, 1.0), axis=1)

    # Step 3: weighted normalized matrix.
    v = r.mul(w, axis=1)

    # Step 4: ideal solutions from the alternatives being ranked.
    is_benefit = pd.Series({c: kinds[c] == "benefit" for c in criteria})
    best = v.max().where(is_benefit, v.min())
    worst = v.min().where(is_benefit, v.max())

    # Step 5: Euclidean distances.
    d_best = np.sqrt(((v - best) ** 2).sum(axis=1))
    d_worst = np.sqrt(((v - worst) ** 2).sum(axis=1))

    # Step 6: closeness coefficient. D+ + D- = 0 only when the alternative equals both ideals,
    # i.e. all alternatives are identical; it is then neither better nor worse: Ci = 0.5.
    total = d_best + d_worst
    tied = total == 0
    if tied.any():
        warnings.append(f"{int(tied.sum())} alternative(s) equal both ideal solutions (all alternatives "
                        "identical on every criterion); their Ci is set to 0.5")
    ci = (d_worst / total.where(~tied, 1.0)).where(~tied, 0.5)

    # Step 7: rank, 1 = most preferred. Ci is rounded to 12 decimals so float noise does not break ties.
    rank = ci.round(12).rank(method="min", ascending=False).astype(int)

    return TopsisResult(matrix=x, norms=norms, normalized=r, weights=w, weighted=v,
                        ideal_best=best, ideal_worst=worst, d_best=d_best, d_worst=d_worst,
                        closeness=ci, rank=rank, kinds={c: kinds[c] for c in criteria},
                        warnings=warnings)
