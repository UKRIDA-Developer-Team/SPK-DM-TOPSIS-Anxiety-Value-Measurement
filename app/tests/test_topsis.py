import numpy as np
import pandas as pd
import pytest

from spk import config, data, model, recommend, topsis


@pytest.fixture(scope="module")
def scored():
    rf, meta = model.load_base()
    df = data.load_dataset()
    pop = recommend.criteria_frame(rf, data.reference_population(df))
    return rf, meta, df, pop


def test_base_model_matches_notebook(scored):
    rf, meta, df, _ = scored
    _, X_test, _, y_test = model.split(df)
    m = model.metrics(y_test, model.predict(rf, X_test))
    assert m["mae"] == pytest.approx(0.7668, abs=1e-4)
    assert m["r2"] == pytest.approx(0.6136, abs=1e-4)


def test_notebook_week8_outputs(scored):
    # Printed outputs of EskulSPK2026_Week8_TOPSIS_fix.ipynb, steps 7, 9 and 10.
    _, _, _, pop = scored
    result = topsis.run(pop, config.WEIGHTS_EQUAL)
    expected_ci = {10650: 0.319774, 2041: 0.298816, 8668: 0.252543, 1114: 0.361205, 13902: 0.385812}
    for idx, ci in expected_ci.items():
        assert result.loc[idx, "preference"] == pytest.approx(ci, abs=2e-6)
    assert result["preference"].max() == pytest.approx(0.852575, abs=1e-6)
    assert result["preference"].idxmax() == 15427 and result.loc[15427, "ranking"] == 1
    assert result["label"].value_counts().to_dict() == {
        "Study": 2774, "Relaxation": 2688, "Counseling": 2000, "Exercise": 1724, "Sleep": 814}

    ref = topsis.build_reference(pop, distributions=False)
    pos, neg = topsis.ideals(config.WEIGHTS_EQUAL, ref)
    assert pos["study_hours_per_day"] == pytest.approx(0.003059, abs=1e-6)
    assert pos["burnout_score"] == pytest.approx(0.004993, abs=1e-6)
    assert pos["physical_activity"] == 0
    assert neg["sleep_hours"] == pytest.approx(0.001875, abs=1e-6)
    assert neg["academic_performance"] == pytest.approx(0.001629, abs=1e-6)


def test_hand_example_extremes_and_midpoint():
    # Student 0 is the most urgent on every criterion (= A+), student 1 the least (= A-),
    # student 2 sits exactly halfway: Ci must be 1, 0 and 0.5.
    hi = {c: 10.0 if config.CRITERIA_TYPE[c] == "benefit" else 2.0 for c in config.CRITERIA}
    lo = {c: 2.0 if config.CRITERIA_TYPE[c] == "benefit" else 10.0 for c in config.CRITERIA}
    crit = pd.DataFrame([hi, lo, {c: 6.0 for c in config.CRITERIA}])
    ci = topsis.run(crit, config.WEIGHTS_DOMAIN)["preference"]
    assert ci.tolist() == pytest.approx([1.0, 0.0, 0.5])


def test_reference_equals_self_ranking(scored):
    _, meta, _, pop = scored
    ref = meta["topsis_reference"]
    own = topsis.run(pop, config.WEIGHTS_EQUAL)
    vs_ref = topsis.run(pop, config.WEIGHTS_EQUAL, ref, ref["ci"]["A"]["q80"])
    assert np.allclose(own["preference"], vs_ref["preference"])
    assert (own["label"] == vs_ref["label"]).all()


def test_single_assessment_equals_batch(scored):
    rf, meta, _, pop = scored
    ref = meta["topsis_reference"]
    for profile in config.PROFILES:
        w = topsis.profile_weights(profile, ref)
        batch = topsis.run(pop, w, ref, ref["ci"][profile]["q80"])
        for i in (0, 7, 42, int(batch["preference"].to_numpy().argmax())):
            a = recommend.assess(rf, meta, pop.iloc[i][config.FEATURES], profile)
            assert a.preference == pytest.approx(batch.iloc[i]["preference"])
            assert a.best == batch.iloc[i]["label"]
            assert a.d_plus == pytest.approx(np.sqrt(a.steps["sq_plus"].sum()))


