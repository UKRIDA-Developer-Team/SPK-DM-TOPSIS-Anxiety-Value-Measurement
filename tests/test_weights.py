import pandas as pd
import pytest

from spk import weights
from spk.criteria import CRITERION_KEYS


def test_equal():
    w = weights.equal()
    assert set(w) == set(CRITERION_KEYS) and all(v == pytest.approx(0.125) for v in w.values())


def test_custom_accepts_codes_and_rescales():
    w = weights.custom({"C1": 2, "C2": 0, "C3": 2, "C4": 1, "C5": 1, "C6": 1, "C7": 1, "C8": 2})
    assert sum(w.values()) == pytest.approx(1)
    assert w["study_hours_per_day"] == pytest.approx(0.2) and w["academic_performance"] == 0


def test_expert_ratings_mean_then_normalize():
    ratings = pd.DataFrame([
        {"C1": 3, "C2": 1, "C3": 5, "C4": 4, "C5": 2, "C6": 3, "C7": 3, "C8": 5},
        {"C1": 3, "C2": 3, "C3": 5, "C4": 4, "C5": 4, "C6": 3, "C7": 3, "C8": 5},
        {"C1": 3, "C2": 2, "C3": 5, "C4": 4, "C5": 3, "C6": None, "C7": 3, "C8": 5},
    ])
    w = weights.expert_ratings(ratings)
    # means: 3, 2, 5, 4, 3, 3 (C6 rated by two raters), 3, 5 -> total 28
    assert w["predicted_anxiety"] == pytest.approx(5 / 28)
    assert w["academic_performance"] == pytest.approx(2 / 28)
    assert w["financial_stress"] == pytest.approx(3 / 28)


def test_expert_ratings_rejects_bad_input():
    with pytest.raises(ValueError, match="between 1 and 5"):
        weights.expert_ratings(pd.DataFrame([{f"C{i}": 6 for i in range(1, 9)}]))
    with pytest.raises(ValueError, match="missing criteria"):
        weights.expert_ratings(pd.DataFrame([{"C1": 3}]))


def test_data_driven_is_proportional_to_abs_rho():
    m = pd.DataFrame({k: range(10) for k in CRITERION_KEYS})
    m["academic_performance"] = list(range(10))[::-1]          # rho = -1 -> |rho| = 1
    m["sleep_hours"] = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
    y = pd.Series(range(10))
    w = weights.data_driven(m, y)
    assert sum(w.values()) == pytest.approx(1)
    assert w["academic_performance"] == pytest.approx(w["study_hours_per_day"])
    assert w["sleep_hours"] < w["study_hours_per_day"]
