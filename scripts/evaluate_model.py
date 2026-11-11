"""Evaluate the active model and TOPSIS ranking on any labeled CSV/Excel student table or form export.

    .venv/bin/python scripts/evaluate_model.py data/questionnaire/sample_export_SYNTHETIC.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from spk import model, pipeline, validation, weights  # noqa: E402
from spk.data.repository import QuestionnaireRepository, TableRepository, read_table  # noqa: E402
from spk.data.questionnaire import looks_like_export  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser(description="Evaluate the saved model and TOPSIS ranking on labeled data.")
    p.add_argument("path", type=Path, help="Path to a labeled student table or Google Form export (.csv/.xlsx).")
    args = p.parse_args()

    trained = model.load(ROOT / "models")
    raw = read_table(args.path)
    repo = QuestionnaireRepository(args.path) if looks_like_export(raw) else TableRepository(args.path, args.path.name, "")
    data = repo.load()
    if not data.has_measured_anxiety:
        raise SystemExit("the file has no measured anxiety_score column to evaluate against")

    res = pipeline.evaluate(data.frame, trained, weights.equal())
    ev = validation.batch_evaluation(res.students, res.topsis.closeness, min_rows=1)
    print(f"File: {args.path.name} (n={ev['n']})")
    print(f"Model: MAE={ev['mae']:.4f}  RMSE={ev['rmse']:.4f}  R²={ev['r2']:.4f}")
    print(f"TOPSIS (equal weights): Spearman ρ={ev['spearman']:.4f}  Top-20% hit={ev['top20_hit']:.1%}")
    fair = validation.prediction_fairness(res.students)
    if not fair.empty:
        print("\nGender fairness:")
        print(fair.to_string(index=False))


if __name__ == "__main__":
    main()
