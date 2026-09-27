"""TOPSIS from the Week 8 notebook (code/EskulSPK2026_Week8_TOPSIS_fix.ipynb), as pure functions.

Notebook steps: 4 decision matrix, 5 vector normalization, 6 weighting, 7 ideal
solutions A+/A-, 8 distances D+/D-, 9 preference value Ci, 10 ranking + label rule.

The notebook ranks one population against itself. A single student has no population,
so training stores a *reference*: each criterion's vector norm, min, max and rule
quantiles over the notebook's 10k RF sample, plus the Ci distribution per weight
profile. New students are scored against it. For a student who is part of the
reference this gives exactly the notebook's Ci.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

GRID = np.linspace(0, 1, 101)


# ---------- reference ----------

def _column_stats(X: pd.DataFrame) -> dict:
    stats = {}
    for c in config.CRITERIA:
        s = X[c].astype(float)
        stats[c] = {"norm": float(np.sqrt((s ** 2).sum())), "min": float(s.min()), "max": float(s.max()),
                    "q25": float(s.quantile(0.25)), "q75": float(s.quantile(0.75))}
    return stats


def entropy_weights(crit: pd.DataFrame) -> dict:
    """Objective weights (entropy method): criteria that vary more across students weigh more."""
    X = crit[config.CRITERIA].astype(float).clip(lower=0)
    P = X / X.sum().replace(0, 1)
    k = 1 / np.log(len(X)) if len(X) > 1 else 1.0
    plogp = (P * np.log(P.where(P > 0, 1))).sum()
    diversity = 1 - (-k * plogp)
    total = diversity.sum()
    w = diversity / total if total > 0 else pd.Series(1 / len(config.CRITERIA), index=config.CRITERIA)
    return {c: float(w[c]) for c in config.CRITERIA}


def build_reference(crit: pd.DataFrame, distributions: bool = True, source: str = "kaggle") -> dict:
    """Everything needed to score a new student against this population."""
    ref = {"n": int(len(crit)), "source": source, "criteria": _column_stats(crit[config.CRITERIA]),
           "entropy_weights": entropy_weights(crit)}
    if distributions:
        ref["ci"] = ci_distributions(crit, ref)
    return ref


def profile_weights(profile: str, ref: dict) -> dict:
    """A = equal (notebook), B = domain, C = entropy (from the reference data)."""
    if profile == "C":
        return dict(ref["entropy_weights"])
    return dict(config.FIXED_WEIGHTS[profile])


def scenario_key(profile: str, criterion: str | None = None, delta: float | None = None) -> str:
    return profile if criterion is None else f"{profile}|{criterion}|{delta:+.2f}"


def _distribution(preference: pd.Series) -> dict:
    return {"q80": float(preference.quantile(config.COUNSELING_QUANTILE)),
            "grid": [float(v) for v in np.quantile(preference, GRID)]}


def ci_distributions(crit: pd.DataFrame, ref: dict) -> dict:
    """Ci quantiles of the reference population for every profile and sensitivity scenario.

    Stored so the app can place one student (percentile, top-20% rule) without the rows.
    """
    out = {}
    for profile in config.PROFILES:
        w = profile_weights(profile, ref)
        out[scenario_key(profile)] = _distribution(closeness(crit, w, ref)["preference"])
        for c in config.CRITERIA:
            for d in config.SENSITIVITY_DELTAS:
                pref = closeness(crit, perturb(w, c, d), ref)["preference"]
                out[scenario_key(profile, c, d)] = _distribution(pref)
    return out


def percentile(value: float, grid) -> float:
    """Share (0-100) of the reference population below value, from 101 stored quantiles."""
    q = np.asarray(grid, dtype=float)
    return float(np.interp(value, q, np.linspace(0, 100, len(q)), left=0.0, right=100.0))


# ---------- steps 4-9 ----------

def normalize(crit: pd.DataFrame, ref: dict) -> pd.DataFrame:
    """Step 5: r = x / sqrt(sum x^2), with the reference norm.

    Values outside the reference range are clipped to it first, so a student can at
    most reach an ideal solution, never pass it.
    """
    out = pd.DataFrame(index=crit.index)
    for c in config.CRITERIA:
        s = ref["criteria"][c]
        out[c] = crit[c].astype(float).clip(s["min"], s["max"]) / (s["norm"] or 1.0)
    return out


def ideals(weights: dict, ref: dict) -> tuple[pd.Series, pd.Series]:
    """Step 7: A+ (most urgent) and A- (least urgent) in the weighted normalized space."""
    pos, neg = {}, {}
    for c in config.CRITERIA:
        s = ref["criteria"][c]
        hi, lo = weights[c] * s["max"] / (s["norm"] or 1.0), weights[c] * s["min"] / (s["norm"] or 1.0)
        pos[c], neg[c] = (hi, lo) if config.CRITERIA_TYPE[c] == "benefit" else (lo, hi)
    return pd.Series(pos), pd.Series(neg)


def closeness(crit: pd.DataFrame, weights: dict, ref: dict) -> pd.DataFrame:
    """Steps 5-9. Returns d_plus, d_minus and preference (Ci) per student."""
    V = normalize(crit, ref) * pd.Series(weights)[config.CRITERIA]
    pos, neg = ideals(weights, ref)
    d_plus = np.sqrt(((V - pos) ** 2).sum(axis=1))
    d_minus = np.sqrt(((V - neg) ** 2).sum(axis=1))
    total = d_plus + d_minus
    pref = (d_minus / total.where(total > 0)).fillna(0.5)
    return pd.DataFrame({"d_plus": d_plus, "d_minus": d_minus, "preference": pref})


def positions(crit: pd.DataFrame, ref: dict) -> pd.DataFrame:
    """Where each student sits between A- (0) and A+ (1) on each criterion (weight-free)."""
    out = pd.DataFrame(index=crit.index)
    for c in config.CRITERIA:
        s = ref["criteria"][c]
        span = s["max"] - s["min"]
        if not span:
            out[c] = 0.0
            continue
        u = (crit[c].astype(float).clip(s["min"], s["max"]) - s["min"]) / span
        out[c] = u if config.CRITERIA_TYPE[c] == "benefit" else 1 - u
    return out


def rank(preference: pd.Series) -> pd.Series:
    return preference.rank(method="dense", ascending=False).astype(int)


# ---------- step 10: label rule ----------

def rule_flags(crit: pd.DataFrame, preference: pd.Series, ci_q80: float, ref: dict) -> pd.DataFrame:
    """Which of the notebook's label conditions each student meets (one column per alternative).

    The label is the first flag in config.ALTERNATIVES order; the others show which
    other areas also need attention.
    """
    q = ref["criteria"]
    flags = pd.DataFrame({
        "Counseling": preference >= ci_q80,
        "Exercise": crit["physical_activity"] < q["physical_activity"]["q25"],
        "Study": (crit["study_hours_per_day"] > q["study_hours_per_day"]["q75"])
                 | (crit["academic_performance"] < q["academic_performance"]["q25"]),
        "Sleep": crit["sleep_hours"] < q["sleep_hours"]["q25"],
    }, index=crit.index)
    flags["Relaxation"] = ~flags.any(axis=1)
    return flags[config.ALTERNATIVES]


def label(flags: pd.DataFrame) -> pd.Series:
    return flags[config.ALTERNATIVES].idxmax(axis=1)


def run(crit: pd.DataFrame, weights: dict, ref: dict | None = None, ci_q80: float | None = None) -> pd.DataFrame:
    """Full notebook pipeline for a frame of students.

    ref=None ranks the frame against itself, exactly like the notebook. ci_q80=None takes
    the Counseling threshold from this frame's own Ci (notebook behaviour); pass the
    reference threshold to judge a batch against the reference population instead.
    """
    ref = ref or build_reference(crit, distributions=False, source="batch")
    result = closeness(crit, weights, ref)
    result["ranking"] = rank(result["preference"])
    threshold = result["preference"].quantile(config.COUNSELING_QUANTILE) if ci_q80 is None else ci_q80
    flags = rule_flags(crit, result["preference"], threshold, ref)
    result["label"] = label(flags)
    return result.join(flags.add_prefix("flag_"))


def steps(crit_row: pd.DataFrame, weights: dict, ref: dict) -> pd.DataFrame:
    """One student's calculation, criterion by criterion (for the step-by-step view)."""
    x = crit_row[config.CRITERIA].iloc[0].astype(float)
    r = normalize(crit_row, ref).iloc[0]
    w = pd.Series(weights)[config.CRITERIA]
    v = r * w
    pos, neg = ideals(weights, ref)
    span = (pos - neg).abs()
    return pd.DataFrame({
        "x": x, "norm": [ref["criteria"][c]["norm"] for c in config.CRITERIA], "r": r, "w": w, "v": v,
        "a_plus": pos, "a_minus": neg, "sq_plus": (v - pos) ** 2, "sq_minus": (v - neg) ** 2,
        # 0 = at the least-urgent end of the reference, 1 = at the most-urgent end
        "position": ((v - neg).abs() / span.where(span > 0)).fillna(0.0),
    })


