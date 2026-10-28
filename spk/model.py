"""Data mining part 1: a Random Forest that predicts anxiety (0-10) from the 11 features.

The prediction becomes TOPSIS criterion C3. Hyperparameters follow the team's notebook.
`train()` holds out 20% of the students; their IDs are saved so validation always uses students
the model never saw.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split

from .criteria import FEATURE_KEYS, GENDERS, PREDICTION, TARGET

RF_PARAMS = dict(n_estimators=200, min_samples_split=2, min_samples_leaf=2, max_features="sqrt",
                 max_depth=10, random_state=42, n_jobs=-1)
GENDER_CODES = {g: i for i, g in enumerate(GENDERS)}
HOLDOUT_SHARE = 0.2
SEED = 42
SAFETY_QUANTILE = 0.90   # referral threshold = this quantile of predictions on the reference data


@dataclass
class TrainedModel:
    model: RandomForestRegressor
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


def predict(trained: TrainedModel | RandomForestRegressor, features: pd.DataFrame) -> pd.Series:
    model = trained.model if isinstance(trained, TrainedModel) else trained
    pred = np.clip(model.predict(encode(features)), 0, 10)
    return pd.Series(pred, index=features.index, name=PREDICTION)


def metrics(actual, predicted) -> dict[str, float]:
    return {"mae": float(mean_absolute_error(actual, predicted)),
            "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
            "r2": float(r2_score(actual, predicted))}


def train(students: pd.DataFrame, source: str) -> TrainedModel:
    """Fit on 80% of `students` (needs the measured anxiety column), evaluate on the other 20%."""
    data = students.dropna(subset=[TARGET])
    train_df, hold_df = train_test_split(data, test_size=HOLDOUT_SHARE, random_state=SEED)
    x_train, y_train = encode(train_df), train_df[TARGET]
    model = RandomForestRegressor(**RF_PARAMS).fit(x_train, y_train)

    cv = cross_val_score(RandomForestRegressor(**RF_PARAMS), x_train, y_train,
                         cv=KFold(5, shuffle=True, random_state=SEED), scoring="neg_mean_absolute_error")
    hold_pred = np.clip(model.predict(encode(hold_df)), 0, 10)
    baseline = np.full(len(hold_df), y_train.mean())
    all_pred = np.clip(model.predict(encode(data)), 0, 10)
    card = {
        "trained_on": source,
        "trained_date": date.today().isoformat(),
        "sklearn_version": sklearn.__version__,
        "features": list(FEATURE_KEYS),
        "params": {k: v for k, v in RF_PARAMS.items() if k != "n_jobs"},
        "n_train": int(len(train_df)),
        "n_holdout": int(len(hold_df)),
        "cv_mae_mean": float(-cv.mean()),
        "cv_mae_std": float(cv.std()),
        "holdout": metrics(hold_df[TARGET], hold_pred),
        "baseline_holdout": metrics(hold_df[TARGET], baseline),
        "feature_importance": dict(zip(FEATURE_KEYS, map(float, model.feature_importances_))),
        "safety_quantile": SAFETY_QUANTILE,
        "safety_threshold": float(np.quantile(all_pred, SAFETY_QUANTILE)),
        "holdout_ids": [str(i) for i in hold_df.index],
    }
    return TrainedModel(model, card)


def save(trained: TrainedModel, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    joblib.dump(trained.model, directory / "rf_anxiety.joblib", compress=3)
    (directory / "model_card.json").write_text(json.dumps(trained.card, indent=2))


def load(directory: Path) -> TrainedModel:
    model_path, card_path = directory / "rf_anxiety.joblib", directory / "model_card.json"
    if not model_path.exists() or not card_path.exists():
        raise FileNotFoundError(f"no trained model in {directory}; run: python scripts/train_model.py")
    card = json.loads(card_path.read_text())
    if card.get("sklearn_version") != sklearn.__version__:
        raise RuntimeError(f"model was saved with scikit-learn {card.get('sklearn_version')}, "
                           f"installed is {sklearn.__version__}; retrain with scripts/train_model.py")
    return TrainedModel(joblib.load(model_path), card)
