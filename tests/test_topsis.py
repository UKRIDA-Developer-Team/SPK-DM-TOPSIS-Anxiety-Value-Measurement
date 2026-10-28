"""TOPSIS against the hand calculation in docs/hand-calculation.md, plus edge cases."""
import numpy as np
import pandas as pd
import pytest

from spk.topsis import normalize_weights, topsis

# 4 students, 3 criteria. K1 sleep hours (cost), K2 burnout (benefit), K3 financial stress (benefit).
X = pd.DataFrame({"K1": [6, 8, 5, 7], "K2": [7, 3, 8, 5], "K3": [4, 6, 2, 5]}, index=list("ABCD"))
W = {"K1": 0.5, "K2": 0.3, "K3": 0.2}
KINDS = {"K1": "cost", "K2": "benefit", "K3": "benefit"}
TOL = 1e-6


@pytest.fixture(scope="module")
def res():
    return topsis(X, W, KINDS)


def test_norms(res):
    assert res.norms.to_numpy() == pytest.approx([np.sqrt(174), np.sqrt(147), 9.0])
    assert res.norms.to_numpy() == pytest.approx([13.190906, 12.124356, 9.0], abs=TOL)


def test_normalized_matrix(res):
    expected = {"A": [0.454859, 0.577350, 0.444444], "B": [0.606478, 0.247436, 0.666667],
                "C": [0.379049, 0.659829, 0.222222], "D": [0.530669, 0.412393, 0.555556]}
    for alt, row in expected.items():
        assert res.normalized.loc[alt].to_numpy() == pytest.approx(row, abs=TOL)
    # every column of R has length 1
    assert np.sqrt((res.normalized ** 2).sum()).to_numpy() == pytest.approx([1, 1, 1])


def test_weighted_matrix(res):
    expected = {"A": [0.227429, 0.173205, 0.088889], "B": [0.303239, 0.074231, 0.133333],
                "C": [0.189525, 0.197949, 0.044444], "D": [0.265334, 0.123718, 0.111111]}
    for alt, row in expected.items():
        assert res.weighted.loc[alt].to_numpy() == pytest.approx(row, abs=TOL)


def test_ideal_solutions(res):
    # cost criterion K1: best = smallest; benefit K2, K3: best = largest
    assert res.ideal_best.to_numpy() == pytest.approx([0.189525, 0.197949, 0.133333], abs=TOL)
    assert res.ideal_worst.to_numpy() == pytest.approx([0.303239, 0.074231, 0.044444], abs=TOL)


def test_distances_and_closeness(res):
    assert res.d_best.to_numpy() == pytest.approx([0.063438, 0.168039, 0.088889, 0.108403], abs=TOL)
    assert res.d_worst.to_numpy() == pytest.approx([0.132357, 0.088889, 0.168039, 0.091270], abs=TOL)
    assert res.closeness.to_numpy() == pytest.approx([0.675999, 0.345968, 0.654032, 0.457098], abs=TOL)


def test_ranking(res):
    assert res.rank.to_dict() == {"A": 1, "C": 2, "D": 3, "B": 4}
    assert res.table().index.tolist() == ["A", "C", "D", "B"]


def test_steps_for_one_alternative(res):
    s = res.steps("A")
    assert np.sqrt(s["sq_best"].sum()) == pytest.approx(res.d_best["A"])
    assert np.sqrt(s["sq_worst"].sum()) == pytest.approx(res.d_worst["A"])
    assert s.loc["K1", "kind"] == "cost"


def test_scaling_a_column_changes_nothing(res):
    scaled = X.assign(K1=X["K1"] * 60)          # hours -> minutes
    assert topsis(scaled, W, KINDS).closeness.to_numpy() == pytest.approx(res.closeness.to_numpy())


def test_weights_are_rescaled(res):
    doubled = {k: 2 * v for k, v in W.items()}
    assert topsis(X, doubled, KINDS).closeness.to_numpy() == pytest.approx(res.closeness.to_numpy())
    assert normalize_weights({"a": 2, "b": 1, "c": 1}, "abc").to_dict() == {"a": 0.5, "b": 0.25, "c": 0.25}


def test_ties_share_the_best_rank():
    m = pd.DataFrame({"K1": [1, 1, 2, 3], "K2": [3, 3, 2, 1]}, index=list("pqrs"))
    r = topsis(m, {"K1": 1, "K2": 1}, {"K1": "cost", "K2": "benefit"})
    assert r.rank.to_dict() == {"p": 1, "q": 1, "r": 3, "s": 4}


def test_all_zero_column_is_ignored_with_a_warning():
    m = X.assign(K4=0)
    r = topsis(m, {**W, "K4": 0.25}, {**KINDS, "K4": "benefit"})
    assert (r.normalized["K4"] == 0).all()
    assert r.warnings and "K4" in r.warnings[0]
    assert r.rank.to_dict() == {"A": 1, "C": 2, "D": 3, "B": 4}


def test_identical_alternatives_get_half():
    m = pd.DataFrame({"K1": [5, 5, 5], "K2": [2, 2, 2]}, index=list("xyz"))
    r = topsis(m, {"K1": 1, "K2": 1}, {"K1": "cost", "K2": "benefit"})
    assert r.closeness.tolist() == [0.5, 0.5, 0.5]
    assert r.rank.tolist() == [1, 1, 1]
    assert r.warnings


def test_single_alternative():
    r = topsis(X.loc[["A"]], W, KINDS)
    assert r.closeness["A"] == 0.5


@pytest.mark.parametrize("bad, message", [
    ({"K1": -1, "K2": 1, "K3": 1}, "negative"),
    ({"K1": 0, "K2": 0, "K3": 0}, "positive"),
    ({"K1": 1, "K2": 1}, "missing"),
    ({"K1": 1, "K2": 1, "K3": 1, "K9": 1}, "unknown"),
])
def test_invalid_weights(bad, message):
    with pytest.raises(ValueError, match=message):
        topsis(X, bad, KINDS)


def test_invalid_matrix():
    with pytest.raises(ValueError, match="missing or non-numeric"):
        topsis(X.assign(K2=[7, None, 8, 5]), W, KINDS)
    with pytest.raises(ValueError, match="benefit' or 'cost"):
        topsis(X, W, {**KINDS, "K3": "good"})
    with pytest.raises(ValueError, match="unique"):
        topsis(pd.concat([X, X.loc[["A"]]]), W, KINDS)
    with pytest.raises(ValueError, match="no alternatives"):
        topsis(X.iloc[0:0], W, KINDS)
