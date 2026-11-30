# SPK UAS Checklist, Hosting Info, and Rubric Audit

Reference rubric: [`docs/RubrikPenilaianUASSPKUkrida20261.pdf`](RubrikPenilaianUASSPKUkrida20261.pdf)  
Latest code base: `origin/browser-only-hosting` (`5c305cd`) merged into branch `mike`

---

## 1. Live Hosting Information (`aqua-server`)

* **Public URL:** https://spk.michaeltandeas.me
* **Health check:** https://spk.michaeltandeas.me/healthz (`{"ready":true}`)
* **Main routes:**
  * `/` — Landing page & 17-question 5-step individual screening (`web/site/index.html`, `web/site/site.js`)
  * `/kelas` — Class priority ranking, CSV/XLSX/Google Form upload, student detail drawer, sensitivity, settings, CSV export (`web/site/kelas.html`, `web/site/kelas.js`)
  * `/metode` (`/cara-perhitungan` redirects here) — TOPSIS formulas, hand calculation, 5-algorithm comparison, validation, sensitivity, gender fairness (`web/templates/method.html`)
  * `/privasi` — Browser-only session privacy policy (`web/site/privasi.html`)
* **Server & Deployment Setup (`aqua-server` / `192.168.101.15`):**
  * Directory: `~/low-cortisol/`
  * Container: Docker (`low-cortisol`, `read_only: true`, `tmpfs: [/tmp]`, `restart: unless-stopped`), bound to `127.0.0.1:8090->8000/tcp`
  * Pyodide & browser analysis bundle (`web/browser_assets/`) are generated automatically during `docker build` via `scripts/build_browser.py`
  * Ingress: Cloudflare Tunnel (`0994e478-d2f8-4038-a900-7ab205d7fabb`, `~/.cloudflared/config.yml`) routing `spk.michaeltandeas.me` → `http://localhost:8090`
* **How to redeploy after pulling new changes:**
  ```bash
  tar -cf - Dockerfile requirements.txt spk scripts/build_browser.py \
    web/__init__.py web/analysis.py web/browser.py web/state.py web/app.py web/site web/templates \
    models/model_card.json models/model_comparison.json models/rf_anxiety.joblib \
    data/demo/demo_class_DUMMY.csv data/synthetic/students_synthetic.csv \
    | ssh aqua-server "tar -xf - -C ~/low-cortisol && cd ~/low-cortisol && docker compose up -d --build"
  ```

---

## 2. Official SPK UAS Rubric Summary (`RubrikPenilaianUASSPKUkrida20261.pdf`)

**Submission format:** Google Drive link with folder name:  
`JudulAplikasi_ketua kelompok_NIM_UAS20261`  
Example: `SPKTOPSISKecemasanSiswa_MichaelTandeas_412024021_UAS20261`

**Five required outputs in the folder:**
1. Proposal PKM (`.docx`)
2. Aplikasi Web/Mobile (live URL + source/access)
3. Video (YouTube full + TikTok promo + Instagram promo links)
4. Buku Panduan Penggunaan Aplikasi / User Manual (`.docx`)
5. Bahan Presentasi (`.pptx`)

Plus **GForm / User Evaluation** and **Dokumen Kejujuran & Logbook**.

### Overall Weights (100%)

| Component | Final Weight | Current Status |
|---|---:|---|
| 1. Technical Aplikasi | 40% | Live at `https://spk.michaeltandeas.me`; covers all 8 technical criteria |
| 2. Dokumen Kelompok (Manual 20%, PPT 20%, PKM 60%) | 30% | Partial: PKM has `⟦ISI⟧` in Lampiran; PPT is outdated; User Manual missing |
| 3. Video (YouTube 70%, TikTok + IG 30%) | 20% | Not yet recorded/uploaded |
| 4. GForm / User Evaluation | 5% | Not yet created/collected |
| 5. Dokumen Kejujuran & Logbook | 5% | Not yet created for UAS |

---

## 3. Detailed Action Items (What Needs To Be Done)

### A. Technical Aplikasi (40%) — Mostly Ready
Rubric sub-weights:
* Problem Formulation (15%)
* Data & Criteria Design (10%)
* Selection of Algorithm/Method (15%)
* System Architecture (10%)
* Implementation (20%)
* Evaluation & Sensitivity Analysis (10%)
* Explainability & Recommendation (10%)
* Ethics/Fairness/Privacy (10%)

**Remaining items / optional improvements:**
- [ ] Run local tests (`python3.12 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest`) to verify all automated tests pass locally.
- [ ] Collect real SMA Google Form responses and run evaluation/retraining locally (note: `scripts/build_browser.py` intentionally restricts the public container bundle to the synthetic Kaggle model so private school data is never published):
  ```bash
  .venv/bin/python scripts/inspect_questionnaire.py data/questionnaire/private/export.csv
  .venv/bin/python scripts/evaluate_model.py data/questionnaire/private/export.csv
  .venv/bin/python scripts/train_model.py --stage real --dry-run
  ```
