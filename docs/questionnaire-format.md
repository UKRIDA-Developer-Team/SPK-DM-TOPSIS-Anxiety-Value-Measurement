# Data formats: student table, questionnaire export, expert weights

The app accepts real data in three ways:

1. **Student table** (CSV/Excel), already in the app's format. This is the simplest.
2. **Google Form export** of the team's questionnaire. It is converted automatically.
3. **Expert weight ratings** (CSV), for offline weight studies.

All student data goes through `spk/data/schema.py`. TOPSIS and the model only ever see the student table.

---

## 1. Student table

One row per student. Column names must match exactly; column order does not matter.

| Column | Required | Meaning | Unit / values | Accepted range |
|---|---|---|---|---|
| `student_id` | no | Unique ID. Created as S0001, S0002, … if missing | text | unique |
| `age` | yes | Age | years | 12–30 |
| `gender` | yes | Gender | `Male`, `Female`, `Other` (also `Laki-laki`, `Perempuan`, `L`, `P`) | |
| `study_hours_per_day` | yes | Study hours outside school per day | hours | 0–14 |
| `exam_pressure` | yes | Pressure from exams | scale 1–10 | 1–10 |
| `academic_performance` | yes | Average report grade | 0–100 | 0–100 |
| `stress_level` | yes | General stress | scale 0–10 | 0–10 |
| `sleep_hours` | yes | Sleep per night | hours | 3–12 |
| `physical_activity` | yes | Exercise days per week | days | 0–7 |
| `financial_stress` | yes | Financial pressure | scale 0–10 | 0–10 |
| `family_expectation` | yes | Pressure from family expectations | scale 0–10 | 0–10 |
| `burnout_score` | yes | Exhaustion / burnout | scale 0–10 | 0–10 |
| `anxiety_score` | no | **Measured** anxiety | scale 0–10 | 0–10 |

Notes on how the table is used:
- `anxiety_score` is used only to **train** the Random Forest and to **validate** the ranking. It is never a TOPSIS
  criterion. Criterion C3 is the model's *prediction*, so a student can be screened without a measured score.
- A row with a missing or out-of-range value is **dropped and reported** on the page. It is never filled with a guess,
  because a guessed value would silently change that student's rank.
- Example files: `data/demo/demo_class_DUMMY.csv` and `data/synthetic/students_synthetic.csv`.

---

## 2. Google Form export

Import the CSV or Excel export straight from Google Forms. The browser runs the converter in `spk/data/questionnaire.py`.

1. **Finds the columns** using `spk/data/questionnaire_mapping.json`. Each item has one or more "contains" rules,
   matched case-insensitively against the column headers. If a question's wording changes, edit `contains` in that
   file, not the code.
2. **Parses each answer** into a number (table below).
3. **Derives the 11 features** on the same scales as the synthetic data.
4. **Removes duplicate submissions** (identical answers) and **drops everything else**. Names, e-mails, school,
   info source and every other column never leave the converter. Rows get anonymous IDs R0001, R0002, …

A synthetic example export is at `data/questionnaire/sample_export_SYNTHETIC.csv`. It has the same columns as the real
form, filled with generated answers.

### Answer scales

| Scale | Options, coded 1 → n |
|---|---|
| freq5 | Tidak pernah · Jarang · Kadang-kadang · Sering · Sangat sering |
| agree5 | Sangat tidak setuju · Tidak setuju · Netral · Setuju · Sangat setuju |
| psych5 | Tidak pernah · Pernah · Kadang-kadang · Sering · Sangat sering |
| jajan5 | Tidak pernah · Pernah · Netral · Sering · Sangat sering |
| late_night4 | Tidak pernah · 1 kali · 2-3 kali · 4 kali atau lebih |
| insufficient4 | Tidak pernah · Jarang · Kadang-kadang · Sering |
| late_tasks4 | Tidak pernah · 1 · 2-3 · 4 tugas atau lebih |

On every scale, `unit(code) = (code − 1) / (n − 1)` maps an answer to the range 0–1.
For the two four-level count scales, the top band includes older `4-5` and `>5` options.

### From questions to features

