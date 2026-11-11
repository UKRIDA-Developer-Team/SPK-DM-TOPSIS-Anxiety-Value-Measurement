import pandas as pd
import pytest

from spk import pipeline, sensitivity, topsis, validation, weights
from spk.criteria import CRITERIA, KINDS, PREDICTION, TARGET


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


def test_sensitivity_matches_direct_topsis_and_stability(demo, trained):
    base = pipeline.evaluate(demo.frame, trained, weights.equal())
    s = sensitivity.student(base, "DUMMY-04")
    # Spot-check a scenario directly against topsis()
    w = sensitivity.perturb(base.weights, CRITERIA[0].key, 0.20)
    direct = topsis.topsis(pipeline.criteria_matrix(base.students), w, KINDS)
    row = s[(s["code"] == CRITERIA[0].code) & (s["delta"] == 0.20)].iloc[0]
    assert row["closeness"] == pytest.approx(float(direct.closeness["DUMMY-04"]), abs=1e-12)
    assert row["rank"] == int(direct.rank["DUMMY-04"])
    stab = sensitivity.stability(base, n=20, pct=0.10)
    assert 0.5 <= stab["labels_unchanged"] <= 1.0 and 0.5 <= stab["spearman_mean"] <= 1.0


def test_fairness_and_batch_evaluation(synthetic, trained):
    hold = pipeline.with_prediction(synthetic.frame.loc[trained.holdout_ids], trained)
    fair = validation.prediction_fairness(hold).set_index("gender")
    assert not fair["suppressed"].any()
    assert fair["mae"].max() - fair["mae"].min() < 0.1

    small = hold.iloc[:6].copy()
    small.loc[small.index[0], "gender"] = "Other"
    sup = validation.prediction_fairness(small, min_group=5).set_index("gender")
    if "Other" in sup.index:
        assert sup.loc["Other", "suppressed"] and pd.isna(sup.loc["Other", "mae"])

    res = pipeline.evaluate(hold.iloc[:50], trained, weights.equal(), predicted=hold.iloc[:50][PREDICTION])
    ev = validation.batch_evaluation(res.students, res.topsis.closeness)
    assert ev is not None and ev["n"] == 50 and ev["spearman"] > 0.4
