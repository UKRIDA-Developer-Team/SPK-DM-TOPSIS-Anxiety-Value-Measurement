# low-cortisol · Prioritas Penanganan Kecemasan Siswa

low-cortisol helps school counselors (guru BK) decide which students to follow up with first. A Random Forest estimates anxiety from questionnaire answers. TOPSIS combines that estimate with seven other factors to rank students, and the app explains each result and suggests follow-up actions.

The public build uses 20,000 synthetic records and a 12-student demo class. Results support screening decisions. Diagnosis remains the responsibility of a qualified professional. [How the analysis works](docs/APP-EXPLAINED.md)

## Quick start

Install Git and either Docker or Podman. The build needs internet access to download its dependencies.

```bash
git clone --branch browser-only-hosting https://github.com/UKRIDA-Developer-Team/SPK-DM-TOPSIS-Anxiety-Value-Measurement.git
cd SPK-DM-TOPSIS-Anxiety-Value-Measurement
```

### Docker

```bash
docker build -t low-cortisol .
docker run --rm --read-only --tmpfs /tmp -p 127.0.0.1:8000:8000 low-cortisol
```

### Podman

Use the Docker image format to retain the health check.

```bash
podman build --format=docker -t low-cortisol .
podman run --rm --read-only --tmpfs /tmp -p 127.0.0.1:8000:8000 low-cortisol
```

### Open and check the app

Wait for `Application startup complete` in the container logs. Open [http://localhost:8000](http://localhost:8000/) and choose **Coba kelas contoh**. From another terminal, run `curl -fsS http://localhost:8000/healthz` to check readiness. The expected response is `{"ready":true}`. Press Ctrl+C in the terminal running the container to stop it.

If port 8000 is already in use, change the mapping to `-p 127.0.0.1:8001:8000` and open [http://localhost:8001](http://localhost:8001/). The first analysis loads about 25 MB of public runtime and model assets. The browser can cache these assets for later visits.

## Use the app

1. **Analyze a class.** Open **Analisis kelas**, select **Ganti data kelas**, and choose a student table or a supported Google Form export. The browser accepts CSV, XLSX, and XLS files up to 5 MB. Use the [synthetic sample export](data/questionnaire/sample_export_SYNTHETIC.csv) to try an import.
2. **Review and export results.** Search by student ID, filter by priority or referral, and open a student row to see the main factors, class comparison, and suggested actions. **Unduh perlu perhatian (CSV)** downloads high-priority students and those flagged for referral.
3. **Screen one student.** Choose **Skrining satu siswa** from the homepage and answer 17 questions across five steps. Use **Cetak hasil** to print the result.
4. **Adjust the analysis.** In **Pengaturan**, set the priority thresholds, choose equal, data-driven, or custom weights, and control whether scores are shown. **Cara perhitungan** opens the methods and validation page.

[Supported input formats](docs/questionnaire-format.md)

## Student data and sessions

Class files, screening answers, and results are processed in the active browser tab's memory. Choose **Akhiri sesi**, reload, close the tab, or leave the page to end the session. Reimport your file to continue in a new session. The browser can remember display, weight, and threshold preferences. Downloaded CSV files and printed reports remain under your control.

The hosting image packages the checked-in synthetic model and datasets. Keep real student files and locally trained models out of the public deployment.

## Deploy the container

Build the repository's [Dockerfile](Dockerfile) on your container host. The app runs as a non-root user and listens on port `8000` by default. Set `PORT` to the port assigned by your host if it differs. Serve the app at the root of a domain or subdomain, configure HTTPS through the host, and set the readiness probe to `GET /healthz`.

## Develop locally

Use Python 3.12. Run these commands from the repository directory on Linux or macOS.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/build_browser.py
.venv/bin/python -m uvicorn web.app:app --host 127.0.0.1 --port 8000
```

The build script downloads the pinned browser runtime and Excel readers into the ignored `web/browser_assets/` directory. After editing the Python analysis code or updating the synthetic model, rebuild the browser bundle with `.venv/bin/python scripts/build_browser.py --bundle-only`.

Run the tests with `.venv/bin/python -m pytest`. The suite covers the TOPSIS calculation, input formats, the analysis pipeline, browser-model parity, and the web routes. [Hand calculation](docs/hand-calculation.md)

### Evaluate a private questionnaire export

Keep the export under the git-ignored `data/questionnaire/private/` directory. For a questionnaire export with measured anxiety responses, these commands inspect the file, evaluate the published model, and run a local retraining comparison. The dry run preserves the checked-in model.

```bash
export SPK_REFERENCE_KIND=questionnaire
export SPK_REFERENCE_PATH=data/questionnaire/private/export.csv

.venv/bin/python scripts/inspect_questionnaire.py "$SPK_REFERENCE_PATH"
.venv/bin/python scripts/evaluate_model.py "$SPK_REFERENCE_PATH"
.venv/bin/python scripts/train_model.py --stage real --dry-run
```

For an already formatted student table, use `SPK_REFERENCE_KIND=table` and skip the questionnaire inspection command. To apply weights from an offline expert study, calculate them using the [expert-ratings template](data/weights/expert_ratings_TEMPLATE.csv) and enter them under **Atur sendiri**.

### Compare priority rankings locally

```bash
.venv/bin/python scripts/evaluate_priority.py data/questionnaire/private/export.xlsx
```

The evaluator reads the mapped questionnaire columns from the first worksheet. It trains the real-data Random Forest on development folds and compares equal-weight TOPSIS, the published data-based profile, TOPSIS with half the weight on predicted anxiety, and prediction alone. The seeded 80/20 split reserves one fifth of the labeled responses outside this comparison. Output contains aggregate metrics, and model fitting runs in memory.

When you have a single export, check the fixed ranking options on its reserved partition.

```bash
.venv/bin/python scripts/evaluate_priority.py data/questionnaire/private/export.xlsx --reserved
```

This fits the candidate on the development partition and compares it with the current model on responses from the same export. Treat the results as internal evidence. Once the reserved results have been viewed, keep further weight selection on the development partition.

For an independent evaluation when a follow-up export is available, supply it separately.

```bash
.venv/bin/python scripts/evaluate_priority.py data/questionnaire/private/export.xlsx \
  --fresh data/questionnaire/private/follow-up.xlsx
```

This fits the candidate on the original development partition and evaluates the current model and fixed candidate rankings on the follow-up responses. Rows with an exact match on the 11 inputs and target score anywhere in the original workbook are counted and excluded from the follow-up. The study design still needs independently collected responses.

## Repository layout

| Path | Contents |
| --- | --- |
| `spk/` | Input validation, model inference, TOPSIS ranking, and recommendations |
| `web/site/` | Homepage, class analysis, privacy page, and browser worker |
| `web/app.py` | Starlette routes, public demo API, and readiness endpoint |
| `scripts/` | Browser bundle build, model training, and evaluation |
| `data/` and `models/` | Synthetic datasets, example inputs, model, and evaluation results |
| `tests/` and `docs/` | Automated tests and technical documentation |
| `code/`, `PPT-Doc_CRISP-DM/`, and `deliverables/` | Team notebooks and coursework |

## Team

Kelompok 2: Michael Tandeas (412024021), Yedija Teofilus (412024011), Juanito Dante (412024001), and Kevin Stevanus (412025010).

The topic, dataset, and questionnaire are shared with Kelompok 1’s SMART project. The questionnaire-to-feature formulas originated there and were checked and reimplemented here. The decision method and this application are Kelompok 2’s work.
