# How the app works

This document explains the rebuilt decision-support app from top to bottom: what it is for, what each page does, what
happens in the code behind every number, how data mining and TOPSIS divide the work, what changed from the old app,
and what is in the archive. All numbers come from the app running on the current synthetic data (model trained
2026-10-28).

Contents:
1. What the app is for
2. The big picture
3. Who does what: data mining vs. decision support
4. The interface
5. Inside the code, step by step
6. A full example: the demo class
7. Results on the 20,000-student reference data
8. What changed from the old app, and why
9. What is in the archive
10. Limitations and open decisions
11. File map
12. Questions and answers (for the presentation)

---

## 1. What the app is for

A BK (school counselling) teacher has far more students than time. The app answers two questions for a group of
students:

1. **Who should be seen first?** A priority ranking.
2. **What kind of help fits each student?** One of five interventions: Konseling, Olahraga, Belajar, Tidur,
   Chill/Healing. A safety rule sends the highest-risk students to a professional.

It is a screening aid, **not a diagnosis**. The interface words results as "perlu perhatian" and "disarankan", and
the method is fully documented (here and on the *Cara perhitungan* page) so it can be checked and overruled.

Until the team's questionnaire data is ready, the app runs on **synthetic data**: a 20,000-row sample of the Kaggle
dataset *Student Mental Health and Burnout*. A 12-student **dummy** example class is drawn from it. A small *Data contoh* badge in the header marks it.

---

## 2. The big picture

```
 Student answers (11 features)
        │
        ├──────────────► [DATA MINING] Random Forest ──► predicted anxiety 0–10  (criterion C3)
        │                                                        │
        └──── 7 answers used directly (C1, C2, C4–C8) ───────────┤
                                                                 ▼
                                   [DECISION] TOPSIS over 8 criteria ──► Cᵢ ──► priority ranking
                                                                 │
                                   [DECISION] rules ──► intervention label + safety referral
                                                                 │
                                   [DECISION] sensitivity: does it survive weight changes?
                                                                 │
        [DATA MINING] validation ◄───────────────────────────────┘
        (model accuracy; does the ranking match measured anxiety?)
```

In one sentence each:
- **Data mining measures.** It turns questionnaire answers into a predicted anxiety level, and later checks whether
  the decision tracks real anxiety.
- **TOPSIS decides who goes first.** It combines that prediction with sleep, exercise, study load, grades, money,
  family pressure and burnout into one priority score.
- **The rules decide what to do.** They turn each student's rank and weakest area into one concrete intervention,
  with a safety net for the highest-risk students.

---

## 3. Who does what: data mining vs. decision support

| Question | Method | Part |
|---|---|---|
| How anxious is this student likely to be? | Random Forest regression: 11 features → score 0–10 | Data mining |
| Who should be seen first? | TOPSIS over 8 criteria → closeness Cᵢ → rank | Decision support |
| What intervention fits? | Rules: top 20% Cᵢ → Konseling; otherwise the student's most severe weak area | Decision support |
| Who needs a professional? | Predicted anxiety ≥ 90th percentile of the reference data → referral | Decision support, using the DM output |
| Is the result robust? | Sensitivity analysis: each weight ±10% / ±20%, TOPSIS rerun | Decision support |
| Are the model and the ranking right? | MAE / RMSE / R², cross-validation; Spearman ρ between Cᵢ and measured anxiety; top-20% hit rate; criteria direction check | Data mining |
| (optional) How important is each criterion? | Equal weights by default; optional data-based profile: weight ∝ \|Spearman ρ\| with measured anxiety | Default = decision; optional = DM |

**Why data mining does not set the weights by default.** Another group derived weights from data mining. We tested
that on our data (held-out students, ranking agreement with measured anxiety):

| Design | Spearman ρ | Weights it produces |
|---|---|---|
| 7 observed factors, equal weights, no DM | 0.668 | equal |
| Weights from RF permutation importance | 0.686 | burnout 0.82; sleep 0.002; grades 0.000 |
| Same, 9 factors (+ stress, exam pressure) | 0.764 | stress 0.76 + burnout 0.23; the rest ≈ 0 |
| **Ours: RF prediction as C3, equal weights** | 0.695 | equal |

Importance-based weights collapse onto one or two factors. Sleep, exercise and grades drop to almost zero, and those
are exactly what the interventions act on. The best of those designs only matches sorting by the RF prediction alone
(ρ 0.764), so TOPSIS would add nothing. The app therefore uses data mining to *predict* and to *validate*. A milder
data-based weight profile (proportional to |ρ|, which does not collapse) is available as an option and is validated
next to the default.

---

## 4. The interface

The interface is built for the counselor, who wants to know whom to see first and what to do, not how TOPSIS works.
It has two modes in the header, **Analisis kelas** (class analysis) and **Analisis satu siswa** (single-student
analysis), plus **Pengaturan** (settings). Switching modes and opening a student never reloads the page.

```
Analisis kelas:       load class ──► ranked list ──► click a student ──► drawer ──► export flagged students
                                         ▲                                  │
                                         └──── filters and sort are kept ───┘
Analisis satu siswa:  form ──► result next to it (same layout as the student drawer)
```

Wording follows one rule: results say "perlu perhatian" (needs attention) and "disarankan" (suggested), never a
diagnosis. TOPSIS terms (Cᵢ, A⁺, D⁻, …) appear only on the *Cara perhitungan* page.

### Analisis kelas (`/`)
From top to bottom:
- **A short introduction** (four sentences) says what the list is, what each student is judged on, that clicking a
  student shows the reasons and suggestions, and that it is a screening aid, not a diagnosis.
- **The data bar** names the loaded class and its size, shows a small *Data contoh* badge when the data is dummy, and
  has a **Ganti data kelas** button that opens the data settings.
- **Summary, search, filters, export:**
  - one line: "3 perlu konseling · 2 disarankan rujukan ke psikolog";
  - search by ID (press `/` from anywhere; Enter opens the only match; ↓ moves into the list);
  - filters Semua / Tinggi / Sedang / Rendah with counts, and *Hanya rujukan* (referrals only);
  - "Unduh N perlu perhatian (CSV)" downloads every student who is Tinggi or referred. Columns: rank, ID, level,
    score, referral, suggested actions, main factors.