# ---------- sensitivity ----------

def perturb(weights: dict, criterion: str, delta: float) -> dict:
    """Scale one criterion's weight by (1 + delta), then renormalize to 1."""
    w = dict(weights)
    w[criterion] = w[criterion] * (1 + delta)
    total = sum(w.values())
    return {c: v / total for c, v in w.items()}


def sensitivity(crit_row: pd.DataFrame, profile: str, ref: dict,
                deltas=config.SENSITIVITY_DELTAS) -> pd.DataFrame:
    """One student: Ci, percentile and label when one criterion weight moves by delta.

    Each scenario uses the reference population's Ci distribution under the same
    perturbed weights, so the top-20% Counseling rule stays a fair comparison.
    """
    base_w = profile_weights(profile, ref)
    base = ref["ci"][scenario_key(profile)]
    base_pref = float(closeness(crit_row, base_w, ref)["preference"].iloc[0])
    base_label = label(rule_flags(crit_row, pd.Series([base_pref], index=crit_row.index), base["q80"], ref)).iloc[0]
    rows = []
    for c in config.CRITERIA:
        for d in deltas:
            dist = ref["ci"][scenario_key(profile, c, d)]
            pref = float(closeness(crit_row, perturb(base_w, c, d), ref)["preference"].iloc[0])
            lab = label(rule_flags(crit_row, pd.Series([pref], index=crit_row.index), dist["q80"], ref)).iloc[0]
            rows.append({"criterion": c, "delta": d, "preference": pref, "percentile": percentile(pref, dist["grid"]),
                         "label": lab, "changed": lab != base_label, "base_preference": base_pref})
    return pd.DataFrame(rows)


