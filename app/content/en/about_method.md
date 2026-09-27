### Data

| Source | Content | Role |
|---|---|---|
| Kaggle *Student Mental Health & Burnout* (1M rows) | 2% random sample = 20,000 rows, 20 columns | Pretraining; 10,000 rows form the TOPSIS reference population |
| Google Form questionnaire for high-school students | ~50 questions (academics, sleep, social media, family, exercise, fatigue, peers, psychological items, eating habits) | Retraining on real data; testing on new data |

The questionnaire data is **confidential**: the raw file never enters the repository, personal columns (timestamp, birth date, school, friend's name) are dropped right after age is computed, and the app only ships aggregate summaries.

### Data preparation

- **Kaggle**: no missing values; `gender` has a fixed code (`Female=0, Male=1, Other=2`, the same as the notebook's LabelEncoder); a 50% sample (10,000 rows) is split 80/20 into train/test (`random_state=42`).
- **Google Form → 11 model features** (`spk/gform.py`): text answers become numbers, then are scaled to the Kaggle feature ranges:
  - study and sleep hours: range text ("1 jam 30 menit") → hours;
  - exam pressure: Likert 1-5 → 1-10;
  - stress level: normalized mean of too-many-tasks, not-enough-time, late tasks, late-night study × 10;
  - financial stress: reverse of "enough pocket money" × 10;
  - family expectation and burnout: mean of their items × 10;
  - **target** anxiety score: sum of the 5 *Psikologis* items (concentration item reversed), 0-20 → 0-10.
  The target items are **never** used as features (prevents label leakage).

### Modeling (Data Mining)

A **Random Forest Regressor** (200 trees, max depth 10, `min_samples_leaf=2`, `max_features="sqrt"`) predicts `anxiety_score`. With real data, seven strategies are compared by repeated 5-fold cross-validation: the Kaggle model as is, an RF on real data only, Kaggle + real combined with real rows weighted 1/10/50, and warm start (adding 200/600 trees grown on real data). The strategy with the lowest MAE is deployed.

### Decision (DSS - TOPSIS)

Follows the notebook `EskulSPK2026_Week8_TOPSIS_fix.ipynb`:

1. **Criteria** (8): study hours, report grades, RF-predicted anxiety, sleep hours, physical activity, financial stress, family expectation, burnout. *Benefit* = higher is more urgent; *cost* (grades, sleep, physical activity) = lower is more urgent.
2. **Decision matrix** X (students × criteria) → **vector normalization** `r = x / √Σx²` → **weighted** `v = w·r`.
3. **Ideal solutions**: A+ = the most urgent student (max benefit, min cost), A− = the least urgent.
4. **Distances** `D+ = √Σ(v − A+)²`, `D− = √Σ(v − A−)²` → **preference value** `Ci = D− / (D+ + D−)`; higher Ci = higher priority.
5. **Label**: Ci in the top 20% → Counseling; otherwise physical activity < Q1 → Exercise; study hours > Q3 or grades < Q1 → Study; sleep < Q1 → Sleep; the rest → Chill/Healing.

Vector norms, A+/A− and thresholds come from a **reference population** (the notebook's 10,000-student RF sample), so a single new student can be scored and students in that population get exactly the notebook's result. Weights: **A** equal (notebook), **B** domain-based, **C** entropy (objective, from the data).

### Evaluation

MAE, RMSE, R² on the test set; comparison with linear regression, a decision tree, gradient boosting and a mean baseline; per-student and population weight sensitivity (±10%/±20%); stability over 100 random perturbations (label kept, Counseling group kept, Spearman rank correlation); comparison of the three weight profiles; fairness check by gender; evaluation on new responses via file upload.
