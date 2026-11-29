"""Analysis operations used by the browser worker and public demo endpoints."""
from __future__ import annotations

import numpy as np
import pandas as pd

from spk import explain, screening, sensitivity, validation
from spk.criteria import CRITERIA, FEATURES, PREDICTION
from spk.pipeline import NEW_STUDENT_ID, CohortResult

from .state import PROFILE_LABELS, AppState

BINS = 20


class Settings:
    def __init__(self, qp, st: AppState):
        self.src = qp.get("src", "demo")
        if self.src not in dict(st.sources()):
            self.src = "demo"
        self.profile = qp.get("bobot", "equal")
        if not st.available_profiles().get(self.profile):
            self.profile = "equal"
        custom = {}
        for c in CRITERIA:
            try:
                custom[c.code] = max(0.0, float(qp.get(f"w_{c.code}", "1")))
            except ValueError:
                custom[c.code] = 1.0
        if sum(custom.values()) <= 0:
            custom = {c.code: 1.0 for c in CRITERIA}
        self.weights = st.profile(self.profile, custom)
        self.high = _share(qp.get("tinggi"), explain.DEFAULT_HIGH_SHARE, 0.05, 0.5)
        self.mid = min(_share(qp.get("sedang"), explain.DEFAULT_MID_SHARE, 0.0, 0.8), 1 - self.high)


def _share(raw, default: float, lo: float, hi: float) -> float:
    try:
        return float(np.clip(float(raw) / 100, lo, hi)) if raw not in (None, "") else default
    except ValueError:
        return default


# ---------- payloads ----------

def list_payload(res: CohortResult, s: Settings) -> dict:
    t = res.topsis
    lv = explain.levels(t.closeness, s.high, s.mid)
    sc = explain.score(t.closeness)
    factor = explain.top_factor(res)
    action = explain.short_action(res)
    order = t.table().index
    students = [{"id": str(i), "rank": int(t.rank[i]), "score": float(sc[i]), "level": lv[i],
                 "referral": bool(res.recs.at[i, "referral"]), "factor": factor[i], "action": action[i]}
                for i in order]
    counts = lv.value_counts()
    return {"students": students,
            "summary": {"n": len(order), **{k: int(counts.get(k, 0)) for k in explain.LEVELS},
                        "rujukan": int(res.recs["referral"].sum())}}


def _student_sensitivity(res: CohortResult, sid: str) -> dict:
    sens = sensitivity.student(res, sid)
    changed = int(sens["changed"].sum())
    criteria_rows = []
    for c in CRITERIA:
        sub = sens[sens["code"] == c.code].set_index("delta")
        criteria_rows.append({
            "code": c.code,
            "label": explain.PLAIN_LABELS.get(c.key, c.label),
            "scenarios": [
                {"delta": int(round(d * 100)), "label": str(sub.at[d, "label"]),
                 "rank": int(sub.at[d, "rank"]), "changed": bool(sub.at[d, "changed"])}
                for d in sensitivity.DELTAS
            ],
        })
    return {"changed": changed, "total": int(len(sens)), "criteria": criteria_rows}


def detail_payload(res: CohortResult, sid: str, s: Settings, group_label: str,
                   group_noun: str = "kelompok", group_this: str = "kelompok ini") -> dict:
    t = res.topsis
    lv = explain.levels(t.closeness, s.high, s.mid)
    sc = explain.score(t.closeness)
    others = sc.drop(sid)
    counts, _ = np.histogram(sc, bins=BINS, range=(0, 100))
    hi_cut = float(np.quantile(sc, 1 - s.high))
    mid_cut = float(np.quantile(sc, 1 - s.high - s.mid)) if s.mid > 0 else None
    return {
        "id": sid, "rank": int(t.rank[sid]), "n": int(len(t.rank)), "score": float(sc[sid]), "level": lv[sid],
        "referral": bool(res.recs.at[sid, "referral"]),
        "factors": explain.drivers(res, sid, group=group_noun),
        "actions": explain.actions(res, sid, group=group_this),
        "criteria": explain.criteria_profile(res, sid),
        "sensitivity": _student_sensitivity(res, sid),
        "compare": {"group": group_label, "below": float((others < sc[sid]).mean()) if len(others) else 0.0,
                    "bins": counts.tolist(), "cut_high": hi_cut, "cut_mid": mid_cut,
                    "points": sc.tolist() if len(sc) <= 200 else None},
    }


