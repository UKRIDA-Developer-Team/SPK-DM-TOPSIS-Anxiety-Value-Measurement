"""Where criterion weights come from. Every function returns {criterion key: weight}, summing to 1.

- equal():           1/8 each. The default, as in the team's notebook.
- custom():          any non-negative numbers typed by the user, rescaled to sum to 1.
- expert_ratings():  importance ratings (1-5) from BK teachers or a psychologist; w_j = mean_j / sum.
- data_driven():     optional profile from data mining: w_j proportional to |Spearman rho| between
                     criterion j and measured anxiety on students the model did not train on.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd

from .criteria import CRITERIA, CRITERION_BY_CODE, CRITERION_KEYS
from .topsis import normalize_weights

RATING_MIN, RATING_MAX = 1, 5


@dataclass(frozen=True)
class WeightProfile:
    key: str
    label: str
    weights: dict[str, float]
    note: str = ""


def equal() -> dict[str, float]:
    return {k: 1 / len(CRITERION_KEYS) for k in CRITERION_KEYS}


def custom(values: Mapping[str, float]) -> dict[str, float]:
    """Accepts criterion keys or codes (C1..C8)."""
    by_key = {CRITERION_BY_CODE[k].key if k in CRITERION_BY_CODE else k: v for k, v in values.items()}
    return normalize_weights(by_key, CRITERION_KEYS).to_dict()


def expert_ratings(ratings: pd.DataFrame) -> dict[str, float]:
    """One row per rater, one column per criterion (codes C1..C8 or keys), ratings 1-5.

    Raters may skip a criterion (empty cell); its mean is taken over the raters who rated it.
    """
    df = ratings.rename(columns=lambda c: CRITERION_BY_CODE[c].key if c in CRITERION_BY_CODE else c)
    missing = [k for k in CRITERION_KEYS if k not in df.columns]
    if missing:
        raise ValueError(f"expert ratings are missing criteria: {missing}")
    df = df[list(CRITERION_KEYS)].apply(pd.to_numeric, errors="coerce")
    if ((df < RATING_MIN) | (df > RATING_MAX)).any().any():
        raise ValueError(f"ratings must be between {RATING_MIN} and {RATING_MAX}")
    means = df.mean()
    if means.isna().any():
        raise ValueError(f"no rater rated: {means[means.isna()].index.tolist()}")
    return normalize_weights(means.to_dict(), CRITERION_KEYS).to_dict()


def spearman(a: pd.Series, b: pd.Series) -> float:
    """Spearman rank correlation (Pearson correlation of average ranks)."""
    return float(a.rank().corr(b.rank()))


def data_driven(criteria_matrix: pd.DataFrame, measured: pd.Series) -> dict[str, float]:
    """w_j proportional to |rho_j|, rho_j = Spearman(criterion j, measured anxiety).

    Pass held-out students only. The sign is ignored here: the direction of each criterion is set by
    its benefit/cost type, and validation.direction_check() reports where the data disagrees with it.
    """
    rho = {k: abs(spearman(criteria_matrix[k], measured)) for k in CRITERION_KEYS}
    return normalize_weights(rho, CRITERION_KEYS).to_dict()


def describe(weights: Mapping[str, float]) -> list[tuple[str, str, float]]:
    """(code, label, weight) rows for display."""
    return [(c.code, c.label, float(weights[c.key])) for c in CRITERIA]