def test_outside_reference_is_clipped(scored):
    _, meta, _, _ = scored
    ref = meta["topsis_reference"]
    beyond = {c: (ref["criteria"][c]["max"] * 2 if config.CRITERIA_TYPE[c] == "benefit" else 0.0)
              for c in config.CRITERIA}
    ci = topsis.closeness(pd.DataFrame([beyond]), config.WEIGHTS_EQUAL, ref)["preference"].iloc[0]
    assert ci == pytest.approx(1.0)


def test_label_rule(scored):
    _, _, _, pop = scored
    result = topsis.run(pop, config.WEIGHTS_EQUAL)
    assert (result["label"] == "Counseling").mean() == pytest.approx(0.2, abs=1e-3)
    flags = result[[f"flag_{a}" for a in config.ALTERNATIVES]]
    relax = result["label"] == "Relaxation"
    assert not flags.loc[relax, [f"flag_{a}" for a in config.ALTERNATIVES[:-1]]].any().any()
    first = flags.to_numpy().argmax(axis=1)
    assert (np.array(config.ALTERNATIVES)[first] == result["label"]).all()


def test_metadata_reference_is_complete(scored):
    _, meta, _, pop = scored
    ref = meta["topsis_reference"]
    assert sum(ref["entropy_weights"].values()) == pytest.approx(1.0)
    for profile in config.PROFILES:
        assert sum(topsis.profile_weights(profile, ref).values()) == pytest.approx(1.0)
        assert topsis.scenario_key(profile) in ref["ci"]
        for c in config.CRITERIA:
            for d in config.SENSITIVITY_DELTAS:
                assert topsis.scenario_key(profile, c, d) in ref["ci"]
    # Stored thresholds match a fresh computation (catches stale metadata after config edits).
    fresh = topsis.closeness(pop, topsis.profile_weights("B", ref), ref)["preference"].quantile(0.8)
    assert ref["ci"]["B"]["q80"] == pytest.approx(fresh)


def test_perturb_renormalizes():
    w = topsis.perturb(config.WEIGHTS_DOMAIN, "sleep_hours", 0.2)
    assert sum(w.values()) == pytest.approx(1.0)
    assert w["sleep_hours"] > config.WEIGHTS_DOMAIN["sleep_hours"]


def test_zero_perturbation_changes_nothing(scored):
    _, meta, _, pop = scored
    table = topsis.population_sensitivity(pop.head(3000), config.WEIGHTS_EQUAL, meta["topsis_reference"],
                                          deltas=(0.0,))
    assert table.to_numpy().max() == 0


def test_stability_bounds(scored):
    _, meta, _, pop = scored
    s = topsis.stability(pop.head(2000), config.WEIGHTS_EQUAL, meta["topsis_reference"], n=10)
    assert 0.9 < s["label_unchanged"] <= 1.0
    assert 0.9 < s["spearman"] <= 1.0


def test_sensitivity_single_student(scored):
    rf, meta, _, _ = scored
    a = recommend.assess(rf, meta, config.EXAMPLE_PROFILES["high"], "A")
    assert len(a.sensitivity) == len(config.CRITERIA) * len(config.SENSITIVITY_DELTAS)
    assert a.sensitivity["preference"].between(0, 1).all()
    assert a.best == "Counseling" and a.safety


def test_percentile_bounds():
    q = list(np.linspace(0, 10, 101))
    assert recommend.percentile(-1, q) == 0
    assert recommend.percentile(11, q) == 100
    assert recommend.percentile(5, q) == pytest.approx(50)
