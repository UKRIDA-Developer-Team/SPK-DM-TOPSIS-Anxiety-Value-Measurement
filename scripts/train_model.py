"""Train the Random Forest on the reference data and save it to models/.

    .venv/bin/python scripts/train_model.py

Uses the configured reference data (SPK_REFERENCE_KIND / SPK_REFERENCE_PATH, default: synthetic).
The data needs the measured anxiety column (anxiety_score) to train.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from spk import model  # noqa: E402
from spk.data.repository import reference_repository  # noqa: E402


def main():
    data = reference_repository().load()
    if not data.has_measured_anxiety:
        raise SystemExit("the reference data has no anxiety_score column; the model cannot be trained on it")
    trained = model.train(data.frame, source=data.name)
    model.save(trained, ROOT / "models")
    c = trained.card
    print(f"trained on {c['n_train']} students, held out {c['n_holdout']} ({data.name})")
    print(f"holdout MAE {c['holdout']['mae']:.4f}  RMSE {c['holdout']['rmse']:.4f}  R² {c['holdout']['r2']:.4f}"
          f"  | baseline MAE {c['baseline_holdout']['mae']:.4f}  | CV MAE {c['cv_mae_mean']:.4f} ± {c['cv_mae_std']:.4f}")
    print(f"referral threshold (P90 of predictions): {c['safety_threshold']:.3f}")


if __name__ == "__main__":
    main()
