"""Inspect a Google Form export: column mapping, data quality, reliability, and dropped PII.

    .venv/bin/python scripts/inspect_questionnaire.py data/questionnaire/sample_export_SYNTHETIC.csv
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from spk.data import questionnaire  # noqa: E402
from spk.data.schema import validate  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser(description="Inspect a Google Form export against questionnaire_mapping.json.")
    p.add_argument("path", type=Path, help="Path to CSV or Excel Google Form export.")
    args = p.parse_args()

    raw = questionnaire.read_export(args.path)
    conv = questionnaire.convert(raw)
    clean, val_report = validate(conv.table, id_prefix="R")
    r = conv.report
    print(f"File: {args.path} ({r['rows_raw']} raw rows -> {len(clean)} valid rows)")
    print(f"Duplicates removed: {r['duplicates_removed']} | Straight-lining rows: {r['straight_lining_rows']}")
    print(f"Dropped by validation: {len(val_report['dropped_ids'])} {val_report['invalid'] or ''}")
    print("\nMapped columns:")
    for item, header in r["columns_used"].items():
        print(f"  {item:<18} <- {header}")
    print(f"\nIgnored / PII columns ({len(r['columns_ignored'])}):")
    for header in r["columns_ignored"]:
        print(f"  - {header}")
    print("\nReliability (Cronbach's alpha):")
    print(json.dumps(r["reliability"], indent=2))
    if r["unparsed_answers"]:
        print("\nUnparsed answers:")
        print(json.dumps(r["unparsed_answers"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
