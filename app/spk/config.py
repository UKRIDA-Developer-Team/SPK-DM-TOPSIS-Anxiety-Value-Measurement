"""Constants lifted from the notebook (code/EskulSPK2026_Week8_TOPSIS_fix.ipynb)."""
import os
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = APP_DIR / "data" / "dataset.csv"
SAMPLE_GFORM_PATH = APP_DIR / "data" / "sample_gform.csv"      # SYNTHETIC demo export
PRIVATE_DATA_DIR = APP_DIR / "data" / "private"                  # real exports, gitignored
PRIVATE_REPORT_DIR = APP_DIR / "reports" / "private"             # reports with examples, gitignored

# Base model: pretrained on the Kaggle sample (the notebook's model).
MODEL_PATH = APP_DIR / "models" / "rf_anxiety_model.joblib"
METADATA_PATH = APP_DIR / "models" / "rf_anxiety_model_metadata.json"
# Real model: base model retrained on the Google Form answers (scripts/train.py --stage real).
REAL_MODEL_PATH = APP_DIR / "models" / "rf_real_model.joblib"
REAL_METADATA_PATH = APP_DIR / "models" / "rf_real_model_metadata.json"
REAL_SUMMARY_PATH = APP_DIR / "models" / "real_summary.json"     # aggregates only, no rows
MODEL_COMPARISON_PATH = APP_DIR / "models" / "model_comparison.json"


def active_model_paths():
    """SPK_MODEL=auto (default) uses the real model when it exists; base|real force one."""
    choice = os.environ.get("SPK_MODEL", "auto")
    if choice == "real" or (choice == "auto" and REAL_MODEL_PATH.exists()):
        return REAL_MODEL_PATH, REAL_METADATA_PATH
    return MODEL_PATH, METADATA_PATH

KAGGLE_DATASET = "sharmajicoder/student-mental-health-and-burnout"
KAGGLE_FILE = "student_mental_health_burnout_1M.csv"

SAMPLE_FRAC = 0.02      # 1M -> 20k rows (dataset.csv)
TRAIN_FRAC = 0.5        # 20k -> 10k rows for the RF
RANDOM_STATE = 42

# ---- Random Forest ----
TARGET = "anxiety_score"
FEATURES = [
    "age", "gender", "study_hours_per_day", "academic_performance", "exam_pressure",
    "stress_level", "sleep_hours", "physical_activity",
    "financial_stress", "family_expectation", "burnout_score",
]
# Same mapping LabelEncoder produced in the notebook (alphabetical).
GENDER_MAP = {"Female": 0, "Male": 1, "Other": 2}

