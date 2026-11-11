"""Transfer learning / retraining pipeline: synthetic base model -> real questionnaire data.

Strategies compared via repeated k-fold cross-validation on real questionnaire data:
    S0_synthetic     base synthetic model as-is (no retraining)
    S1_real          new Random Forest trained on real data only (min_samples_leaf=3)
    S2_combined_wN   synthetic training rows + real rows, real rows weighted N (1, 10, 50)
    S3_warm_N        base forest + N extra trees grown on real data (warm start: 200, 600)
    S4_real_extended real-only RF including optional extra questionnaire features (report-only)

The strategy among S0-S3 with the lowest mean CV MAE is refit on all real rows.
"""
from __future__ import annotations

import copy
from datetime import date

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import RepeatedKFold, train_test_split

from . import pipeline, validation, weights
from .criteria import FEATURE_KEYS, PREDICTION, TARGET
from .model import RF_PARAMS, SAFETY_QUANTILE, SEED, TrainedModel, encode, metrics, predict

REAL_OVERRIDES = {"min_samples_leaf": 3}
STRATEGIES = {
    "S0_synthetic": {},
    "S1_real": {},
    "S2_combined_w1": {"weight": 1.0},
    "S2_combined_w10": {"weight": 10.0},
    "S2_combined_w50": {"weight": 50.0},
    "S3_warm_200": {"add": 200},
    "S3_warm_600": {"add": 600},
}
REPORT_ONLY = "S4_real_extended"


def real_params() -> dict:
    return {**RF_PARAMS, **REAL_OVERRIDES}


def fit_strategy(name: str, base_model: RandomForestRegressor, real_df: pd.DataFrame,
                 syn_train_df: pd.DataFrame) -> RandomForestRegressor:
    opts = STRATEGIES[name]
    if name == "S0_synthetic":
        return base_model
    x_real, y_real = encode(real_df), real_df[TARGET]
    if name == "S1_real":
        return RandomForestRegressor(**real_params()).fit(x_real, y_real)
    if name.startswith("S2_"):
        x_syn, y_syn = encode(syn_train_df), syn_train_df[TARGET]
        x_all = pd.concat([x_syn, x_real], ignore_index=True)
        y_all = pd.concat([y_syn, y_real], ignore_index=True)
        w = np.r_[np.ones(len(x_syn)), np.full(len(x_real), float(opts["weight"]))]
        return RandomForestRegressor(**RF_PARAMS).fit(x_all, y_all, sample_weight=w)
    if name.startswith("S3_"):
        m = copy.deepcopy(base_model)
        m.set_params(warm_start=True, n_estimators=base_model.n_estimators + int(opts["add"]),
                     **REAL_OVERRIDES)
        m.fit(x_real, y_real)
        m.set_params(warm_start=False)
        return m
    raise KeyError(f"unknown retraining strategy {name!r}")


