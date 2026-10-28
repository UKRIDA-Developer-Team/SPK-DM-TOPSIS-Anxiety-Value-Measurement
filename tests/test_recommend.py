import pandas as pd
import pytest

from spk import recommend
from spk.criteria import PREDICTION


def group():
    # 8 students; columns tested by the rules + predicted anxiety
    return pd.DataFrame({
        "physical_activity":    [0.0, 4, 4, 4, 4, 2, 4, 4],
        "study_hours_per_day":  [4.0, 9, 4, 4, 4, 4, 4, 4],
        "academic_performance": [75.0, 75, 60, 75, 75, 75, 75, 75],
        "sleep_hours":          [7.0, 7, 7, 4, 7, 5, 7, 7],
        PREDICTION:             [3.0, 3, 3, 3, 3, 3, 3, 6],
    }, index=[f"s{i}" for i in range(8)])


def run(ci=None):
    g = group()
    ci = pd.Series(ci or [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.9], index=g.index)
    t = recommend.thresholds(g, ci, referral=5.0)
    return t, recommend.recommend(g, ci, t)


def test_thresholds_come_from_the_group():
    t, _ = run()
    assert t.exercise_q1 == pytest.approx(3.5)        # quartile of [0,2,4,4,4,4,4,4]
    assert t.sleep_q1 == pytest.approx(6.5)
    assert t.counseling_ci == pytest.approx(pd.Series([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.9]).quantile(0.8))


def test_labels():
    _, r = run()
    assert r.loc["s0", "label"] == "olahraga"      # 0 exercise days
    assert r.loc["s1", "label"] == "belajar"       # 9 study hours > Q3
    assert r.loc["s2", "label"] == "belajar"       # grade 60 < Q1
    assert r.loc["s3", "label"] == "tidur"         # 4 h sleep
    assert r.loc["s4", "label"] == "chill"         # nothing applies
    assert r.loc["s7", "label"] == "konseling"     # top 20% Ci


def test_dominant_area_wins_and_others_are_listed():
    # s5: exercise 2 (< Q1 3.5) and sleep 5 (< Q1 6.5). Severity: exercise (3.5-2)/(3.5-0) = 0.43,
    # sleep (6.5-5)/(6.5-4) = 0.60 -> Tidur is dominant even though the old first-match rule picked Olahraga.
    _, r = run()
    assert r.loc["s5", "sev_olahraga"] == pytest.approx(1.5 / 3.5)
    assert r.loc["s5", "sev_tidur"] == pytest.approx(1.5 / 2.5)
    assert r.loc["s5", "label"] == "tidur"
    assert r.loc["s5", "also"] == ["olahraga"]


def test_referral_is_absolute_and_overrides_the_label():
    _, r = run()
    assert r.loc["s7", "referral"] and r.loc["s7", "final"] == recommend.REFERRAL
    assert not r.loc[["s0", "s1", "s2", "s3", "s4", "s5", "s6"], "referral"].any()
    assert r.loc["s0", "final"] == "Olahraga"
