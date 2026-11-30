"""Compare fixed priority rankings for the real-data Random Forest locally."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.model_selection import RepeatedKFold, train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from spk import model, retrain, validation, weights
from spk.criteria import CRITERION_KEYS, FEATURE_KEYS, KINDS, PREDICTION, TARGET
from spk.data import questionnaire
from spk.data.schema import validate
from spk.pipeline import criteria_matrix
from spk.topsis import topsis
from web.state import AppState


def labeled_responses(path: Path) -> pd.DataFrame:
    reader = pd.read_excel if path.suffix.lower() in (".xlsx", ".xls") else pd.read_csv
    headers = reader(path, nrows=0).columns.tolist()
    columns, missing = questionnaire.find_columns(headers, questionnaire.load_mapping())
    if missing:
        raise ValueError(f"Required questionnaire items are missing: {', '.join(missing)}.")
    raw = reader(path, usecols=list(columns.values()), dtype=str)
    clean, _ = validate(questionnaire.convert(raw).table)
    if TARGET not in clean or clean[TARGET].notna().sum() < 2:
        raise ValueError("At least two valid responses with questionnaire scores are required.")
    return clean.dropna(subset=[TARGET]).loc[:, [*FEATURE_KEYS, TARGET]]


def exclude_seen_responses(fresh: pd.DataFrame, original: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    fields = [*FEATURE_KEYS, TARGET]
    original_values = pd.MultiIndex.from_frame(original[fields])
    fresh_values = pd.MultiIndex.from_frame(fresh[fields])
    known = fresh_values.isin(original_values)
    return fresh.loc[~known], int(known.sum())


def profiles(state: AppState) -> dict[str, dict[str, float]]:
    equal = weights.equal()
    half_on_prediction = {
        key: 0.5 if key == PREDICTION else 0.5 / (len(CRITERION_KEYS) - 1) for key in CRITERION_KEYS
    }
    result = {"equal_topsis": equal, "half_on_predicted_anxiety_topsis": half_on_prediction}
    if state.data_weights is not None:
        result["published_data_weighted_topsis"] = state.data_weights
    return result


def ranking_scores(responses: pd.DataFrame, prediction: pd.Series, weight_profiles: dict) -> dict[str, dict]:
    matrix = criteria_matrix(responses.assign(**{PREDICTION: prediction}))
    return {
        "prediction_only": validation.ranking_agreement(prediction, responses[TARGET]),
        **{name: validation.ranking_agreement(topsis(matrix, w, KINDS).closeness, responses[TARGET])
           for name, w in weight_profiles.items()},
    }


def compare_development(dev: pd.DataFrame, state: AppState, weight_profiles: dict) -> dict:
    folds = RepeatedKFold(n_splits=5, n_repeats=2, random_state=model.SEED)
    scores = {name: [] for name in ("prediction_only", *weight_profiles)}
    prediction_errors = []
    for train_idx, test_idx in folds.split(dev):
        train, test = dev.iloc[train_idx], dev.iloc[test_idx]
        forest = retrain.fit_strategy("S1_real", state.model.model, train, state.reference.frame)
        predicted = model.predict(forest, test)
        prediction_errors.append(model.metrics(test[TARGET], predicted)["mae"])
        for name, ranking in ranking_scores(test, predicted, weight_profiles).items():
            scores[name].append(ranking)

    rankings = {}
    for name, rows in scores.items():
        averages = pd.DataFrame(rows).mean()
        rho = averages["spearman"]
        rankings[name] = {
            "mean_spearman": None if pd.isna(rho) else float(rho),
            "mean_top20_overlap": float(averages["top20_hit"]),
        }
    return {
        "folds": folds.get_n_splits(),
        "mean_prediction_mae": float(pd.Series(prediction_errors).mean()),
        "rankings": rankings,
    }


def compare_evaluation(dev: pd.DataFrame, evaluation: pd.DataFrame, state: AppState, weight_profiles: dict) -> dict:
    candidate = retrain.fit_strategy("S1_real", state.model.model, dev, state.reference.frame)
    candidate_prediction = model.predict(candidate, evaluation)
    current_prediction = model.predict(state.model, evaluation)
    current_matrix = criteria_matrix(evaluation.assign(**{PREDICTION: current_prediction}))
    current_ranking = topsis(current_matrix, weight_profiles["equal_topsis"], KINDS)
    rankings = ranking_scores(evaluation, candidate_prediction, weight_profiles)
    rankings["current_model_equal_topsis"] = validation.ranking_agreement(
        current_ranking.closeness, evaluation[TARGET]
    )
    for scores in rankings.values():
        if pd.isna(scores["spearman"]):
            scores["spearman"] = None
    return {
        "responses": len(evaluation),
        "prediction_metrics": {
            "real_data_forest": model.metrics(evaluation[TARGET], candidate_prediction),
            "current_model": model.metrics(evaluation[TARGET], current_prediction),
        },
        "rankings": rankings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="Local Google Forms export with the anxiety-score items.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--reserved", action="store_true", help="Run an internal check on the reserved 20%% of this export.")
    mode.add_argument("--fresh", type=Path, help="Independently collected export for the fixed comparison.")
    args = parser.parse_args()
    responses = labeled_responses(args.export)
    dev, reserved = train_test_split(responses, test_size=0.2, random_state=model.SEED)
    summary = {
        "development_responses": len(dev),
        "reserved_responses": len(reserved),
        "seed": model.SEED,
    }
    if args.reserved:
        if len(reserved) < 2:
            parser.error("The internal check requires at least two reserved labeled responses.")
        state = AppState()
        summary["reserved_check"] = compare_evaluation(dev, reserved, state, profiles(state))
    elif args.fresh is None:
        if len(dev) < 10:
            parser.error("Five-fold evaluation requires at least two development responses per fold.")
        state = AppState()
        summary["development"] = compare_development(dev, state, profiles(state))
    else:
        fresh, seen = exclude_seen_responses(labeled_responses(args.fresh), responses)
        if len(fresh) < 2:
            parser.error(f"At least two fresh labeled responses are required after excluding {seen} exact matches.")
        state = AppState()
        summary["fresh"] = {
            "exact_matches_excluded": seen,
            **compare_evaluation(dev, fresh, state, profiles(state)),
        }
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
