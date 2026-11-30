import pandas as pd

from scripts.evaluate_priority import exclude_seen_responses
from spk import model, retrain
from spk.criteria import FEATURE_KEYS, TARGET


def test_compare_algorithms_runs_all_five(synthetic):
    sub = synthetic.frame.iloc[:150]
    comp = model.compare_algorithms(sub)
    assert set(comp) == {
        "baseline_mean", "linear_regression", "decision_tree", "gradient_boosting", "random_forest",
    }
    assert comp["random_forest"]["n_train"] == 120 and comp["random_forest"]["n_holdout"] == 30
    assert comp["random_forest"]["holdout_mae"] < comp["baseline_mean"]["holdout_mae"]


def test_retrain_selects_strategy_and_keeps_summary_aggregate(synthetic, trained):
    real_like = synthetic.frame.loc[trained.holdout_ids[:45]].copy()
    syn_sample = synthetic.frame.loc[~synthetic.frame.index.isin(trained.holdout_ids)].iloc[:200]
    extras = pd.DataFrame({"x_extra": range(len(real_like))}, index=real_like.index)
    retrained, summary = retrain.run(
        real_like, syn_sample, trained,
        report={"rows_raw": 45, "duplicates_removed": 0, "straight_lining_rows": 0},
        extra_features=extras, log=lambda *_a: None,
    )
    assert summary["selected"] in retrain.STRATEGIES
    assert retrain.REPORT_ONLY in summary["strategies"]
    assert summary["n_real"] == 45 and summary["n_holdout"] == 9
    assert retrained.card["strategy"] == summary["selected"]
    assert TARGET not in summary and "rows" not in summary


def test_fresh_priority_evaluation_excludes_matching_values_under_new_ids(synthetic):
    fields = [*FEATURE_KEYS, TARGET]
    original = synthetic.frame.iloc[:2][fields]
    fresh = synthetic.frame.iloc[[1, 2]][fields].copy()
    fresh.index = ["follow-up-1", "follow-up-2"]

    evaluation, excluded = exclude_seen_responses(fresh, original)

    assert excluded == 1
    assert evaluation.index.tolist() == ["follow-up-2"]