- **A one-line legend** explains the levels with the current cut-offs and the score, and says rows are clickable.
  Example: "Tinggi 20% skor teratas, disarankan konseling · Sedang 30% berikutnya · Rendah sisanya".
- **The table** is dense and every column is sortable:

  | Column | Content |
  |---|---|
  | # | Rank |
  | ID siswa | Student ID |
  | Prioritas | Level, colour-coded |
  | Skor | 0–100 (can be hidden in settings) |
  | Faktor utama | The main factor in words, e.g. "Kurang tidur" |
  | Saran | Short action, e.g. "Konseling", "Pola tidur", "Rujukan psikolog" |

  Rows are keyboard-focusable: ↑/↓ moves, Enter opens. Large groups render 200 rows at a time.
- **Colour encodes priority only:** red for Tinggi and referrals, amber for Sedang, grey for Rendah. One neutral
  accent marks focus, the active filter and the active mode.
- **If the server cannot be reached,** a plain message says so and offers *Coba lagi* (retry), instead of a browser
  error.

### The student drawer
It opens from the right without leaving the list. ↑/↓ (or the ‹ › buttons) step through the students in the current
filtered and sorted order; Esc closes it and returns focus to the row. The URL gets `#siswa=ID`, so a view can be
bookmarked. The drawer shows:
1. **Priority level:** "Prioritas tinggi — Perlu perhatian lebih dulu", the score and the rank ("skor 87,1 dari
   100 · peringkat 1 dari 12").
2. **Faktor utama**, up to three factors, each in words with the student's value and the group median. Example:
   "Kelelahan tinggi — Tingkat kelelahan 6,1 dari 10 · median kelompok 1,8".
3. **Saran:** the suggested actions in order. A referral comes first ("Pertimbangkan rujukan ke psikolog"), then the
   main action, then the other areas.
4. **Rincian per faktor:** all eight factors C1–C8, one row each:
   - the student's value and the class median;
   - which direction needs attention ("tinggi = perlu perhatian" or "rendah = perlu perhatian");
   - a small bar with the student's **position**: the percentage of other students who are better off on that factor.
     DUMMY-04's sleep of 3,7 hours is 100%: no one in the class sleeps less.

   Rows where the student is worse than the median are bold.
5. **Dibanding kelompok:** a small strip. It shows every classmate's score as a tick (or a mini-histogram for large
   groups), the Sedang/Tinggi cut-offs and this student's dot, plus one sentence: "Skornya lebih tinggi dari 82%
   siswa di kelompok ini."

### Analisis satu siswa
A two-column view, with the form on the left and the result on the right:
- **Introduction:** one short paragraph. The student is compared with the 20,000 reference students, and the form
  starts at the reference medians.
- **The form** has 11 inputs grouped as Identitas, Belajar, Tidur dan aktivitas, and Tekanan dan kondisi, each with
  its unit. Two links fill in a high-risk or low-risk example and calculate it at once.
- **The result** uses the same format as the drawer, with positions measured against the reference data. The wording says "data pembanding" (reference data)
  instead of "kelompok" (class). Invalid inputs are listed above the form with the allowed range.

### Pengaturan (settings)
Everything here is optional; the defaults give a result without opening it. Settings are remembered in the browser.
- **Data kelas** (also opened by *Ganti data kelas*): the example class, the 20,000 synthetic students, or **upload** a CSV/Excel file. The file can be a
  student table or a raw Google Form export; the format is detected automatically. Uploads stay in server memory only.
- **Batas prioritas:** Tinggi = top X% (default 20), Sedang = next Y% (default 30). Tinggi is also who gets the
  Konseling suggestion, so the two never disagree.
- **Bobot faktor:**
  - *Sama rata* (default);
  - *Penilaian pakar* (appears once an expert-ratings file exists);
  - *Berdasarkan data*;
  - *Atur sendiri*: eight numbers that only matter relative to each other.
- **Tampilan:** show or hide the 0–100 score.
- Links: **Cara perhitungan** and **Kembalikan ke bawaan** (restore defaults).

### Cara perhitungan (`/cara-perhitungan`)
The only page with the method. It is a plain document page that opens from the settings drawer and covers:
- the summary;
- the factors and their direction;
- the TOPSIS steps and formulas, with the hand-calculated example;
- how the main factors are chosen;
- the action rules;
- the weight profiles with their values;
- the model's accuracy against the baseline;
- the validation tables.

### What was removed and why
The overview page, the Data page, the KPI cards, the Cᵢ histogram and the recommendation bar chart are gone; none of
them supported a decision. The method explanations that used to sit above every result are gone too; a short,
plain introduction and a one-line legend took their place. The
explanations now live in this document and on *Cara perhitungan*.

## 5. Inside the code, step by step

The code is split so that each part can be replaced without touching the others:

```
spk/criteria.py      definitions: 11 features, 8 criteria (code, column, type, reason)
spk/data/            the ONLY place that reads files
spk/model.py         data mining 1: Random Forest (train, predict, save, load, model card)
spk/topsis.py        the method itself; pure computation, knows nothing about students or files
spk/weights.py       where weights come from
spk/recommend.py     decision rules after TOPSIS
spk/pipeline.py      glue: student table → prediction → TOPSIS → rules
spk/sensitivity.py   weight perturbation
spk/validation.py    data mining 2: checks against measured anxiety
spk/explain.py       plain-language view: priority level, score, main factors, action wording
web/                 one page + JSON API (state.py loads everything once; app.py routes; static/; templates/)
```

### 5.1 Data layer (`spk/data/`)

**One format.** Every source is turned into the *student table* (`schema.py`): `student_id`, the 11 features,
optionally `anxiety_score` (measured) and `source`. `validate()`:
- checks that the columns exist and the IDs are unique (missing IDs are created);
- normalises gender spellings;
- converts numbers and enforces plausible ranges (e.g. sleep 3–12 h, grades 0–100);
- **drops** rows with any missing or invalid feature and lists them in a report. It does not impute: a guessed value
  would silently move a student in the ranking.