def assess_screening(st: AppState, s: Settings, body: dict) -> dict:
    items, errors = screening.parse_answers(body if isinstance(body, dict) else {})
    if errors:
        return {"errors": errors}
    res = st.assess(screening.features(items), s.weights, s.high)
    n_ref = f"{len(res.topsis.rank) - 1:,}".replace(",", ".")
    out = detail_payload(res, NEW_STUDENT_ID, s, f"{n_ref} siswa data pembanding",
                         group_noun="data pembanding", group_this="data pembanding")
    out["id"] = "Siswa baru"
    out["anxiety"] = float(res.students.at[NEW_STUDENT_ID, PREDICTION])
    return out


def source_meta(st: AppState) -> dict:
    ref = st.reference.frame
    return {
        "sources": [{"key": k, "name": d.name, "dummy": d.is_dummy, "n": len(d.frame)} for k, d in st.sources()],
        "profiles": [{"key": k, "label": lab, "available": st.available_profiles()[k]}
                     for k, lab in PROFILE_LABELS.items()],
        "criteria": [{"code": c.code, "label": c.label} for c in CRITERIA],
        "fields": [{"key": f.key, "label": f.label, "unit": f.unit, "low": f.low, "high": f.high,
                    "default": (None if f.key == "gender" else round(float(ref[f.key].median()), 1))}
                   for f in FEATURES],
        "defaults": {"tinggi": round(explain.DEFAULT_HIGH_SHARE * 100), "sedang": round(explain.DEFAULT_MID_SHARE * 100)},
        "reference": {"name": st.reference.name, "n": len(ref)},
    }


def class_list(st: AppState, s: Settings) -> dict:
    data = st.dataset(s.src)
    res = st.cohort(s.src, s.weights, s.high)
    out = list_payload(res, s)
    out["source"] = {
        "key": s.src, "name": data.name, "dummy": data.is_dummy,
        "dropped": len(data.report.get("dropped_ids", [])),
        "duplicates": int(data.report.get("duplicates_removed", 0)),
        "straight_lining": int(data.report.get("straight_lining_rows", 0)),
    }
    out["batch_eval"] = validation.batch_evaluation(res.students, res.topsis.closeness)
    return out


def student_detail(st: AppState, s: Settings, sid: str) -> dict:
    res = st.cohort(s.src, s.weights, s.high)
    if sid not in res.topsis.closeness.index:
        return {"error": "Siswa tidak ada di data ini."}
    return detail_payload(res, sid, s, "kelompok ini")


def check_student(st: AppState, s: Settings, body: dict) -> dict:
    values, errors = {}, []
    for f in FEATURES:
        raw = body.get(f.key)
        if f.key == "gender":
            if raw not in ("Female", "Male", "Other"):
                errors.append(f"{f.label}: pilih salah satu")
            values[f.key] = raw
            continue
        try:
            v = float(str(raw).replace(",", "."))
        except (TypeError, ValueError):
            errors.append(f"{f.label}: isi dengan angka")
            continue
        if not f.low <= v <= f.high:
            errors.append(f"{f.label}: antara {f.low:g} dan {f.high:g}")
        values[f.key] = v
    if errors:
        return {"errors": errors}
    res = st.assess(values, s.weights, s.high)
    n_ref = f"{len(res.topsis.rank) - 1:,}".replace(",", ".")
    out = detail_payload(res, NEW_STUDENT_ID, s, f"{n_ref} siswa data pembanding",
                         group_noun="data pembanding", group_this="data pembanding")
    out["id"] = "Siswa baru"
    return out


def flagged_csv(st: AppState, s: Settings) -> str:
    res = st.cohort(s.src, s.weights, s.high)
    t = res.topsis
    lv = explain.levels(t.closeness, s.high, s.mid)
    sc = explain.score(t.closeness)
    flagged = [i for i in t.table().index if lv[i] == "tinggi" or res.recs.at[i, "referral"]]
    rows = []
    for i in flagged:
        rows.append({"peringkat": int(t.rank[i]), "id_siswa": i, "prioritas": explain.LEVEL_LABELS[lv[i]],
                     "skor": float(sc[i]), "rujukan": "ya" if res.recs.at[i, "referral"] else "tidak",
                     "tindakan_disarankan": "; ".join(a["title"] for a in explain.actions(res, i)),
                     "faktor_utama": "; ".join(f"{x['label']} ({x['detail']})" for x in explain.drivers(res, i))})
    csv = pd.DataFrame(rows, columns=["peringkat", "id_siswa", "prioritas", "skor", "rujukan",
                                      "tindakan_disarankan", "faktor_utama"]).to_csv(index=False)
    return "\ufeff" + csv
