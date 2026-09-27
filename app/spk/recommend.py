"""One call from a student's feature values to everything the result screen shows."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import config, topsis
from .model import predict

percentile = topsis.percentile


@dataclass
class Assessment:
    features: pd.Series        # the 11 model inputs
    criteria: pd.Series        # the 8 TOPSIS criteria values (incl. rf_anxiety_score)
    rf_score: float
    rf_percentile: float
    preference: float          # TOPSIS Ci, 0..1, higher = more urgent
    d_plus: float
    d_minus: float
    priority_percentile: float
    ci_q80: float              # Counseling threshold (top 20% of the reference)
    flags: pd.Series           # alternative -> label condition met
    label: str                 # first flag in rule order (notebook step 10)
    weights: dict
    steps: pd.DataFrame        # per-criterion calculation
    sensitivity: pd.DataFrame
    safety: bool

    @property
    def best(self) -> str:
        return self.label

    @property
    def also(self) -> list[str]:
        """Other areas whose rule condition is met, in rule order."""
        return [a for a in config.ALTERNATIVES if self.flags[a] and a != self.label and a != "Relaxation"]


def rf_quantiles(values) -> list[float]:
    return [float(v) for v in np.quantile(np.asarray(values, dtype=float), topsis.GRID)]


def criteria_frame(rf, df: pd.DataFrame) -> pd.DataFrame:
    crit = df[config.FEATURES].copy()
    crit["rf_anxiety_score"] = predict(rf, df)
    return crit


def reference_metadata(rf, population: pd.DataFrame, source: str) -> dict:
    """What the app needs to score one student later: TOPSIS reference + RF score quantiles."""
    crit = criteria_frame(rf, population)
    return {"topsis_reference": topsis.build_reference(crit, source=source),
            "reference_quantiles": {"rf_anxiety_score": rf_quantiles(crit["rf_anxiety_score"])}}


def assess(rf, meta: dict, features: dict | pd.Series, profile: str = "A") -> Assessment:
    ref = meta["topsis_reference"]
    row = pd.DataFrame([dict(features)])[config.FEATURES]
    crit = criteria_frame(rf, row)
    weights = topsis.profile_weights(profile, ref)
    dist = ref["ci"][topsis.scenario_key(profile)]
    scores = topsis.closeness(crit, weights, ref).iloc[0]
    flags = topsis.rule_flags(crit, pd.Series([scores["preference"]], index=crit.index), dist["q80"], ref)
    rf_score = float(crit["rf_anxiety_score"].iloc[0])
    rf_pct = percentile(rf_score, meta["reference_quantiles"]["rf_anxiety_score"])
    return Assessment(
        features=row.iloc[0],
        criteria=crit[config.CRITERIA].iloc[0],
        rf_score=rf_score,
        rf_percentile=rf_pct,
        preference=float(scores["preference"]),
        d_plus=float(scores["d_plus"]),
        d_minus=float(scores["d_minus"]),
        priority_percentile=percentile(float(scores["preference"]), dist["grid"]),
        ci_q80=dist["q80"],
        flags=flags.iloc[0],
        label=topsis.label(flags).iloc[0],
        weights=weights,
        steps=topsis.steps(crit, weights, ref),
        sensitivity=topsis.sensitivity(crit, profile, ref),
        safety=rf_pct >= config.SAFETY_PERCENTILE,
    )

