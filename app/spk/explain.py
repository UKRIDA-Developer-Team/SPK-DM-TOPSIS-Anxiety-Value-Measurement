"""Why a student got this priority and this label: TOPSIS distances, the label rule, a narrative."""
from . import config, i18n


def _lower_first(text: str) -> str:
    return text[:1].lower() + text[1:]


def top_drivers(steps, k: int = 3) -> list[str]:
    """Criteria that push the student furthest from A- (the least urgent ideal)."""
    order = steps["sq_minus"].sort_values(ascending=False)
    return [c for c in order.index[:k] if order[c] > 0]


def rule_trace(a, ref: dict) -> list[dict]:
    """The notebook's step-10 rule, one row per alternative: test, student value(s), threshold(s), met."""
    q = ref["criteria"]
    x = a.criteria
    rows = [
        {"alt": "Counseling", "test": "ci_ge", "value": a.preference, "threshold": a.ci_q80,
         "met": a.preference >= a.ci_q80},
        {"alt": "Exercise", "test": "phys_lt", "value": x["physical_activity"],
         "threshold": q["physical_activity"]["q25"], "met": x["physical_activity"] < q["physical_activity"]["q25"]},
        {"alt": "Study", "test": "study_or_acad",
         "value": (x["study_hours_per_day"], x["academic_performance"]),
         "threshold": (q["study_hours_per_day"]["q75"], q["academic_performance"]["q25"]),
         "met": bool(x["study_hours_per_day"] > q["study_hours_per_day"]["q75"]
                     or x["academic_performance"] < q["academic_performance"]["q25"])},
        {"alt": "Sleep", "test": "sleep_lt", "value": x["sleep_hours"], "threshold": q["sleep_hours"]["q25"],
         "met": x["sleep_hours"] < q["sleep_hours"]["q25"]},
    ]
    for r in rows:
        r["met"] = bool(r["met"])
    rows.append({"alt": "Relaxation", "test": "none", "value": None, "threshold": None,
                 "met": not any(r["met"] for r in rows)})
    return rows


def narrative(a, profile_label: str, lang: str = i18n.DEFAULT) -> list[str]:
    util = a.steps["position"]
    drivers = ", ".join(
        i18n.driver(c, float(a.criteria[c]), lang) if util[c] >= 0.5
        else f"{_lower_first(i18n.feature(c, lang))} {float(a.criteria[c]):.1f}"
        for c in top_drivers(a.steps))
    lines = [
        i18n.t("narr_ci", lang, ci=a.preference, p=a.priority_percentile, profile=profile_label,
               dp=a.d_plus, dm=a.d_minus),
        i18n.t("narr_drivers", lang, drivers=drivers),
    ]
    if a.label == "Counseling":
        lines.append(i18n.t("narr_counsel", lang, q80=a.ci_q80))
    elif a.label == "Relaxation":
        lines.append(i18n.t("narr_relax", lang, q80=a.ci_q80))
    else:
        lines.append(i18n.t("narr_rule", lang, q80=a.ci_q80, alt=i18n.alt(a.label, lang),
                            rule=i18n.t(f"rule_{a.label.lower()}", lang)))
    if a.also:
        lines.append(i18n.t("narr_also", lang, alts=", ".join(i18n.alt(x, lang) for x in a.also)))
    gap = a.preference - a.ci_q80
    if a.label != "Counseling" and -0.02 < gap < 0:
        lines.append(i18n.t("narr_near", lang, gap=-gap))
    return lines
