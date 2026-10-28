"""Pick the students for the UTS spreadsheet and record what the app computes for them.

Output: deliverables/uts/uts_data.json (inputs, RF predictions, TOPSIS reference, weights, app results).
The spreadsheet rebuilds the TOPSIS part with Excel formulas; these app results are the check.
Run from app/:  .venv/bin/python ../deliverables/build/uts_data.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "app"))

from spk import config, data, model, recommend, topsis  # noqa: E402


def main():
    rf, meta = model.load_base()
    ref = meta["topsis_reference"]
    df = data.load_dataset()
    pop = data.reference_population(df)                      # the notebook's 10k population, notebook row order
    crit = recommend.criteria_frame(rf, pop)
    res = topsis.run(crit, topsis.profile_weights("A", ref), ref, ref["ci"]["A"]["q80"])

    # 8 population rows in notebook order: at most 2 per label until all 5 labels appear
    picked, seen = [], {}
    for idx in res.index:
        lab = res.at[idx, "label"]
        if seen.get(lab, 0) < 2:
            picked.append(idx)
            seen[lab] = seen.get(lab, 0) + 1
        if len(picked) == 8 and len(seen) == 5:
            break
    if len(seen) < 5:
        raise SystemExit(f"not every label covered: {seen}")

    rows = [("S01", "Contoh aplikasi: Risiko tinggi", dict(config.EXAMPLE_PROFILES["high"]), None),
            ("S02", "Contoh aplikasi: Risiko rendah", dict(config.EXAMPLE_PROFILES["low"]), None)]
    for k, idx in enumerate(picked):
        f = {c: (pop.at[idx, c] if c == "gender" else float(pop.at[idx, c])) for c in config.FEATURES}
        f["age"] = int(f["age"])
        rows.append((f"S{k + 3:02d}", f"Populasi notebook (indeks {idx}, STU{idx + 1:05d})", f,
                     float(pop.at[idx, config.TARGET])))

    students = []
    for sid, source, feats, actual in rows:
        out = {"id": sid, "source": source, "features": feats, "actual_anxiety": actual, "app": {}}
        for p in config.PROFILES:
            a = recommend.assess(rf, meta, feats, p)
            out.update(rf_score=a.rf_score, rf_percentile=a.rf_percentile, safety=bool(a.safety))
            out["app"][p] = {"preference": a.preference, "d_plus": a.d_plus, "d_minus": a.d_minus,
                             "percentile": a.priority_percentile, "label": a.label,
                             "flags": {k: bool(v) for k, v in a.flags.items()}}
            if p == "A":
                out["sensitivity_A"] = [
                    {"criterion": r.criterion, "delta": r.delta, "preference": r.preference, "label": r.label,
                     "changed": bool(r.changed)} for r in a.sensitivity.itertuples()]
        students.append(out)

    payload = {
        "criteria": config.CRITERIA, "criteria_type": config.CRITERIA_TYPE, "alternatives": config.ALTERNATIVES,
        "reference": {c: ref["criteria"][c] for c in config.CRITERIA}, "reference_n": ref["n"],
        "weights": {p: topsis.profile_weights(p, ref) for p in config.PROFILES},
        "ci_q80": {p: ref["ci"][p]["q80"] for p in config.PROFILES},
        "scenario_q80_A": {topsis.scenario_key("A", c, d): ref["ci"][topsis.scenario_key("A", c, d)]["q80"]
                           for c in config.CRITERIA for d in config.SENSITIVITY_DELTAS},
        "deltas": list(config.SENSITIVITY_DELTAS),
        "safety_percentile": config.SAFETY_PERCENTILE, "rf_metrics": meta["metrics"], "students": students,
    }
    out = ROOT / "deliverables" / "uts" / "uts_data.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    for s in students:
        a = s["app"]["A"]
        print(s["id"], s["source"][:40], round(s["rf_score"], 3), round(a["preference"], 6), a["label"],
              {p: s["app"][p]["label"] for p in "BC"}, s["safety"],
              sum(x["changed"] for x in s["sensitivity_A"]))
    print("->", out)


if __name__ == "__main__":
    main()