def _spearman(a: np.ndarray, b: np.ndarray) -> float:
    return float(pd.Series(a).rank().corr(pd.Series(b).rank()))


def stability(crit: pd.DataFrame, weights: dict, ref: dict, n: int = 100, pct: float = 0.1,
              seed: int = config.RANDOM_STATE) -> dict:
    """Population: jitter every weight by U(1-pct, 1+pct), renormalize, repeat n times.

    The population is ranked against itself each time (its own Counseling threshold).
    Reports the share of unchanged labels, how much of the Counseling group (top 20%)
    stays, and the Spearman correlation between the rankings.
    """
    rng = np.random.default_rng(seed)
    base = run(crit, weights, ref)
    base_counsel = base["label"].eq("Counseling").to_numpy()
    labels, overlap, rho = [], [], []
    for _ in range(n):
        w = {c: weights[c] * rng.uniform(1 - pct, 1 + pct) for c in config.CRITERIA}
        total = sum(w.values())
        res = run(crit, {c: v / total for c, v in w.items()}, ref)
        labels.append(float((res["label"] == base["label"]).mean()))
        counsel = res["label"].eq("Counseling").to_numpy()
        overlap.append(float((counsel & base_counsel).sum() / max(1, base_counsel.sum())))
        rho.append(_spearman(res["preference"].to_numpy(), base["preference"].to_numpy()))
    return {"label_unchanged": float(np.mean(labels)), "label_min": float(np.min(labels)),
            "counseling_kept": float(np.mean(overlap)), "spearman": float(np.mean(rho)),
            "spearman_min": float(np.min(rho)), "iterations": n, "pct": pct}


def population_sensitivity(crit: pd.DataFrame, weights: dict, ref: dict,
                           deltas=config.SENSITIVITY_DELTAS) -> pd.DataFrame:
    """criterion x delta -> share of students whose label changes."""
    base = run(crit, weights, ref)["label"]
    out = pd.DataFrame(index=config.CRITERIA, columns=list(deltas), dtype=float)
    for c in config.CRITERIA:
        for d in deltas:
            out.loc[c, d] = float((run(crit, perturb(weights, c, d), ref)["label"] != base).mean())
    return out
