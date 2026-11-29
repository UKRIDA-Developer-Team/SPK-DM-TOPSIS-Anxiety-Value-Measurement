"""Student table -> prediction (data mining) -> TOPSIS (ranking) -> rules (intervention).

    evaluate(students, model, weights)          rank a whole group (a class, an upload, the dataset)
    assess_one(features, reference, ...)        one student, ranked inside the reference population
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd

from . import recommend
from .criteria import CRITERION_KEYS, FEATURE_KEYS, KINDS, PREDICTION, TARGET
from .inference import TrainedModel, predict
from .topsis import TopsisResult, topsis

NEW_STUDENT_ID = "SISWA-BARU"


@dataclass
class CohortResult:
    students: pd.DataFrame          # features + predicted anxiety [+ measured anxiety, source]
    topsis: TopsisResult
    recs: pd.DataFrame              # recommend.recommend() output
    thresholds: recommend.Thresholds
    weights: dict[str, float]

    def table(self) -> pd.DataFrame:
        """One row per student, most urgent first: rank, Ci, D+, D-, label, referral, inputs."""
        t = self.topsis
        out = pd.DataFrame({
            "rank": t.rank, "closeness": t.closeness, "d_best": t.d_best, "d_worst": t.d_worst,
            "label": self.recs["label_text"], "also": self.recs["also"], "referral": self.recs["referral"],
            "final": self.recs["final"],
        })
        out = out.join(self.students)
        return out.sort_values(["rank", "closeness"], ascending=[True, False], kind="stable")

    def export(self) -> pd.DataFrame:
        """table() flattened for CSV download."""
        out = self.table().copy()
        out["also"] = out["also"].map(lambda xs: ", ".join(recommend.INTERVENTIONS[x].label for x in xs))
        return out


def criteria_matrix(students: pd.DataFrame) -> pd.DataFrame:
    return students[list(CRITERION_KEYS)]


def with_prediction(students: pd.DataFrame, model: TrainedModel) -> pd.DataFrame:
    out = students.copy()
    out[PREDICTION] = predict(model, students)
    return out


def evaluate(students: pd.DataFrame, model: TrainedModel, weights: Mapping[str, float],
             predicted: pd.Series | None = None,
             counseling_share: float = recommend.COUNSELING_SHARE) -> CohortResult:
    """Rank `students` against each other. `predicted` may be passed to skip re-predicting."""
    data = students.copy()
    data[PREDICTION] = predicted.reindex(data.index) if predicted is not None else predict(model, students)
    result = topsis(criteria_matrix(data), weights, KINDS)
    thr = recommend.thresholds(data, result.closeness, model.safety_threshold, counseling_share)
    recs = recommend.recommend(data, result.closeness, thr)
    keep = [c for c in [*FEATURE_KEYS, PREDICTION, TARGET, "source"] if c in data]
    return CohortResult(data[keep], result, recs, thr, dict(result.weights))


def assess_one(features: Mapping[str, object], reference: pd.DataFrame, reference_predicted: pd.Series,
               model: TrainedModel, weights: Mapping[str, float],
               counseling_share: float = recommend.COUNSELING_SHARE) -> CohortResult:
    """Add one student to the reference population and rank everyone together.

    With thousands of reference students, one extra student barely moves the column norms and the
    ideal solutions, so the result is effectively "how this student compares to the population".
    """
    row = pd.DataFrame([{k: features[k] for k in FEATURE_KEYS}], index=pd.Index([NEW_STUDENT_ID], name="student_id"))
    row[PREDICTION] = predict(model, row)
    ref = reference[list(FEATURE_KEYS)].copy()
    ref[PREDICTION] = reference_predicted.reindex(ref.index)
    group = pd.concat([ref, row])
    return evaluate(group[list(FEATURE_KEYS)], model, weights, predicted=group[PREDICTION],
                    counseling_share=counseling_share)