RF_PARAMS = dict(
    n_estimators=200,
    min_samples_split=2,
    min_samples_leaf=2,
    max_features="sqrt",
    max_depth=10,
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

# ---- TOPSIS (code/EskulSPK2026_Week8_TOPSIS_fix.ipynb, steps 3-10) ----
# Same order as the notebook's CRITERIA_CONFIG.
CRITERIA = [
    "study_hours_per_day",
    "academic_performance",
    "rf_anxiety_score",
    "sleep_hours",
    "physical_activity",
    "financial_stress",
    "family_expectation",
    "burnout_score",
]

# benefit = higher value, more urgent; cost = lower value, more urgent.
# A+ (positive ideal) is the most urgent student: max of benefit, min of cost.
CRITERIA_TYPE = {
    "study_hours_per_day": "benefit",
    "academic_performance": "cost",
    "rf_anxiety_score": "benefit",
    "sleep_hours": "cost",
    "physical_activity": "cost",
    "financial_stress": "benefit",
    "family_expectation": "benefit",
    "burnout_score": "benefit",
}

# Notebook step 7 ranks the RF sample (10k rows) against itself; the app keeps that
# population as the reference for single students.
REFERENCE_FRAC = TRAIN_FRAC

# Alternatives in the order the notebook's labelling rule checks them (step 10).
ALTERNATIVES = ["Counseling", "Exercise", "Study", "Sleep", "Relaxation"]

# Step 10 rule: top 20% Ci -> Counseling, else the first weak area found.
COUNSELING_QUANTILE = 0.80
RULE_QUANTILES = {"physical_activity": 0.25, "study_hours_per_day": 0.75,
                  "academic_performance": 0.25, "sleep_hours": 0.25}

# Weight A: equal weights, exactly as in the notebook (step 3).
WEIGHTS_EQUAL = {c: 1 / len(CRITERIA) for c in CRITERIA}

# Weight B: the team's domain judgement. Predicted anxiety is the condition being
# screened, burnout and short sleep are its closest companions, grades weigh least.
WEIGHTS_DOMAIN = {
    "study_hours_per_day": 0.08,
    "academic_performance": 0.05,
    "rf_anxiety_score": 0.25,
    "sleep_hours": 0.15,
    "physical_activity": 0.07,
    "financial_stress": 0.10,
    "family_expectation": 0.10,
    "burnout_score": 0.20,
}

# Weight C is objective (entropy method) and is computed from the reference data at
# training time, so it lives in the model metadata, not here.
PROFILES = ["A", "B", "C"]
FIXED_WEIGHTS = {"A": WEIGHTS_EQUAL, "B": WEIGHTS_DOMAIN}

# Per-student sensitivity: each criterion weight is scaled by (1 + delta).
SENSITIVITY_DELTAS = (-0.2, -0.1, 0.1, 0.2)

# (min, max, default) for the advanced form and CSV validation. Covers the Kaggle sample
# (ages 17-29) and the questionnaire population (SMA students, sleep up to 12 h).
INPUT_RANGES = {
    "age": (12, 30, 17),
    "study_hours_per_day": (0.0, 14.0, 5.0),
    "academic_performance": (0.0, 100.0, 75.0),
    "exam_pressure": (1.0, 10.0, 6.0),
    "stress_level": (0.0, 10.0, 4.3),
    "sleep_hours": (3.0, 12.0, 7.0),
    "physical_activity": (0.0, 7.0, 3.0),
    "financial_stress": (0.0, 10.0, 5.0),
    "family_expectation": (0.0, 10.0, 6.0),
    "burnout_score": (0.0, 10.0, 1.8),
}

# ---- Retraining on real questionnaire data ----
REAL_RF_OVERRIDES = dict(min_samples_leaf=3)   # small data: bigger leaves, less memorization
REAL_MIN_ROWS_FOR_REFERENCE = 50                # below this, keep the Kaggle TOPSIS reference
SUPPRESS_BELOW = 5                              # aggregate cells with fewer rows are hidden

# ---- Ethics / safety ----
# Predicted anxiety at or above this percentile of the reference population always
# shows Counseling and a referral note, whatever the TOPSIS label says.
SAFETY_PERCENTILE = 90
# Fill in before deployment (school counselor / campus psychologist / local service).
REFERRAL_CONTACT = {
    "id": "Guru BK sekolah atau psikolog/layanan kesehatan jiwa terdekat",
    "en": "The school counselor (guru BK) or the nearest psychologist / mental-health service",
}

# Example profiles for demos and user testing (Recommendation page buttons).
EXAMPLE_PROFILES = {
    "high": {"age": 17, "gender": "Female", "study_hours_per_day": 9.0, "academic_performance": 58.0,
             "exam_pressure": 9.5, "stress_level": 8.5, "sleep_hours": 4.5, "physical_activity": 0.5,
             "financial_stress": 8.0, "family_expectation": 9.0, "burnout_score": 8.0},
    "low": {"age": 16, "gender": "Male", "study_hours_per_day": 3.0, "academic_performance": 85.0,
            "exam_pressure": 3.0, "stress_level": 2.0, "sleep_hours": 8.0, "physical_activity": 5.0,
            "financial_stress": 2.0, "family_expectation": 4.0, "burnout_score": 1.0},
}

TEAM = [
    ("Michael Tandeas", "412024021"),
    ("Yedija Teofilus", "412024011"),
    ("Juanito Dante", "412024001"),
    ("Kevin Stevanus", "412025010"),
]