- [ ] Optionally collect BK teacher / psychologist ratings into `data/weights/expert_ratings.csv` (from `data/weights/expert_ratings_TEMPLATE.csv`).
- [ ] Update `<link rel="canonical" ...>` comment in `web/site/index.html` to `https://spk.michaeltandeas.me/` if desired.

---

### B. Buku Panduan Penggunaan Aplikasi / User Manual (6% of total; 20% of Docs) — MISSING
Rubric requirement:
* `1` `.docx` file (*Panduan Teknis Penggunaan*)
* Step-by-step usage guide with **clear, annotated UI screenshots** explaining every button and feature in detail.

**Action items:**
- [ ] Capture fresh screenshots from `https://spk.michaeltandeas.me`:
  * Landing page (`/`) & 5-step individual screening (`/#skrining`) + screening result & print view (`Cetak hasil`)
  * Class analysis (`/kelas`): table, search (`/`), priority filters, `Hanya rujukan`, sort, `Unduh perlu perhatian`
  * Student detail drawer: priority score, top 3 factors vs median, ordered recommendations/referral, `C1–C8` breakdown, class chart, sensitivity table
  * `Ganti data kelas` (demo vs synthetic vs CSV/XLSX/Google Form upload) & `Pengaturan` (thresholds, weight profiles `Sama rata` / `Berdasarkan data` / `Atur sendiri`, show/hide score) & `Akhiri sesi`
  * `/metode` and `/privasi` pages
- [ ] Annotate callouts/boxes on screenshots pointing to each button/feature.
- [ ] Write step-by-step instructions and export as `.docx`.

---

### C. Bahan Presentasi / PPT (6% of total; 20% of Docs) — Needs Update
Existing file: `deliverables/ppt/Presentasi-SPK-TOPSIS-Kecemasan.pptx` (source: `deliverables/build/build_ppt.js`)  
Rubric requirement: `1` `.pptx` file explaining the project (**≤ 15 minutes**).

**Action items in `deliverables/build/build_ppt.js`:**
- [ ] **Slide 12 & 13:** Replace the old Streamlit UI / Streamlit Cloud descriptions and `deliverables/ppt/screens/` screenshots with the current `low-cortisol` web app (`https://spk.michaeltandeas.me`, Starlette + Pyodide browser worker + Docker). Update old script names (`scripts/train.py` / `inspect_gform` → `scripts/train_model.py` / `scripts/inspect_questionnaire.py`) and update the sequential-rule / fixed-10k wording where needed to match `spk/recommend.py` & `spk/pipeline.py`.
- [ ] **Slide 4:** Fill `Jumlah respons: ⟦ISI⟧`.
- [ ] **Slide 7:** Fill `Pada data kuesioner riil: MAE ⟦ISI⟧ (strategi terpilih ⟦ISI⟧)`.
- [ ] **Slide 13:** Fill `Strategi terpilih: ⟦ISI⟧` and verify `pytest` test count.
- [ ] **Slide 15:** Replace `⟦ISI: URL aplikasi⟧` with `https://spk.michaeltandeas.me`.
- [ ] Rebuild `deliverables/ppt/Presentasi-SPK-TOPSIS-Kecemasan.pptx`.

---

### D. Proposal PKM (18% of total; 60% of Docs) — Needs Lampiran & Final Checks
Existing file: `deliverables/pkm/Proposal-PKM-KC-TOPSIS.docx` (source: `deliverables/build/build_pkm.js`, `deliverables/build/pkm_content.js`)  
Rubric requirements:
* `1` `.docx` file matching **PKM 2026** format (`https://docs.google.com/document/d/1uMq6AzzaRbeYgXqPrvyjOytX8OyL1EDbovOrp3brFfk/edit?usp=sharing`)
* **Page limit:** Bab 1 through Daftar Pustaka **must NOT exceed 10 pages** (currently fits within 10 pages; keep under limit after edits).
* **NOTE GENERAL:** Budget & timeline follow PKM proposal rules, while the app itself must be finalized before deadline and evaluated against real collected data.
* **NOTE AKT 2024:** SPK grading focuses on **Bab Metode Penelitian** (data collection technique, decision algorithm processing steps, and analysis of results).

**Action items:**
- [ ] Fill all `⟦ISI...⟧` placeholders in `deliverables/build/pkm_content.js` / `Proposal-PKM-KC-TOPSIS.docx`:
  * Team full names, gender, birthplace/birthdate, email, phone, and wet signatures in Biodata tables (Michael Tandeas, Yedija Teofilus, Juanito Dante, Kevin Stevanus)
  * Dosen Pembimbing biodata, NIP/NUPTK, and signature
  * `Ketua tim: ⟦ISI: nama ketua⟧` (Michael Tandeas)
  * Surat Pernyataan Ketua Pelaksana (`Nama`, `NIM`, `Program Studi`, `Fakultas`, `Kota`, date, `meterai Rp10.000` + signature)
  * Attach similarity check screenshot (`Turnitin` / `iThenticate` / similar, Bab 1–Daftar Pustaka)