**One interface.** `repository.py` defines `StudentRepository` with a single method, `load() → StudentData` (the
table plus name, description, DUMMY flag and validation report). Implementations:
- `TableRepository`: a CSV/Excel file already in the table format;
- `QuestionnaireRepository`: a raw Google Form export, converted first;
- `synthetic_repository()` and `demo_repository()`: the two built-in sets;
- `reference_repository()`: whichever the environment variables select
  (`SPK_REFERENCE_KIND=synthetic|table|questionnaire`, `SPK_REFERENCE_PATH=…`);
- `from_upload()`: an uploaded file, with the format detected by its columns (max 5 MB, .csv/.xlsx only).

Nothing else in the app opens a file. Swapping synthetic data for questionnaire data, or later a database, means
adding or choosing a repository; TOPSIS, the rules and the pages do not change.

**Questionnaire converter** (`questionnaire.py` + `questionnaire_mapping.json`):
- **Columns are found by explicit rules** in the mapping file: "header contains …", plus an `occurrence` number for
  the two questions that appear twice under the same title. This replaces the old app's fuzzy column guessing.
- **Answers are parsed by kind:**
  - hours ("1 jam 30 menit" → 1.5);
  - numbers;
  - Likert scales coded 1..n;
  - fixed maps ("1-2 hari" → 1.5);
  - dates.
- **The 11 features are derived** with documented formulas (e.g. burnout = 10 × the mean of three agreement items
  rescaled to 0–1; financial stress is reversed from "I have enough pocket money"). Measured anxiety is the five
  GAD-style items summed (concentration reversed) and halved, giving 0–10.
- **Duplicate submissions are removed.** Only the derived numbers leave the module, so names, e-mails and schools are
  never copied. On the synthetic sample export, all 250 rows convert, 28 unused columns are ignored, and none are
  dropped.

The full format reference is `docs/questionnaire-format.md`.

**Synthetic and demo data:**
- `data/synthetic/students_synthetic.csv`: the 20,000-row Kaggle sample (2%, `random_state=42`). Only the 11
  features and the measured anxiety are kept. The four outcome columns that would leak the answer
  (`mental_health_index`, `depression_score`, `risk_level`, `dropout_risk`) are left out. Ages are 17–29 (the Kaggle
  population is university students).
- `data/demo/demo_class_DUMMY.csv`: 12 students made by `scripts/make_demo_class.py`. They are drawn from held-out
  students aged 17–19, using the first seed that gives a non-trivial class:
  - at least two near-ties (Cᵢ within 0.01);
  - at least four different labels;
  - one or two referrals.

  Seed 1 qualified. IDs are `DUMMY-01..12` and every row's `source` says DUMMY.

### 5.2 Data mining 1: the Random Forest (`spk/model.py`)

