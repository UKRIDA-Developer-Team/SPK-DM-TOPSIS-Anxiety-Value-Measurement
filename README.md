# SPK TOPSIS Kecemasan Siswa

Final project for Data Mining and Decision Support Systems. A Random Forest predicts a student's anxiety score from 11 lifestyle and academic factors. TOPSIS then ranks students by how close they are to the most urgent profile (preference value Ci) and labels one of five interventions (Konseling, Olahraga, Belajar, Tidur, Chill/Healing), with the calculation steps, explanations, sensitivity analysis, and a safety rule. The model is pretrained on a Kaggle sample. It can be retrained on the team's confidential Google Form answers.

| Path | Contents |
|---|---|
| `app/` | Streamlit app (bilingual ID/EN), training and retraining scripts, tests. See [app/README.md](app/README.md) |
| `code/` | The team's Colab notebooks, weeks 5–8 (`EskulSPK2026_Week8_TOPSIS_fix.ipynb` is the final one) |
| `PPT-Doc_CRISP-DM/` | CRISP-DM phase documents (phases 1-6) matching the built system |
| `deliverables/laporan-dm/` | Laporan Teknis Data Mining (.docx) |
| `deliverables/user-manual/` | User Manual (.docx) with annotated screenshots |
| `deliverables/ppt/` | Final presentation (.pptx, about 15 minutes, speaker notes included) |
| `deliverables/build/` | Scripts that rebuild the documents: `node build_laporan.js`, `node build_manual.js`, `node build_ppt.js` (after `npm install`) |

Quick start: `cd app && pip install -r requirements.txt && streamlit run streamlit_app.py`.

The data pipeline, Random Forest, and app structure are adapted from Kelompok 1's SMART project on the same topic ([SIMBULL-SMART](https://github.com/UKRIDA-Developer-Team/SIMBULL-SMART), commit `a0f3ce7`). The decision method, weights, labelling rule, sensitivity analysis, and documents follow this team's TOPSIS notebooks.

## Team

| Name | NIM |
|---|---|
| Michael Tandeas | 412024021 |
| Yedija Teofilus | 412024011 |
| Juanito Dante | 412024001 |
| Kevin Stevanus | 412025010 |
# SPK-DM-TOPSIS-Anxiety-Value-Measurement
# SPK-DM-TOPSIS-Anxiety-Value-Measurement