| Feature | Question(s) in the form | Conversion |
|---|---|---|
| `age` | Tanggal lahir and Timestamp | completed calendar years on the submission date |
| `gender` | Jenis kelamin | "Laki-laki (Male)" → Male, "Perempuan (Female)" → Female |
| `study_hours_per_day` | Rata-rata jam belajar per hari (1st column with this title) | "3 jam 30 menit" → 3.5; "Dibawah 30 menit" → 0.25 |
| `academic_performance` | Nilai rata-rata rapor terakhir | number 0–100 |
| `exam_pressure` | Tertekan karena ujian, nilai, atau tuntutan akademik (freq5) | 1 + (code − 1) × 9/4 → 1–10 |
| `stress_level` | Terlalu banyak tugas (freq5); waktu belajar tidak cukup (insufficient4); tugas terlambat (late_tasks4); belajar sampai larut malam (late_night4) | 10 × mean of the four unit scores |
| `sleep_hours` | Rata-rata jam tidur setiap malam | hours |
| `physical_activity` | Berapa hari melakukan aktivitas fisik dalam seminggu | 0 hari → 0, 1-2 → 1.5, 3-4 → 3.5, 5-6 → 5.5, 7 → 7 |
| `financial_stress` | Uang saku yang cukup (jajan5) | 10 × (5 − code) / 4. Reversed: more often enough money = less stress |
| `family_expectation` | Takut mengecewakan orang tua; keluarga menuntut nilai tinggi (freq5) | 10 × mean of the two unit scores |
| `burnout_score` | Sulit membagi waktu; kelelahan karena banyak kegiatan; kehilangan minat dan motivasi (agree5) | 10 × mean of the three unit scores |
| `anxiety_score` (measured) | 5 psychological items (psych5): nervous/anxious, hard to control worry, *able to concentrate* (reversed), distracted by personal problems, hard to finish tasks | Σ(code − 1), concentration item as (5 − code), gives 0–20; divided by 2 → 0–10 |

The five psychological items follow the GAD-7 screening approach (Spitzer et al., 2006). They only produce the
measured score; they are never model inputs. The questionnaire's other items (social media, peers, food, attendance,
organisations, …) are not used by the current model. They stay in the raw export only.

### When something does not match

- A required question cannot be found → the upload is rejected with the missing item names (e.g. `gender`).
- An answer cannot be parsed (e.g. a typo in an option) → that value becomes empty, and the row is dropped and
  listed in the report.
- Year-first Excel dates and day-first form dates can appear in the same column. A blank timestamp uses the current
  date. An unreadable timestamp supplied in the export leaves the age invalid.
- Questions that appear twice under the same title (study hours, task deadlines) are told apart by their position
  (`occurrence` in the mapping file).

### Evaluating a private export locally

```bash
mkdir -p data/questionnaire/private          # git-ignored: real answers never enter the repository
cp ~/Downloads/export.csv data/questionnaire/private/
export SPK_REFERENCE_KIND=questionnaire
export SPK_REFERENCE_PATH=data/questionnaire/private/export.csv
.venv/bin/python scripts/evaluate_model.py "$SPK_REFERENCE_PATH"
.venv/bin/python scripts/train_model.py --stage real --dry-run
```

These commands require responses with a questionnaire-derived target score or a labeled student table. For a
student table, use `SPK_REFERENCE_KIND=table`. The hosted app uses the public synthetic model and reference data.

---

## 3. Expert weight ratings

BK teachers or a psychologist rate how important each criterion is for deciding who needs help first:

| Column | Meaning |
|---|---|
| `rater` | Name or code of the rater (optional, ignored in the calculation) |
| `C1` … `C8` | Importance of the criterion: 1 = not important … 5 = very important. An empty cell = not rated |

```
rater,C1,C2,C3,C4,C5,C6,C7,C8
guru-bk-1,3,2,5,4,3,3,3,5
psikolog-1,2,2,5,4,3,3,4,5
```

The weight is calculated as w_j = mean rating of criterion j ÷ sum of all means. Use
`data/weights/expert_ratings_TEMPLATE.csv` with `spk.weights.expert_ratings()` for offline analysis. Enter the resulting
weights under **Atur sendiri** in the class settings.

Criteria codes: C1 study hours · C2 report grade · C3 predicted anxiety · C4 sleep hours · C5 exercise days ·
C6 financial stress · C7 family expectation · C8 burnout.