- **Inputs:** the 11 features; gender encoded Female 0 / Male 1 / Other 2. **Target:** measured anxiety (0–10).
- **Parameters** (from the team's notebook): 200 trees, max_depth 10, min_samples_leaf 2, min_samples_split 2,
  max_features "sqrt", random_state 42.
- **Training** (`scripts/train_model.py`): 80% of the reference data trains the model (16,000 students). The other
  20% (4,000) is held out, and their IDs are saved in `models/model_card.json` so every later check uses students
  the model never saw.

| Metric | Random Forest | Baseline (always the training mean) |
|---|---|---|
| MAE on held-out students | **0.766** | 1.217 |
| RMSE | 0.952 | 1.509 |
| R² | 0.601 | −0.001 |
| 5-fold CV MAE (training part) | 0.773 ± 0.005 | |

- **Feature importance:** stress 0.451 · burnout 0.309 · financial stress 0.063 · exam pressure 0.047 · family
  expectation 0.036 · study hours 0.028 · sleep 0.022 · exercise 0.018 · grades 0.016 · age 0.008 · gender 0.002.
- **Prediction:** clipped to 0–10. It becomes criterion **C3**.
- **Referral threshold:** the 90th percentile of predictions over the whole reference data is stored as a fixed
  number in the model card. Now **4.53**.
- **Safety check:** the saved model is refused if the installed scikit-learn version differs from the one that
  trained it. Retraining fixes that.

### 5.3 TOPSIS (`spk/topsis.py`)

`topsis(matrix, weights, kinds)` takes any decision matrix (rows = alternatives, columns = criteria) and returns a
`TopsisResult` that keeps every intermediate value.

1. **Check the input.** The matrix must be non-empty, numeric with no gaps, and have unique row IDs. Each criterion
   needs type `benefit` or `cost`. Weights must match the criteria, be ≥ 0 and have a positive sum; they are
   rescaled to sum to 1.
2. **Vector normalisation:** rᵢⱼ = xᵢⱼ / √(Σᵢ xᵢⱼ²). Units disappear and every column has length 1. A column that
   is all zeros has no direction: its r stays 0 and a warning is recorded.
3. **Weighting:** vᵢⱼ = wⱼ · rᵢⱼ.
4. **Ideal solutions from the group being ranked:** A⁺ⱼ = max v (benefit) or min v (cost); A⁻ⱼ is the opposite.
5. **Distances:** D⁺ᵢ = √Σⱼ(vᵢⱼ − A⁺ⱼ)², D⁻ᵢ = √Σⱼ(vᵢⱼ − A⁻ⱼ)².
6. **Closeness:** Cᵢ = D⁻ᵢ / (D⁺ᵢ + D⁻ᵢ). If D⁺ + D⁻ = 0, the student equals both ideals, which only happens when all
   students are identical; Cᵢ is then 0.5 with a warning.
7. **Rank:** from the largest Cᵢ. Ties share the best rank (1, 2, 2, 4); Cᵢ is rounded to 12 decimals first so float
   noise does not split a real tie.

`result.steps(id)` gives one alternative's full per-criterion breakdown (x, r, w, v, A⁺, A⁻ and both squared gaps), for checking a single result by hand.

**Meaning in this app:** alternatives are students. "Benefit" means *a higher value is more urgent*. A high Cᵢ means
the student looks like the most urgent possible profile and unlike the safest one.

**One student on their own** (`pipeline.assess_one`): TOPSIS needs a group to compare against, so the new student is
added to the 20,000 reference students and the method runs normally on all of them. One extra student barely moves
the norms or the ideals, so the result reads as "where this student stands in the population". This is the textbook
method with no special cases.

### 5.4 Weights (`spk/weights.py`, `web/state.py`)

| Profile | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | Source |
|---|---|---|---|---|---|---|---|---|---|
| **Sama rata** (default) | .125 | .125 | .125 | .125 | .125 | .125 | .125 | .125 | team notebook; no expert input yet |
| Penilaian pakar | from `data/weights/expert_ratings.csv` |  |  |  |  |  |  |  | mean 1–5 rating per criterion ÷ sum |
| Berdasarkan data | .082 | .015 | .299 | .081 | .033 | .139 | .087 | .263 | ∝ \|Spearman ρ\| with measured anxiety |
| Atur sendiri | any ≥ 0, rescaled |  |  |  |  |  |  |  | for trying scenarios |

The data-based profile is fitted on **one half** of the held-out students (2,000) and evaluated on the **other half**
(2,000), so it is never scored on the data it was fitted to. The expert profile appears once the ratings file
exists; the template is `data/weights/expert_ratings_TEMPLATE.csv`.

### 5.5 Decision rules (`spk/recommend.py`)

Applied after TOPSIS, per student:
1. **Konseling** if Cᵢ ≥ the 80th percentile of Cᵢ in the group (the top 20%, as in the notebook).
2. Otherwise, check the actionable areas against the group's quartiles:
   - **Olahraga:** exercise days < Q1;
   - **Belajar:** study hours > Q3, or report grade < Q1;
   - **Tidur:** sleep hours < Q1.
3. If more than one area applies, pick the **dominant** one: the area where the student is furthest into the bad
   tail. Severity is (Q1 − x)/(Q1 − group min) for a "< Q1" test and (x − Q3)/(group max − Q3) for a "> Q3" test,
   giving 0–1. The other areas are reported as "area lain" (other areas).
4. **Chill/Healing** if no area applies.
5. **Safety referral:** if predicted anxiety ≥ the fixed referral threshold (4.53), the final recommendation is
   **"Konseling + rujukan profesional"** whatever the label.

Example of why "dominant" matters (from the tests). A student exercises 2 days (Q1 = 3.5, min 0 → severity 0.43) and
sleeps 5 h (Q1 = 6.5, min 4 → severity 0.60). The old first-match order would say Olahraga. The new rule says
**Tidur**, the worse problem, and lists Olahraga as an other area.

### 5.6 Sensitivity analysis (`spk/sensitivity.py`)

For each criterion c and each change d ∈ {−20%, −10%, +10%, +20%}:
- set w′_c = w_c × (1 + d) and rescale all weights to sum to 1;
- rerun the full TOPSIS and rules on the same group. Quartiles stay fixed; the Konseling cut is recomputed because
  it is defined as the top 20%.

That gives 32 scenarios:
- **For one student:** label, Cᵢ and rank per scenario.
- **For a group:** the Spearman correlation with the original ranking, the share of labels unchanged, and the share
  of Konseling students kept.

Sensitivity is not shown in the counselor's interface; it is a check on the method. Its results are reported in this
document (sections 6 and 7) and can be rerun with `spk.sensitivity.group(result)`.

### 5.7 Data mining 2: validation (`spk/validation.py`)

Run on held-out students only:
- **Ranking agreement:** the Spearman ρ between Cᵢ and measured anxiety, and the **top-20% hit rate** (of the 20% most
  anxious students by measurement, how many TOPSIS also puts in its top 20%).
- **Direction check:** for each criterion, does its correlation with measured anxiety have the sign its type assumes?
  The verdict is "sesuai" (consistent), "berlawanan" (opposite), or "lemah" (|ρ| < 0.10, no clear relationship).

Current results (test half, 2,000 students):

| Weights | Spearman ρ | Top-20% hit |
|---|---|---|
| Sama rata | 0.707 | 61.0% |
| Berdasarkan data | 0.737 | 59.0% |

For comparison, the RF prediction on its own reaches ρ ≈ 0.76. TOPSIS is deliberately not only about the predicted
anxiety: it also weighs the factors the school can act on, so it does not need to match that number.

Direction check: C1, C3, C4, C5, C6, C7 and C8 are consistent with their types. **C2 (grades, cost) is "lemah"**:
ρ = +0.05, so in this data low grades do not go with higher anxiety. The type is kept because the Belajar
intervention depends on it, and this is reported as a limitation (section 10).

### 5.8 Plain-language layer (`spk/explain.py`)
This layer translates a ranking result; it never changes it.
- **Priority level:**
  - Tinggi if the score is in the top X% of the group (default 20%);
  - Sedang for the next Y% (default 30%);
  - Rendah for the rest.

  The Tinggi cut is the same quantile as the Konseling rule (`recommend.thresholds(share=…)`), so a Tinggi student
  is always the one suggested for Konseling.
- **Score:** 100 × Cᵢ, one decimal.
- **Main factors.** For each criterion j, compute its share of the student's distance from the safest profile:
  (vⱼ − A⁻ⱼ)² / Σₖ(vₖ − A⁻ₖ)². The criteria are ordered by that share. Only criteria where the student is on the worse
  side of the group median are named, so a phrase like "Jam belajar tinggi" is never used for ordinary study hours.
  A student with no such criterion gets "–" in the list and "Tidak ada faktor yang menonjol" in the drawer.
- **Actions:** referral first if it applies, then the label's action, then the other areas, each with a one-line
  reason ("Jam tidurnya termasuk seperempat terendah di kelompok ini").
- **Per-factor breakdown** (`criteria_profile`): for each criterion, the value, the group median, whether it is worse
  than the median, and a position. Position is the share of the other students who are better off on that criterion:
  a lower value for a "makin tinggi" criterion, a higher value for a "makin rendah" one.

### 5.9 Web layer (`web/`)
- **`state.py`** loads everything once at startup: the model, reference data, demo class, predictions for all
  reference students, data-based weights and the validation results.
  - Rankings are cached per (data set, weights, Tinggi share).
  - Uploads are held in memory only, at most 10.
- **`app.py`** is a small JSON API plus two pages:

  | Route | Purpose |
  |---|---|
  | `GET /` | The page shell (`static/index.html`) |
  | `GET /api/meta` | Sources, weight profiles, form fields, defaults |
  | `GET /api/kelas` | The ranked list with level, score, main factor and short action, plus the summary counts |
  | `GET /api/siswa/{id}` | The drawer content: level, score, rank, main factors, actions, per-factor breakdown, class comparison |
  | `POST /api/cek` | Single-student analysis; inputs validated with readable errors |
  | `POST /api/unggah` | Upload a class |
  | `GET /ekspor.csv` | Flagged students |
  | `GET /cara-perhitungan` | The method page |

  Settings travel as query parameters (`src`, `bobot`, `w_C1..w_C8`, `tinggi`, `sedang`).
- **`static/app.js`** (plain JavaScript, no framework or build step) renders the list and the drawer. It keeps search,
  filter and sort in memory so they survive the drawer, and stores settings in `localStorage`. It handles the
  keyboard: `/`, Enter, ↑/↓, Esc.
- **`static/style.css`:** one typeface (the system UI font), a light neutral palette and colour only for priority.
  There are no gradients, shadows-as-decoration, icons or emoji. Brand colours can be added later through the CSS
  variables at the top.

## 6. A full example: the demo class

The example class with equal weights. The list shows rank, level, score, main factor and short action; the technical
columns below (Cᵢ, D⁺, D⁻, label) come from the same calculation and are shown here for checking:

| # | ID | Cᵢ | D⁺ | D⁻ | Predicted anxiety | Label | Other areas | Final |
|---|---|---|---|---|---|---|---|---|
| 1 | DUMMY-04 | 0.8712 | 0.0188 | 0.1271 | 5.89 | Konseling | Tidur, Belajar | **Konseling + rujukan** |
| 2 | DUMMY-08 | 0.7094 | 0.0417 | 0.1018 | 4.63 | Konseling | Tidur, Belajar | **Konseling + rujukan** |
| 3 | DUMMY-09 | 0.6007 | 0.0552 | 0.0830 | 3.45 | Konseling | Tidur, Olahraga | Konseling |
| 4 | DUMMY-11 | 0.5776 | 0.0572 | 0.0783 | 3.40 | Chill/Healing | – | Chill/Healing |
| 5 | DUMMY-03 | 0.4992 | 0.0790 | 0.0788 | 2.93 | Belajar | – | Belajar |
| 6 | DUMMY-02 | 0.4866 | 0.0736 | 0.0698 | 4.03 | Belajar | – | Belajar |
| 7 | DUMMY-10 | 0.4830 | 0.0761 | 0.0711 | 3.56 | Chill/Healing | – | Chill/Healing |
| 8 | DUMMY-12 | 0.4190 | 0.0894 | 0.0645 | 2.45 | Olahraga | Belajar | Olahraga |
| 9 | DUMMY-07 | 0.3766 | 0.0882 | 0.0533 | 2.36 | Chill/Healing | – | Chill/Healing |
| 10 | DUMMY-06 | 0.3756 | 0.1027 | 0.0618 | 1.68 | Belajar | Olahraga | Belajar |
| 11 | DUMMY-05 | 0.2821 | 0.1106 | 0.0435 | 0.74 | Chill/Healing | – | Chill/Healing |
| 12 | DUMMY-01 | 0.2101 | 0.1202 | 0.0320 | 1.13 | Chill/Healing | – | Chill/Healing |

With the default cut-offs the list shows **Tinggi** for DUMMY-04, 08 and 09 (the same three as Konseling), **Sedang**
for DUMMY-11, 03 and 02, and **Rendah** for the other six. The summary line reads "12 siswa · 3 perlu konseling ·
2 disarankan rujukan", and the export holds 3 students.

Thresholds for this class:
- Konseling cut Cᵢ ≥ 0.596;
- exercise Q1 3.07 days; study Q3 6.04 h; grade Q1 69.06; sleep Q1 5.39 h;
- referral at a predicted anxiety ≥ 4.53.

Things to notice:
- **Near-ties.** DUMMY-02 and DUMMY-10 differ by 0.0036, and DUMMY-07 and DUMMY-06 by 0.0010. Their order is real but
  fragile; the sensitivity analysis (`spk/sensitivity.py`) quantifies it.
- **Rank and referral are separate.** DUMMY-02 has a higher predicted anxiety (4.03) than DUMMY-09 (3.45) but ranks
  lower, because its other criteria are milder. Neither reaches the referral threshold; DUMMY-04 and DUMMY-08 do.
- **DUMMY-11 is 4th but gets Chill/Healing.** It is just below the Konseling cut, and none of its actionable areas
  is in a bad tail. Its priority comes from criteria with no specific programme (here mainly burnout). The drawer
  shows that as its main factor, and the suggestion is *Cukup dipantau*.
- **Robust.** Across all 32 weight scenarios, every label in the class stays the same, and the ranking keeps a
  Spearman correlation ≥ 0.97 with the original.

**DUMMY-04 in detail.** In the drawer: *Prioritas tinggi*, skor 87,1, peringkat 1 dari 12; main factors kelelahan
6,1 (median 1,8), tekanan keuangan 9,6 (median 5,2), perkiraan kecemasan 5,9 (median 3,2); actions: rujukan psikolog,
konseling, pola tidur, waktu belajar. Behind it:
- D⁺ = √3.53e-4 = 0.0188 and D⁻ = √1.62e-2 = 0.1271, so Cᵢ = 0.1271 / (0.0188 + 0.1271) = **0.8712**, rank 1 of 12.
- It is the most urgent student in the class on sleep (3.67 h, the class minimum, Tidur severity 1.00). It also
  studies more than Q3 (6.55 h, Belajar severity 0.26).
- Because Cᵢ ≥ 0.596 the label is **Konseling**, with Tidur and Belajar as other areas.
- Predicted anxiety 5.89 ≥ 4.53, so the final recommendation is **Konseling + rujukan profesional**.

---

## 7. Results on the 20,000-student reference data

With equal weights, ranking all 20,000 together:
- **Konseling cut:** Cᵢ ≥ 0.455.
- **Final recommendations:**

  | Final recommendation | Students |
  |---|---|
  | Chill/Healing | 5,455 |
  | Belajar | 5,048 |
  | Olahraga | 2,873 |
  | Tidur | 2,557 |
  | Konseling | 2,067 |
  | Konseling + rujukan profesional | 2,000 (exactly the top 10% of predicted anxiety, by construction) |

- **Robustness over all 32 weight scenarios:** rank correlation with the original ≥ 0.994, at least 98.1% of labels
  unchanged, and at least 95.3% of Konseling students still in Konseling.

---

## 8. What changed from the old app, and why

The old app was Kelompok 1's SMART app, ported to TOPSIS. It was replaced, not patched. Kept: the domain (criteria,
interventions, questionnaire) and the notebook's model parameters. Re-derived: everything else.

