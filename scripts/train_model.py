"""Train or compare the Random Forest model and save artifacts to models/.

Default (no flags): train on the configured reference repository (synthetic by default):
    .venv/bin/python scripts/train_model.py

Stages:
    --stage synthetic   Train the base model on the configured reference data (default)
    --stage compare     Compare 5 regression algorithms on the reference data -> models/model_comparison.json
    --stage real        Compare 7 transfer strategies on real questionnaire data (uses SPK_REFERENCE_*)
                        and save retrained model + aggregate real_summary.json + gitignored report
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from spk import model, retrain  # noqa: E402
from spk.data.repository import reference_repository, synthetic_repository  # noqa: E402


def stage_synthetic() -> None:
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


def stage_compare() -> None:
    data = reference_repository().load()
    if not data.has_measured_anxiety:
        raise SystemExit("the reference data has no anxiety_score column; cannot compare algorithms")
    comp = model.compare_algorithms(data.frame)
    path = model.save_comparison(comp, ROOT / "models")
    print(f"algorithm comparison -> {path}")
    for key, row in comp.items():
        print(f"  {row['label']:<30} CV MAE {row['cv_mae']:.4f} ± {row['cv_mae_std']:.4f}"
              f" | Holdout MAE {row['holdout_mae']:.4f}  R² {row['holdout_r2']:.4f}")


def _write_private_report(path: Path, summary: dict) -> None:
    lines = [
        "# Real-data retraining report",
        "",
        f"Generated {summary['generated_at']} ({summary['source']}). PRIVATE: do not commit.",
        "",
        f"- Real rows: {summary['n_real']} (dev {summary['n_dev']}, holdout {summary['n_holdout']})",
        f"- Selected strategy: **{summary['selected']}**",
        "",
        "## Strategy comparison",
        "",
        "| Strategy | CV MAE (±SD) | CV RMSE | CV R² | Holdout MAE | Holdout R² |",
        "|---|---|---|---|---|---|",
    ]
    for name, s in summary["strategies"].items():
        mark = " **(selected)**" if name == summary["selected"] else ""
        lines.append(
            f"| {name}{mark} | {s['cv_mae']:.4f} ± {s['cv_mae_std']:.4f} | {s['cv_rmse']:.4f} | "
            f"{s['cv_r2']:.4f} | {s.get('holdout_mae', float('nan')):.4f} | "
            f"{s.get('holdout_r2', float('nan')):.4f} |"
        )
    lines += [
        "",
        "## Fairness on holdout (by gender)",
        "",
        "```json",
        json.dumps(summary["fairness_holdout"], indent=2),
        "```",
        "",
        "## Quality summary",
        "",
        "```json",
        json.dumps(summary["quality"], indent=2, ensure_ascii=False, default=str),
        "```",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))


def stage_real(dry_run: bool = False) -> None:
    real_data = reference_repository().load()
    if not real_data.has_measured_anxiety:
        raise SystemExit("the real dataset has no measured anxiety_score column; cannot retrain")
    base = model.load(ROOT / "models")
    syn = synthetic_repository().load().frame
    trained, summary = retrain.run(real_data.frame, syn, base, real_data.report, source=real_data.name)
    if dry_run:
        print("Dry run: no files written.")
        print(json.dumps(summary, indent=2, default=str))
        return
    model.save(trained, ROOT / "models")
    (ROOT / "models" / "real_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    _write_private_report(ROOT / "reports" / "private" / "real_data_report.md", summary)
    print(f"retrained model saved ({summary['selected']}) -> {ROOT / 'models'}")


def main() -> None:
    p = argparse.ArgumentParser(description="Train, compare, or retrain the anxiety Random Forest model.")
    p.add_argument("--stage", choices=["synthetic", "compare", "real"], default="synthetic")
    p.add_argument("--dry-run", action="store_true", help="Run --stage real without saving files.")
    args = p.parse_args()
    if args.stage == "synthetic":
        stage_synthetic()
    elif args.stage == "compare":
        stage_compare()
    else:
        stage_real(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