- [ ] Verify Bab 3 (*Tahap Pelaksanaan* / Metode) accurately describes the final `low-cortisol` app (`spk/recommend.py` dominant-area rule, Pyodide browser-only execution, real data results) and keeps Bab 1–Daftar Pustaka **≤ 10 pages**.

---

### E. Video Deliverables (20% total) — Needs Recording & Upload
1. **YouTube Full Video (70% of Video = 14% total, `±10` minutes, professional title & full description):**
   - [ ] **Team Branding (`10%`, ±2 min):** Introduce all 4 members (Michael Tandeas, Yedija Teofilus, Juanito Dante, Kevin Stevanus) & clear task division.
   - [ ] **Latar Belakang (`15%`, ±3 min):** Problem introduction & urgency of student anxiety screening.
   - [ ] **Proses Pengerjaan (`20%`, ±3 min):** Authentic footage of members building the app, explaining tech stack (Python, scikit-learn Random Forest, TOPSIS, Starlette, Pyodide, Docker), logic, and data collection (interview / GForm footage).
   - [ ] **Demo Aplikasi (`25%`, ±3 min):** Live demo on `https://spk.michaeltandeas.me` highlighting problem solving + **short footage of 1 user testing**.
2. **TikTok Promo (15% of Video = 3% total, `±1` min):**
   - [ ] Short promo video uploaded to TikTok with link/direction to full YouTube video in caption/bio.
3. **Instagram Promo (15% of Video = 3% total, `±1` min):**
   - [ ] Short promo video uploaded to Instagram with link/direction to full YouTube video in caption/bio.

---

### F. GForm / User Evaluation (5%) — Needs Creation & Collection
Create a Google Form using a **1–5 scale** with these exact 5 questions:

| Question Topic | Weight | Exact Prompt Question | Scale |
|---|---:|---|---:|
| Pemahaman Fitur | 20% | Seberapa mudah Anda memahami informasi dan hasil analisa yang ditampilkan oleh aplikasi ini? | 1–5 |
| Kesesuaian Hasil | 25% | Apakah rekomendasi atau keputusan yang diberikan oleh aplikasi masuk akal dan sesuai dengan kondisi nyata? | 1–5 |
| Manfaat & Efisiensi | 20% | Apakah aplikasi ini membuat proses pengambilan keputusan menjadi lebih cepat atau lebih mudah dibandingkan cara manual? | 1–5 |
| Stabilitas Sistem | 20% | Apakah aplikasi berjalan lancar (tidak loading terlalu lama atau error) saat Anda mencoba menggunakan fitur-fiturnya? | 1–5 |
| Kenyamanan Visual (UI) | 15% | Apakah tampilan aplikasi (warna, ukuran tulisan, dan tata letak) nyaman dilihat dan tidak membingungkan? | 1–5 |

- [ ] Build the Google Form with the 5 questions above.
- [ ] Have test users / guru BK test `https://spk.michaeltandeas.me` and submit responses.
- [ ] Export/save evaluation results for inclusion in reports/GDrive.

---

### G. Dokumen Kejujuran & Logbook (5%) — MISSING
Rubric sub-components (`25%` each):
1. **Kejujuran & Transparansi Pengerjaan (25%):** Honest explanation of how the application was built.
2. **Penggunaan AI & Daftar Prompt (25%):** Follow Skenario A (no AI), B (partial AI table), or C (intensive AI):
   * Explain: AI tool used, which part, **full prompt text**, **screenshot evidence**, AI output, what members modified, and how output was verified/tested.
   * Table format (Skenario C): `No | Tanggal | Anggota | AI/Tool | Tujuan | Prompt yang Digunakan | Bukti (Screenshot) | Output AI | Tindakan Mahasiswa`.
3. **Pembagian Tugas & Kontribusi Anggota (25%):** Balanced contribution table:
   * Columns: `Anggota | Tanggung Jawab Utama | Pekerjaan Detail | Output | Kontribusi (%)`.
4. **Proses Pengerjaan & Version Control (25%):**
   * Stages of work, Git/version control collaboration (branches `main`, `mike`, `browser-only-hosting`), debugging, integration.
   * **Per-member Logbook table** detailing each member's work across the semester.

- [ ] Create the Dokumen Kejujuran & Logbook `.docx` covering all 4 sub-components above (and update from the earlier UTS `Logbook SPK x DM Kelompok 2.xlsx`).

---

### H. Related Data Mining Course Files (If Also Submitting for DM)
* `deliverables/laporan-dm/Laporan-Teknis-Data-Mining.docx` (built from `PPT-Doc_CRISP-DM/fase1..fase6.md` via `deliverables/build/build_laporan.js`) currently has:
  - [ ] **12 `⟦ISI...⟧` placeholders** waiting for real-data `--stage real` output & user evaluation results.
  - [ ] Outdated deployment architecture in `PPT-Doc_CRISP-DM/fase6-deployment.md` (still lists old Starlette server routes `POST /api/cek`, `POST /api/unggah`, `web/static/` instead of the `browser-only-hosting` Pyodide worker + Docker setup).
  - [ ] `0` embedded images (`inline_shapes = 0`) in the compiled `.docx`.
