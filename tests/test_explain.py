import pandas as pd
import pytest

from spk import explain, pipeline, weights
from spk.criteria import PREDICTION


def test_levels_follow_shares():
    ci = pd.Series([i / 10 for i in range(10)], index=[f"s{i}" for i in range(10)])
    lv = explain.levels(ci, 0.2, 0.3)
    assert lv[["s9", "s8"]].eq("tinggi").all()
    assert lv[["s7", "s6", "s5"]].eq("sedang").all()
    assert lv[["s4", "s0"]].eq("rendah").all()
    with pytest.raises(ValueError):
        explain.levels(ci, 0.6, 0.6)


def test_tinggi_matches_konseling(demo, trained):
    res = pipeline.evaluate(demo.frame, trained, weights.equal(), counseling_share=0.25)
    lv = explain.levels(res.topsis.closeness, 0.25, 0.3)
    assert (lv == "tinggi").equals(res.recs["counseling"])


def test_drivers_are_plain_words_with_comparison(demo, trained):
    res = pipeline.evaluate(demo.frame, trained, weights.equal())
    shares = explain.driver_shares(res)
    assert shares.sum(axis=1).round(9).eq(1).all()
    d = explain.drivers(res, "DUMMY-04")
    assert len(d) == 3 and d[0]["share"] >= d[1]["share"] >= d[2]["share"]
    assert all("median kelompok" in x["compare"] for x in d)
    worse = explain.worse_than_median(res).loc["DUMMY-04"]
    assert all(worse[x["key"]] for x in d)                    # every named factor really is on the worse side
    assert not any("TOPSIS" in x["detail"] or "Ci" in x["detail"] for x in d)


def test_actions_put_referral_first(demo, trained):
    res = pipeline.evaluate(demo.frame, trained, weights.equal())
    referred = res.recs.index[res.recs["referral"]][0]
    acts = explain.actions(res, referred)
    assert acts[0]["key"] == "referral" and acts[0]["primary"]
    assert explain.short_action(res)[referred] == "Rujukan psikolog"
    calm = res.recs.index[(res.recs["label"] == "chill") & ~res.recs["referral"]][0]
    assert explain.actions(res, calm)[0]["title"] == "Cukup dipantau"


def test_score_is_0_to_100(demo, trained):
    res = pipeline.evaluate(demo.frame, trained, weights.equal())
    sc = explain.score(res.topsis.closeness)
    assert sc.between(0, 100).all() and sc.max() == pytest.approx(87.1, abs=0.1)
    assert res.students[PREDICTION].notna().all()


def test_low_priority_student_gets_no_false_reason(demo, trained):
    res = pipeline.evaluate(demo.frame, trained, weights.equal())
    worse = explain.worse_than_median(res)
    factor = explain.top_factor(res)
    for sid in res.topsis.closeness.index:
        if not worse.loc[sid].any():
            assert factor[sid] == "–" and explain.drivers(res, sid) == []
