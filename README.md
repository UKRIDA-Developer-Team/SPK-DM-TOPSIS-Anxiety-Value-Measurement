# Prioritas Penanganan Kecemasan Siswa

A screening tool for school counsellors (guru BK). It ranks a class by who needs attention first and suggests what to
do for each student. A Random Forest estimates each student's anxiety level from questionnaire answers, TOPSIS turns
that and seven other factors into a priority, and simple rules turn the priority into suggested actions.

It supports a screening decision; it is not a diagnosis. The full explanation of how it works is in
[docs/APP-EXPLAINED.md](docs/APP-EXPLAINED.md).

> The app currently runs on **synthetic data** (Kaggle *Student Mental Health and Burnout*, 20,000 rows) and a
> 12-student **dummy** class drawn from it. Real questionnaire data plugs in without code changes; see below.

## Setup

Requires Python 3.12.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/build_browser.py
```

The checked-in model and synthetic datasets are used to build the browser bundle. The build downloads the pinned
Pyodide runtime and Excel readers into the ignored `web/browser_assets/` directory. To rebuild the code and model
bundle after a local edit, use `scripts/build_browser.py --bundle-only`.

## Run

```bash
.venv/bin/python -m uvicorn web.app:app --port 8000
```

Open http://localhost:8000.

- **Analisis kelas** opens on the example class. Use *Ganti data kelas* to import a file into the active tab.
  The list shows rank, priority level (Tinggi / Sedang / Rendah), score 0–100, main
  factor and suggested action.
  - Search by ID (press `/`), filter by priority or referrals only, and sort by any column.
  - One click downloads the students needing attention as CSV.
- **Click a student** to open a side panel with the priority, the three main factors in plain words, the suggested
  actions, a breakdown of all eight factors (C1–C8: value, class median, position in the class) and a comparison
  with the class. Use ↑/↓ to move between students and Esc to close; the list keeps its
  filters.
- **Skrining satu siswa** scores a single student against the synthetic reference data through five steps on the homepage.
- **Pengaturan** (all optional) holds:
  - the data source: load or upload a class as CSV/Excel, either a student table or a raw Google Form export;
  - the priority cut-offs;
  - the weights;
  - whether to show the score;
  - a link to *Cara perhitungan*, the only page that shows the method, formulas and validation.

## Test

```bash
.venv/bin/python -m pytest
```

The suite covers:
- TOPSIS against a hand calculation ([docs/hand-calculation.md](docs/hand-calculation.md)), plus its edge cases;
- weights;
- the rules and the plain-language layer;
- data loading, questionnaire conversion, and reliability/straight-lining checks;
- the full pipeline, sensitivity/stability, fairness, and retraining strategies;
- the web API and method page.

## Container and hosting

```bash
docker build -t low-cortisol .
docker run --rm --read-only --tmpfs /tmp -p 127.0.0.1:8000:8000 low-cortisol
```

For Podman, use `podman build --format=docker -t low-cortisol .` to keep the image's health check.
The image runs as a non-root user and serves the app on port 8000 by default. Set `PORT` to the port
provided by your host and use `GET /healthz` as the readiness check. Configure HTTPS through the host.
The build context allows the public model, synthetic datasets, application code, and assets.
The Pyodide runtime and fonts are served from the same origin as the site. The first analysis downloads
about 25 MB of public runtime and model assets, which the browser can cache for subsequent visits.

## Student data and local model development

The hosted app serves the checked-in synthetic model and datasets. Student files, screening answers, and results
stay in memory in the active tab. **Akhiri sesi**, a reload, or closing the tab clears the app's session. Downloaded
reports and printouts are managed separately by the user.

**A single class:** upload the file in *Pengaturan*. A student table and a Google Form export are both accepted.

**Real data for local evaluation and training** goes through the same repository interface. Keep private files and
real-data model artifacts out of the public build. For a local evaluation without replacing the checked-in model:

```bash
mkdir -p data/questionnaire/private                     # git-ignored
cp ~/Downloads/export.csv data/questionnaire/private/
export SPK_REFERENCE_KIND=questionnaire                 # or: table, for a file already in the student-table format
export SPK_REFERENCE_PATH=data/questionnaire/private/export.csv
.venv/bin/python scripts/inspect_questionnaire.py "$SPK_REFERENCE_PATH"
.venv/bin/python scripts/train_model.py --stage real --dry-run
.venv/bin/python scripts/evaluate_model.py "$SPK_REFERENCE_PATH"
```

**Weight settings:** use equal, data-driven, or custom weights in the public app. The
[expert-ratings template](data/weights/expert_ratings_TEMPLATE.csv) is available for offline study.

Column formats, answer scales and how each answer becomes a number are in
[docs/questionnaire-format.md](docs/questionnaire-format.md).

## Project layout

| Path | Contents |
|---|---|
| `spk/` | Core logic, no web code. `criteria.py` defines the factors; `topsis.py` is the method; `weights.py`; `recommend.py` holds the rules and referral; `explain.py` the plain-language layer; `pipeline.py`; `sensitivity.py`; `validation.py` (including gender fairness & batch evaluation); `model.py` the Random Forest & algorithm comparison; `retrain.py` 7-strategy real-data transfer; `data/` the repository, schema and questionnaire converter (with Cronbach's alpha & straight-lining diagnostics) |
| `web/` | Starlette pages and synthetic demo API, browser analysis in `analysis.py` and `browser.py`, worker and UI in `site/`, method page in `templates/` |
| `scripts/` | `train_model.py` (`--stage synthetic \| compare \| real`), `inspect_questionnaire.py`, `evaluate_model.py`, `make_demo_class.py` |
| `data/` | `synthetic/` (20,000 synthetic students), `demo/` (dummy class), `questionnaire/` (synthetic sample export; `private/` for real data), `weights/` (expert-ratings template) |
| `models/` | Trained Random Forest + `model_card.json` + `model_comparison.json` |
| `tests/` | pytest suite |
| `docs/` | How the app works, data formats, hand calculation |
| `code/` | The team's Colab notebooks, weeks 5–8 |
| `PPT-Doc_CRISP-DM/`, `deliverables/` | Coursework documents. The UTS build scripts target the previous app version (tag `backup/pre-rebuild`) |

## Team

Kelompok 2: Michael Tandeas (412024021), Yedija Teofilus (412024011), Juanito Dante (412024001),
Kevin Stevanus (412025010).

The topic, dataset and questionnaire are shared with Kelompok 1's SMART project. The questionnaire-to-feature formulas
originate there; they were checked and reimplemented here. The decision method and this application are Kelompok 2's.