| Area | Old app | New app | Why |
|---|---|---|---|
| Interface | Streamlit, 4 pages + tabs, bilingual ID/EN, method explained on every page | One screen: ranked list + side drawer (student detail, check one student, settings), JSON API, plain JavaScript, Indonesian, unbranded; method only on *Cara perhitungan* | The counselor's workflow is "who first, what to do"; no tab switching, no page reloads, no jargon on the main screen |
| TOPSIS normalisation | Fixed "reference population": stored norms, min/max; each student's values clipped to the reference range | Classic TOPSIS on the group being ranked; one student is added to the reference group | Matches the textbook, the notebook and a hand calculation exactly; no clipping distortion; no stored tables to keep in sync |
| Ideal solutions | Computed from stored reference min/max | Max/min of V in the group | Same reason |
| Konseling cut | Precomputed 80th percentile of the reference population (plus 32 stored scenario cuts) | Top 20% of Cᵢ in the group being ranked (adjustable as the Tinggi share) | The notebook defines Konseling as the group's top 20%. A class of 12 always gets about 2–3 Konseling students. This is a deliberate change: the cut is relative to the class |
| Label rule | First match in a fixed order (Olahraga → Belajar → Tidur) | The most severe area wins; the others are listed | The notebook's comment says "dominant weak criterion" but its code took the first match |
| Referral | RF percentile vs. stored quantiles ≥ 90 | Prediction ≥ a fixed threshold (P90 of reference predictions), saved in the model card | Same meaning; now an explicit, visible number that does not depend on the group size |
| Weights | Profiles A (equal), B (team judgement), C (entropy) | Equal (default), expert ratings file, data-based (\|ρ\|, validated on separate students), manual | B had no owner and no source; entropy put 0.506 on burnout. The notebooks only ever used equal weights |
| Sensitivity | Closed-form reweighting formula + precomputed thresholds | Full TOPSIS + rules rerun per scenario | Simpler, no shortcut maths to verify |
| Edge cases | Not defined | All-zero column, identical students, ties, missing values, bad weights: each has defined behaviour and a test | Correctness |
| Data access | Loading spread over several modules; the questionnaire matched by fuzzy header scoring; missing values imputed with medians | One `StudentRepository` interface; explicit mapping rules; invalid rows dropped and reported | Real data can be plugged in without touching TOPSIS; behaviour is predictable and visible |
| Model training | 10k sample, 8k train / 2k test | All 20k: 16k train / 4k held out, held-out IDs saved | Validation always uses unseen students |
| Validation of the decision | None | Spearman ρ and top-20% hit rate per weight profile; criteria direction check | Gives data mining a second, measurable role |
| Plain language | Cᵢ, D⁺/D⁻, label names | Priority level (configurable cut-offs), 0–100 score, main factors in words with the class median, suggested actions | Readable without knowing TOPSIS; factors only named when they are really worse than the median |
| Tests | 47 | 58, including a full hand-calculated TOPSIS example, rule tests, the plain-language layer, data/questionnaire tests and API tests | |

