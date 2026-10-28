import pandas as pd
import pytest

from spk import pipeline, sensitivity, validation, weights
from spk.criteria import CRITERIA, PREDICTION, TARGET


def test_demo_class_end_to_end(demo, trained):
    res = pipeline.evaluate(demo.frame, trained, weights.equal())
    table = res.table()
    assert table["rank"].tolist() == sorted(table["rank"])
    assert table["closeness"].between(0, 1).all()
    assert res.recs["counseling"].sum() == 3                  # top 20% of 12, rounded by the quantile
    assert set(res.recs["label"]) >= {"konseling"}
    assert res.recs["referral"].equals(res.students[PREDICTION] >= trained.safety_threshold)


def test_demo_class_has_close_scores(demo, trained):
    ci = pipeline.evaluate(demo.frame, trained, weights.equal()).topsis.closeness.sort_values()
    assert (ci.diff().dropna() < 0.01).sum() >= 2


def test_assess_one_ranks_inside_the_reference(synthetic, trained):
    ref = synthetic.frame
    pred = pipeline.with_prediction(ref, trained)[PREDICTION]
    worrying = {"age": 17, "gender": "Female", "study_hours_per_day": 9, "exam_pressure": 9,
                "academic_performance": 58, "stress_level": 9, "sleep_hours": 4.5, "physical_activity": 0.5,
                "financial_stress": 8, "family_expectation": 9, "burnout_score": 8}
    res = pipeline.assess_one(worrying, ref, pred, trained, weights.equal())
    sid = pipeline.NEW_STUDENT_ID
    assert len(res.students) == len(ref) + 1
    assert res.topsis.rank[sid] <= 0.01 * len(ref)            # among the most urgent 1%
    assert res.recs.at[sid, "final"] == "Konseling + rujukan profesional"


def test_sensitivity_for_a_student(demo, trained):
    base = pipeline.evaluate(demo.frame, trained, weights.equal())
    s = sensitivity.student(base, "DUMMY-04")
    assert len(s) == len(CRITERIA) * len(sensitivity.DELTAS)
    g = sensitivity.group(base)
    assert g["spearman"].between(0.8, 1).all()


def test_validation_on_holdout(synthetic, trained):
    hold = synthetic.frame.loc[trained.holdout_ids]
    hold = pipeline.with_prediction(hold, trained)
    eq = validation.compare_profiles(hold, {"equal": weights.equal()}).iloc[0]
    assert eq["spearman"] > 0.6 and eq["n"] == 4000
    direction = validation.direction_check(hold).set_index("code")
    assert direction.loc["C2", "verdict"] in {"lemah", "berlawanan"}   # grades barely relate to anxiety here
    assert direction.loc["C8", "verdict"] == "sesuai"
