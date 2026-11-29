"""Prediction and evaluation shared by the training tools and browser analysis."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np
import pandas as pd

from .criteria import FEATURE_KEYS, GENDERS, PREDICTION

GENDER_CODES = {g: i for i, g in enumerate(GENDERS)}


class Regressor(Protocol):
    def predict(self, features: pd.DataFrame) -> np.ndarray: ...


@dataclass
class TrainedModel:
    model: Regressor
    card: dict          # metrics, parameters, holdout IDs, safety threshold, provenance

    @property
    def safety_threshold(self) -> float:
        return float(self.card["safety_threshold"])

    @property
    def holdout_ids(self) -> list[str]:
        return list(self.card["holdout_ids"])


def encode(features: pd.DataFrame) -> pd.DataFrame:
    """The 11 features as numbers, in model order. Gender becomes 0/1/2."""
    x = features[list(FEATURE_KEYS)].copy()
    unknown = sorted(set(x["gender"].dropna()) - set(GENDER_CODES))
    if unknown:
        raise ValueError(f"unknown gender values {unknown}; expected {list(GENDERS)}")
    x["gender"] = x["gender"].map(GENDER_CODES)
    return x.astype(float)


def predict(trained: TrainedModel | Regressor, features: pd.DataFrame) -> pd.Series:
    model = trained.model if isinstance(trained, TrainedModel) else trained
    pred = np.clip(model.predict(encode(features)), 0, 10)
    return pd.Series(pred, index=features.index, name=PREDICTION)


def metrics(actual, predicted) -> dict[str, float]:
    actual = np.asarray(actual, dtype=float)
    error = actual - np.asarray(predicted, dtype=float)
    squared = np.square(error)
    residual = float(squared.sum())
    total = float(np.square(actual - actual.mean()).sum())
    r2 = 1 - residual / total if total else float(residual == 0)
    return {
        "mae": float(np.abs(error).mean()),
        "rmse": float(np.sqrt(squared.mean())),
        "r2": r2 if len(actual) > 1 else float("nan"),
    }