**Not carried over** (can be added back if needed):
- the English UI;
- the gender fairness tab;
- the comparison of 7 retraining strategies for real data (out of scope until real data exists; `train_model.py`
  retrains on whatever reference data is configured);
- the Kaggle exploration charts on the analysis page.

---

## 9. What is in the archive

Nothing was deleted.

- **Git tag `backup/pre-rebuild`** (local) points at commit `f90978b`, the last state with the old app in `app/`.
  Restore with `git checkout backup/pre-rebuild`.
- **`_archive/legacy/app-v1/`** (local, git-ignored) holds the old app exactly as it was:
  - `streamlit_app.py`, `ui.py`, `app_pages/`, `spk/` (old TOPSIS, data, questionnaire, retrain modules);
  - `tests/`, `scripts/`, `content/`, `models/` (old model + metadata);
  - `data/dataset.csv` (the original 20-column Kaggle sample), `data/sample_gform.csv`;
  - the two `.streamlit` configs and `.python-version`.
- The virtual environment moved from `app/.venv` to `.venv` at the root (paths rewritten) instead of being
  reinstalled.
- Earlier archive content (Kelompok 1's repo, their old git history, the old UTS version, the SMART user manual,
  study material) is unchanged in `_archive/legacy/` and `_archive/local/`.

**Note on the coursework builders:** the scripts in `deliverables/build/` that regenerate the UTS report and
spreadsheet (`uts_data.py`, `build_uts_xlsx.py`) import the old app, so they no longer run against the new code. The
finished documents in `deliverables/` are unchanged. To rebuild them, check out the backup tag.

---

## 10. Limitations and open decisions

- **Synthetic data.** All numbers above come from Kaggle synthetic data on university students (ages 17–29), not SMA
  students. The model and every threshold must be retrained and recomputed on the questionnaire data.
