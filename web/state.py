"""Everything the pages need, loaded once at startup: model, reference data, validation results.

Ranking results are cached per (data set, weights), and uploads are kept in memory only (never
written to disk) and dropped after MAX_UPLOADS newer ones.
"""
from __future__ import annotations

import secrets
from collections import OrderedDict
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import pandas as pd

from spk import model, pipeline, sensitivity, validation, weights
from spk.criteria import CRITERIA, PREDICTION, TARGET
from spk.data.repository import demo_repository, read_table, reference_repository
from spk.data.schema import StudentData

ROOT = Path(__file__).resolve().parents[1]
MAX_UPLOADS = 10
MAX_CACHE = 24

PROFILE_LABELS = {"equal": "Sama rata", "expert": "Penilaian pakar", "data": "Berdasarkan data", "custom": "Atur sendiri"}
EXPERT_PATH = ROOT / "data" / "weights" / "expert_ratings.csv"


@dataclass
class Validation:
    n_calibration: int
    n_test: int
    profiles: pd.DataFrame      # validation.compare_profiles on the test half
    direction: pd.DataFrame     # validation.direction_check on the whole holdout


@dataclass
class Fairness:
    prediction: pd.DataFrame       # MAE/RMSE by gender on held-out students
    recommendation: pd.DataFrame   # intervention label shares by gender on reference data


@dataclass
class SensitivitySummary:
    stability: list[dict[str, float]]   # random +/-10% and +/-20% weight perturbations
    per_criterion: list[dict]           # % labels changed per criterion and delta


class AppState:
    def __init__(self):
        self.model = model.load(ROOT / "models")
        self.comparison = model.load_comparison(ROOT / "models")
        self.reference = reference_repository().load()
        self.demo = demo_repository().load()
        self.reference_pred = pipeline.with_prediction(self.reference.frame, self.model)[PREDICTION]
        self.uploads: OrderedDict[str, StudentData] = OrderedDict()
        self._cache: OrderedDict[tuple, pipeline.CohortResult] = OrderedDict()

    # ---------- weights ----------

    @cached_property
    def _holdout(self) -> pd.DataFrame | None:
        ids = [i for i in self.model.holdout_ids if i in self.reference.frame.index]
        if not ids or not self.reference.has_measured_anxiety:
            return None
        hold = self.reference.frame.loc[ids].copy()
        hold[PREDICTION] = self.reference_pred.loc[ids]
        return hold.dropna(subset=[TARGET])

    @cached_property
    def _halves(self) -> tuple[pd.DataFrame, pd.DataFrame] | None:
        """Holdout split in two: weights are fitted on the first half, scored on the second."""
        hold = self._holdout
        if hold is None or len(hold) < 20:
            return None
        order = hold.sort_index()
        return order.iloc[::2], order.iloc[1::2]

    @cached_property
    def data_weights(self) -> dict[str, float] | None:
        if self._halves is None:
            return None
        calib, _ = self._halves
        return weights.data_driven(calib, calib[TARGET])

    @cached_property
    def validation(self) -> Validation | None:
        if self._halves is None:
            return None
        calib, test = self._halves
        profiles = {PROFILE_LABELS["equal"]: weights.equal()}
        if self.expert_weights:
            profiles[PROFILE_LABELS["expert"]] = self.expert_weights
        if self.data_weights:
            profiles[PROFILE_LABELS["data"]] = self.data_weights
        return Validation(len(calib), len(test), validation.compare_profiles(test, profiles),
                          validation.direction_check(self._holdout))

    @cached_property
    def fairness(self) -> Fairness | None:
        hold = self._holdout
        if hold is None or hold.empty:
            return None
        ref_res = self.cohort("ref", weights.equal())
        return Fairness(
            prediction=validation.prediction_fairness(hold),
            recommendation=validation.recommendation_fairness(ref_res.students, ref_res.recs),
        )

    @cached_property
    def sensitivity_summary(self) -> SensitivitySummary:
        ref_res = self.cohort("ref", weights.equal())
        g = sensitivity.group(ref_res)
        rows = []
        for c in CRITERIA:
            sub = g[g["code"] == c.code].set_index("delta")
            rows.append({
                "code": c.code,
                "criterion": c.label,
                "deltas": {d: (1.0 - float(sub.at[d, "labels_unchanged"])) * 100.0 for d in sensitivity.DELTAS},
            })
        stab = [
            sensitivity.stability(ref_res, n=100, pct=0.10),
            sensitivity.stability(ref_res, n=100, pct=0.20),
        ]
        return SensitivitySummary(stability=stab, per_criterion=rows)

    @cached_property
    def expert_weights(self) -> dict[str, float] | None:
        """From data/weights/expert_ratings.csv (one row per rater, columns C1..C8, ratings 1-5), if present."""
        if not EXPERT_PATH.exists():
            return None
        return weights.expert_ratings(read_table(EXPERT_PATH).drop(columns=["rater"], errors="ignore"))

    def available_profiles(self) -> dict[str, bool]:
        return {"equal": True, "expert": self.expert_weights is not None, "data": self.data_weights is not None,
                "custom": True}

    def profile(self, key: str, custom: dict[str, float] | None = None) -> dict[str, float]:
        if key == "expert" and self.expert_weights:
            return self.expert_weights
        if key == "data" and self.data_weights:
            return self.data_weights
        if key == "custom" and custom:
            return weights.custom(custom)
        return weights.equal()

    # ---------- data sets ----------

    def dataset(self, src: str) -> StudentData:
        if src == "demo":
            return self.demo
        if src == "ref":
            return self.reference
        if src.startswith("upload:") and src[7:] in self.uploads:
            return self.uploads[src[7:]]
        raise KeyError(src)

    def add_upload(self, data: StudentData) -> str:
        token = secrets.token_urlsafe(8)
        self.uploads[token] = data
        while len(self.uploads) > MAX_UPLOADS:
            self.uploads.popitem(last=False)
        return f"upload:{token}"

    def sources(self) -> list[tuple[str, StudentData]]:
        out = [("demo", self.demo), ("ref", self.reference)]
        out += [(f"upload:{t}", d) for t, d in reversed(self.uploads.items())]
        return out

    # ---------- results ----------

    def cohort(self, src: str, w: dict[str, float], share: float = 0.2) -> pipeline.CohortResult:
        key = (src, tuple(round(w[c.key], 12) for c in CRITERIA), round(share, 6))
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        data = self.dataset(src)
        pred = self.reference_pred if src == "ref" else None
        res = pipeline.evaluate(data.frame, self.model, w, predicted=pred, counseling_share=share)
        self._cache[key] = res
        while len(self._cache) > MAX_CACHE:
            self._cache.popitem(last=False)
        return res

    def assess(self, features: dict, w: dict[str, float], share: float = 0.2) -> pipeline.CohortResult:
        return pipeline.assess_one(features, self.reference.frame, self.reference_pred, self.model, w, share)