def cross_validate(base_model: RandomForestRegressor, dev: pd.DataFrame, syn_train: pd.DataFrame,
                   extra_features: pd.DataFrame | None = None, n_repeats: int = 2,
                   log=print) -> dict[str, dict[str, float]]:
    n_splits = max(2, min(5, len(dev) // 10))
    cv = RepeatedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=SEED)
    y = dev[TARGET]
    scores: dict[str, list[dict[str, float]]] = {name: [] for name in STRATEGIES}
    if extra_features is not None and not extra_features.empty:
        scores[REPORT_ONLY] = []

    for i, (tr, va) in enumerate(cv.split(dev)):
        tr_df, va_df = dev.iloc[tr], dev.iloc[va]
        for name in STRATEGIES:
            m = fit_strategy(name, base_model, tr_df, syn_train)
            scores[name].append(metrics(y.iloc[va], predict(m, va_df)))
        if REPORT_ONLY in scores:
            x_ext = encode(dev).join(extra_features.reindex(dev.index))
            m = RandomForestRegressor(**real_params()).fit(x_ext.iloc[tr], y.iloc[tr])
            pred = np.clip(m.predict(x_ext.iloc[va]), 0, 10)
            scores[REPORT_ONLY].append(metrics(y.iloc[va], pred))
        log(f"  fold {i + 1}/{n_splits * n_repeats} done")

    out = {}
    for name, folds in scores.items():
        if not folds:
            continue
        frame = pd.DataFrame(folds)
        out[name] = {
            "cv_mae": float(frame["mae"].mean()),
            "cv_mae_std": float(frame["mae"].std()),
            "cv_rmse": float(frame["rmse"].mean()),
            "cv_r2": float(frame["r2"].mean()),
        }
    return out


def select_strategy(cv_scores: dict[str, dict[str, float]]) -> str:
    deployable = {k: v for k, v in cv_scores.items() if k in STRATEGIES}
    return min(deployable, key=lambda k: deployable[k]["cv_mae"])


def run(real: pd.DataFrame, synthetic: pd.DataFrame, base: TrainedModel, report: dict,
        source: str = "Data kuesioner riil", holdout_frac: float = 0.2,
        extra_features: pd.DataFrame | None = None, log=print) -> tuple[TrainedModel, dict]:
    """Compare transfer strategies on `real`, select the best, and return (TrainedModel, summary)."""
    data = real.dropna(subset=[TARGET]).copy()
    if len(data) < 10:
        raise ValueError(f"minimal 10 baris berlabel diperlukan untuk pelatihan ulang (tersedia {len(data)})")
    syn_train = synthetic.loc[~synthetic.index.isin(base.holdout_ids)].dropna(subset=[TARGET])

    use_holdout = len(data) >= 30
    if use_holdout:
        dev, hold = train_test_split(data, test_size=holdout_frac, random_state=SEED)
    else:
        dev, hold = data, data.iloc[0:0]

    log(f"Real rows: {len(data)} (dev {len(dev)}, holdout {len(hold)})")
    scores = cross_validate(base.model, dev, syn_train, extra_features=extra_features, log=log)
    chosen = select_strategy(scores)
    log(f"Selected strategy: {chosen}")

    fairness_rows = []
    topsis_agree = {}
    if use_holdout:
        for name in STRATEGIES:
            m = fit_strategy(name, base.model, dev, syn_train)
            pred = predict(m, hold)
            scores[name].update({f"holdout_{k}": v for k, v in metrics(hold[TARGET], pred).items()})
            if name == chosen:
                hold_eval = hold.copy()
                hold_eval[PREDICTION] = pred
                fairness_rows = validation.prediction_fairness(hold_eval).to_dict(orient="records")
                res = pipeline.evaluate(hold, TrainedModel(m, base.card), weights.equal(), predicted=pred)
                topsis_agree = validation.ranking_agreement(res.topsis.closeness, hold[TARGET])
        baseline_m = metrics(hold[TARGET], np.full(len(hold), dev[TARGET].mean()))
        chosen_hold = {k.replace("holdout_", ""): v for k, v in scores[chosen].items() if k.startswith("holdout_")}
    else:
        baseline_m = metrics(dev[TARGET], np.full(len(dev), dev[TARGET].mean()))
        chosen_hold = {"mae": scores[chosen]["cv_mae"], "rmse": scores[chosen]["cv_rmse"],
                       "r2": scores[chosen]["cv_r2"]}

    final = fit_strategy(chosen, base.model, data, syn_train)
    all_pred = np.clip(final.predict(encode(data)), 0, 10)
    params = final.get_params()
    card = {
        "trained_on": source,
        "trained_date": date.today().isoformat(),
        "strategy": chosen,
        "sklearn_version": sklearn.__version__,
        "features": list(FEATURE_KEYS),
        "params": {k: params[k] for k in RF_PARAMS if k != "n_jobs"},
        "n_estimators_total": int(params["n_estimators"]),
        "n_train": int(len(dev)),
        "n_holdout": int(len(hold)),
        "cv_mae_mean": float(scores[chosen]["cv_mae"]),
        "cv_mae_std": float(scores[chosen]["cv_mae_std"]),
        "holdout": chosen_hold,
        "baseline_holdout": baseline_m,
        "base_metrics_synthetic": base.card.get("holdout"),
        "feature_importance": dict(zip(FEATURE_KEYS, map(float, final.feature_importances_))),
        "safety_quantile": SAFETY_QUANTILE,
        "safety_threshold": float(np.quantile(all_pred, SAFETY_QUANTILE)),
        "holdout_ids": [str(i) for i in hold.index],
    }
    summary = {
        "generated_at": card["trained_date"],
        "source": source,
        "n_real": int(len(data)),
        "n_dev": int(len(dev)),
        "n_holdout": int(len(hold)),
        "selected": chosen,
        "strategies": scores,
        "fairness_holdout": fairness_rows,
        "topsis_agreement_holdout": topsis_agree,
        "feature_importance": card["feature_importance"],
        "quality": {k: v for k, v in report.items()
                    if k not in ("columns_used", "columns_ignored", "unparsed_answers", "dropped_ids")},
    }
    return TrainedModel(final, card), summary