- **C3 overlaps other criteria.** The RF prediction is computed from features that also appear as criteria (sleep,
  exercise, study, money, family, burnout). Those factors therefore count partly twice. This follows the team's
  notebook and is a known trade-off: C3 also carries stress and exam pressure, which are not criteria themselves.
- **Grades (C2).** The data shows no clear link to anxiety. The cost type is kept because the Belajar intervention
  depends on it.
- **The Konseling cut is relative to the group.** In a calm class, the top 20% are still sent to Konseling. The
  referral threshold is absolute, so truly high-risk students are flagged in any class.
- **Weights.** Equal weights are a neutral placeholder. The expert-ratings file is the intended replacement, after
  consulting BK teachers and a psychologist.
- **Uploads live in memory.** They disappear when the server restarts, which is intended for privacy.

---

## 11. File map

```
SPKDM/
├── spk/                         core package (no web code)
│   ├── criteria.py              features + criteria definitions
│   ├── explain.py               priority level, score, main factors, action wording
│   ├── topsis.py                TOPSIS method
│   ├── weights.py               weight sources
│   ├── recommend.py             decision rules + referral
│   ├── pipeline.py              table → prediction → TOPSIS → rules
│   ├── sensitivity.py           weight perturbation
│   ├── validation.py            ranking agreement, direction check
│   ├── model.py                 Random Forest
│   └── data/
│       ├── schema.py            student-table format + validation
│       ├── repository.py        StudentRepository + implementations
│       ├── questionnaire.py     Google Form export → student table
│       └── questionnaire_mapping.json
├── web/                         Starlette app: app.py (JSON API), state.py, static/ (index.html, app.js, style.css), templates/method.html
├── scripts/                     train_model.py, make_demo_class.py
├── data/
│   ├── synthetic/               students_synthetic.csv (20,000, synthetic)
│   ├── demo/                    demo_class_DUMMY.csv (12, DUMMY)
│   ├── questionnaire/           sample_export_SYNTHETIC.csv; private/ for real exports (git-ignored)
│   └── weights/                 expert_ratings_TEMPLATE.csv
├── models/                      rf_anxiety.joblib, model_card.json
├── tests/                       58 tests
├── docs/                        this file, hand-calculation.md, questionnaire-format.md
├── code/                        team notebooks, weeks 5–8
├── deliverables/                coursework documents (unchanged)
└── README.md                    setup, run, switch to real data
```

---

## 12. Questions and answers (for the presentation)

Answers to questions that came up while preparing the presentation, in plain terms first and with details after.

### How many alternatives are there? Are they the *Saran*?

No. In TOPSIS the alternatives are the **students** being ranked: 12 in the example class, 20,000 in the synthetic
reference data, and as many as are in an uploaded file. TOPSIS compares each student with the others on C1–C8 and
ranks them, which answers "who should be seen first". Our Week 5–8 notebooks do the same.

The *Saran* are five kinds of intervention plus a referral. They are chosen by rules *after* TOPSIS has ranked the
students:

| Label | Suggestion in the app | When |
|---|---|---|
| Konseling | Jadwalkan konseling individual | Top 20% of the group (= priority Tinggi) |
| Olahraga | Ajak ikut kegiatan fisik terjadwal | Exercise days in the group's lowest quarter |
| Belajar | Dampingi pengaturan waktu belajar | Study hours in the highest quarter, or grade in the lowest quarter |
| Tidur | Bicarakan pola tidur | Sleep hours in the lowest quarter |
| Chill/Healing | Cukup dipantau | None of the above |
| + Rujukan | Pertimbangkan rujukan ke psikolog | Predicted anxiety in the top 10%, whatever the rank |

When several areas apply, the most severe becomes the main suggestion and the others follow. This differs from
Kelompok 1's SMART project, which used the five interventions as its alternatives. A suggested way to say it:

> "Dalam TOPSIS kami, alternatifnya adalah **siswa** (12 di kelas contoh). Hasil TOPSIS, yaitu peringkat, menentukan
> siapa ditangani lebih dulu. Lima bentuk penanganan (Konseling, Olahraga, Belajar, Tidur, Chill/Healing) adalah
> **alternatif tindakan** yang dipilih dengan aturan setelah peringkat diketahui."

### What does data mining do, in short?

Two jobs:
1. **Predict** each student's anxiety (0–10) from 11 questionnaire answers with a Random Forest. The prediction
   becomes criterion **C3** and drives the referral rule (top 10% → psychologist).
2. **Check** the decision. On students the model never saw, the ranking agrees with measured anxiety at
   ρ = 0.71 (Spearman), and 61% of the most anxious students land in the top 20% of the ranking.

Accuracy on 4,000 unseen students: the prediction is off by about 0.77 points on average (MAE). Always guessing the
average would be off by 1.22. R² is 0.60. The model relies most on stress (0.45) and burnout (0.31).

> "Data mining (Random Forest) memperkirakan tingkat kecemasan siswa dari jawaban kuesioner, hasilnya menjadi salah
> satu kriteria TOPSIS (C3) dan dasar aturan rujukan, lalu dipakai lagi untuk menguji apakah peringkat TOPSIS sejalan
> dengan kecemasan yang terukur."

### Isn't anxiety already in the data? Why predict it?

Yes. The Kaggle data has a measured `anxiety_score`, and our questionnaire has five GAD-7-style items that measure
it. The measured score is used as the **training target** and as the **yardstick for validation**. The decision uses
the prediction because:
1. **Routine screening can then skip symptom questions.** The anxiety items only need answering once, by a consented
   sample, to train the model. After that a school can screen with lifestyle and pressure questions alone, without
   asking minors clinical symptom questions every time. This ties to the ethics/permission problem in the logbook
   (24/09).
2. **It still works when the symptom items are skipped** or left blank.
3. **It follows the team's notebooks** (RF prediction as C3).

The weak spot: when a student *has* answered the anxiety items, the measured score is more direct. The prediction
is off by about 0.77 points and leans on stress and burnout, which are self-reported too. If asked:

