"""Build the DUMMY demo class: 12 students sampled from the synthetic data.

    .venv/bin/python scripts/make_demo_class.py

The sample is drawn from held-out students aged 17-19 (closest to SMA age in the synthetic data),
trying seeds 0, 1, 2, ... until the class makes a non-trivial example:
  - at least 2 neighbouring ranks whose Ci differ by less than 0.01,
  - at least 4 different intervention labels,
  - 1 or 2 safety referrals.
Every row is marked source = DUMMY. These are not real students.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from spk import model, pipeline, weights  # noqa: E402
from spk.data.repository import DEMO_PATH, synthetic_repository  # noqa: E402

SIZE = 12


def main():
    trained = model.load(ROOT / "models")
    data = synthetic_repository().load().frame
    pool = data.loc[data.index.isin(trained.holdout_ids) & (data["age"] <= 19)]
    for seed in range(1000):
        cls = pool.sample(SIZE, random_state=seed)
        res = pipeline.evaluate(cls, trained, weights.equal())
        ci = np.sort(res.topsis.closeness.to_numpy())[::-1]
        close_pairs = int((np.diff(-ci) < 0.01).sum())
        n_labels = res.recs["label"].nunique()
        n_ref = int(res.recs["referral"].sum())
        if close_pairs >= 2 and n_labels >= 4 and 1 <= n_ref <= 2:
            break
    else:
        raise SystemExit("no seed met the conditions")
    out = cls.copy()
    out.index = [f"DUMMY-{i + 1:02d}" for i in range(SIZE)]
    out.index.name = "student_id"
    out["source"] = f"DUMMY (sampel data sintetis, seed {seed})"
    DEMO_PATH.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(DEMO_PATH, float_format="%.6g")
    print(f"seed {seed}: {close_pairs} close pairs, {n_labels} labels, {n_ref} referral(s) -> {DEMO_PATH}")


if __name__ == "__main__":
    main()