> "Skor terukur dipakai untuk melatih dan menguji model. Untuk skrining rutin, kami memakai prediksi supaya sekolah
> tidak perlu menanyakan gejala kecemasan secara langsung kepada siswa setiap kali; butir gejala cukup diisi sekali
> oleh sampel yang sudah memberi izin."

An alternative design, not implemented: use the measured score as C3 when available and the prediction only when it
is missing. That makes data mining matter less in the decision.

### How does the model learn from the synthetic data?

Simply put, the model is shown 16,000 example students: their answers and their actual anxiety. It builds 200
decision trees, each a chain of yes/no questions ("Is stress above 5? Is burnout above 3?") that sorts students into
groups with similar anxiety. Each tree learns from a different random sample. To predict a new student, all 200 trees
guess and the model takes the average. Tested on 4,000 students it never saw, its guesses are off by about 0.8
points on a 0–10 scale.

> "Model mempelajari pola dari 16.000 contoh siswa: jawaban apa yang biasanya muncul bersama kecemasan tinggi. Setelah
> belajar, model bisa memperkirakan tingkat kecemasan siswa baru hanya dari jawaban kuesionernya, dengan selisih
> rata-rata sekitar 0,8 dari skala 10."

Step by step (`scripts/train_model.py`, `spk/model.py`):
1. **Load** `data/synthetic/students_synthetic.csv`: 20,000 students with 11 answers each and a measured anxiety
   score. Columns that would leak the answer (mental health index, depression score, risk level, dropout risk) were
   already removed.
2. **Encode:** gender becomes 0/1/2; everything else is already numeric.
3. **Split:** 16,000 to learn from, 4,000 held out (random seed 42). The held-out IDs are saved so every later check
   uses unseen students.
4. **Build 200 trees.** Each tree gets a bootstrap sample (drawn with replacement). At each split it tries a random 3
   of the 11 answers and picks the yes/no question that makes the groups most uniform in anxiety. It stops at depth
   10, never making a group smaller than 2 students. Each final group (leaf) stores its students' average anxiety.
   These settings come from the notebook.
5. **Predict by averaging** the 200 trees' answers, clipped to 0–10. The trees differ because of the randomness, so
   averaging cancels out their individual mistakes.
6. **Evaluate:**
   - 5-fold cross-validation on the 16,000 gives MAE 0.77 ± 0.005, so the result is stable;
   - on the 4,000 held-out students, MAE is 0.77 and R² 0.60;
   - the always-the-average baseline has MAE 1.22.
7. **Save** the trees (`models/rf_anxiety.joblib`) and the model card (`models/model_card.json`). The card records
   the metrics, settings, held-out IDs and the referral threshold: the 90th percentile of predictions over all
   20,000 students, 4.53.

With real questionnaire data the same steps run on that file (see `docs/questionnaire-format.md`). Because this data
is synthetic, the model is largely rediscovering the rules that generated it, which is why stress and burnout
dominate. Real SMA data may give different importances.

### Given a student's answers, how is C3 calculated?

C3 is not calculated *from* C1–C8. The app takes **11 answers**:

```
11 answers ──┬──► 7 of them go straight in as C1, C2, C4, C5, C6, C7, C8
             └──► all 11 go into the model ──► predicted anxiety = C3
```

The model also uses four answers that are not criteria themselves: age, gender, exam pressure and stress level.
Stress is the one it relies on most.

Worked example, traced through the saved model, **DUMMY-04**:
- **Tree #1 asks its questions in order:**
  1. stress 8.46 > 4.31;
  2. exam pressure 6.77 > 6.71;
  3. family expectation 6.84 ≤ 7.22;
  4. stress > 5.72;
  5. financial stress 9.59 > 3.53;
  6. burnout 6.14 > 4.98;
  7. three more questions about stress and burnout;
  8. sleep 3.67 ≤ 4.05.

  It ends in a group of **5 training students** with similar answers, whose average anxiety was **4.29**. That is
  tree #1's guess.
- **All 200 trees answer differently,** because each learned from a different sample: 4.29, 7.04, 6.71, 6.87,
  5.88, … The lowest is 3.48 and the highest 8.31.
- **The average of the 200 guesses is 5.895**, shown as 5,9. That is DUMMY-04's C3.

> "Setiap pohon mencari siswa-siswa dalam data latih yang jawabannya paling mirip, lalu mengambil rata-rata
> kecemasan mereka. Model merata-ratakan tebakan dari 200 pohon itu. Hasilnya adalah C3."

### How is stress level obtained from the questionnaire?

There is no direct "how stressed are you?" question. Stress level is **built from four workload questions**, each
scored 0–1, averaged and scaled to 0–10 (`derive()` in `spk/data/questionnaire.py`):

| Question | Options → score |
|---|---|
| Too many school tasks at the same time | Tidak pernah · Jarang · Kadang-kadang · Sering · Sangat sering → 0 · 0.25 · 0.5 · 0.75 · 1 |
| Study time is not enough | Tidak pernah · Jarang · Kadang-kadang · Sering → 0 · 0.33 · 0.67 · 1 |
| Tasks submitted late | Tidak pernah · 1 · 2-3 · 4-5 → 0 · 0.33 · 0.67 · 1 |
| Studying late into the night | Tidak pernah · 1 kali · 2-3 kali · 4-5 kali → 0 · 0.33 · 0.67 · 1 |

**Stress level = 10 × the average of the four scores.** For example, the first respondent in the synthetic export
answered "Sering" (0.75), "Jarang" (0.33), "Tidak pernah" (0) and "1 kali" (0.33). The average is 0.35, so the stress
level is 3.5.

**Caveat:** in the Kaggle training data, stress level is a student's *own* 0–10 rating of how stressed they feel.
Ours is a *workload* proxy. Stress carries the most weight in the model (0.45 importance), so this mismatch has the
biggest effect on C3. Two fixes:
- add one direct item to the form, e.g. "Secara umum, seberapa stres Anda dalam sebulan terakhir? (0–10)";
- retrain the model on the real questionnaire data, so it learns what our proxy means. This is already planned.

Whether these four items are an acceptable stand-in for stress, or a short validated stress scale should be added,
is a question for the psychology consultation.

