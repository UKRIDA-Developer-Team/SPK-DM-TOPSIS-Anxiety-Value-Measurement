# Fase 6 — Deployment

**Proyek:** SPK Rekomendasi Penanganan Kecemasan Siswa (Random Forest + TOPSIS)
**Metodologi:** CRISP-DM — Fase 6 dari 6

---

## 1. Rencana Deployment

| Aktivitas CRISP-DM | Wujud pada proyek |
|---|---|
| *Plan deployment* | Aplikasi web **Starlette + Uvicorn** (`web/app.py`) dengan antarmuka HTML/CSS/JS murni berbahasa Indonesia yang ramah guru BK |
| *Plan monitoring & maintenance* | Pemeriksa kualitas kuesioner (`inspect_questionnaire.py`), evaluator data baru (`evaluate_model.py`), dan pelatihan ulang 7 strategi (`train_model.py --stage real`) |
| *Produce final report* | Dokumentasi arsitektur (`docs/APP-EXPLAINED.md`), hitungan tangan (`docs/hand-calculation.md`), laporan teknis DM, dan presentasi |
| *Review project* | Bagian 7 |

**Mengapa Starlette + API JSON:** alur kerja guru BK berpusat pada daftar prioritas ("siapa dulu, lakukan apa") dalam satu layar tanpa ganti tab dan tanpa istilah teknis TOPSIS di layar utama. Seluruh perhitungan tetap murni di `spk/` dan terpisah dari lapisan web.

## 2. Arsitektur

```
 Pelatihan offline (scripts/)                 Aplikasi web Starlette (web/app.py)
 ─────────────────────────────────            ───────────────────────────────────────────────
 data/synthetic/students_synthetic.csv ──┐    GET /                   Daftar prioritas kelas & panel detail
                                         ├──► GET /cara-perhitungan   Rumus, perbandingan model, validasi, keadilan
 data/questionnaire/private/*.csv ───────┘    GET /api/kelas          Peringkat, ringkasan, evaluasi batch berlabel
        │                                     GET /api/siswa/{id}     Faktor utama, saran, rincian C1-C8, sensitivitas
        ▼                                     POST /api/cek           Analisis satu siswa terhadap 20.000 referensi
 models/rf_anxiety.joblib                     POST /api/unggah        Unggah CSV/XLSX (tabel atau ekspor Google Form)
 models/model_card.json                       GET /ekspor.csv         Unduh daftar siswa prioritas tinggi & rujukan
 models/model_comparison.json
```

Prinsip utama: **aplikasi web tidak pernah melatih model maupun menyimpan unggahan ke disk**. Unggahan kelas diproses di memori (`MAX_UPLOADS = 10`) dan hanya menggunakan ID anonim.

## 3. Struktur Kode

| Berkas / Folder | Tanggung jawab |
|---|---|
| `spk/criteria.py` | definisi 11 fitur dan 8 kriteria (`C1`–`C8`) |
| `spk/data/` | `schema.py` (validasi & buang baris tak valid), `questionnaire.py` + `questionnaire_mapping.json` (konversi Google Form, Cronbach's alpha, *straight-lining*), `repository.py` (antarmuka sumber data) |
| `spk/model.py` | Random Forest (`train`, `predict`, `save`, `load`, `compare_algorithms`) |
| `spk/retrain.py` | perbandingan 7 strategi transfer (`S0`–`S4`) untuk pelatihan ulang pada data riil |
| `spk/topsis.py` | komputasi TOPSIS murni dan rincian langkah per kriteria |
| `spk/weights.py` | sumber bobot (`equal`, `expert_ratings`, `data_driven`, `custom`) |
| `spk/recommend.py` | aturan area dominan (Olahraga/Belajar/Tidur), Konseling 20%, dan rujukan P90 |
| `spk/sensitivity.py` | uji sensitivitas per siswa/kelompok ±10%/±20% dan stabilitas acak 100× |
| `spk/validation.py` | keselarasan peringkat (Spearman ρ, *top-20% hit*), cek arah kriteria, evaluasi batch, keadilan gender |
| `spk/explain.py` | lapisan bahasa polos: tingkat prioritas, skor 0–100, faktor utama, saran tindakan |
| `web/state.py`, `web/app.py` | cache peringkat, API JSON, dan halaman `/cara-perhitungan` |
| `web/static/`, `web/templates/` | `index.html`, `app.js`, `style.css`, `method.html` |
| `scripts/` | `train_model.py`, `inspect_questionnaire.py`, `evaluate_model.py`, `make_demo_class.py` |
| `tests/` | rangkaian uji otomatis `pytest` (validasi data, hitungan tangan TOPSIS, sensitivitas, retrain, dan ASGI web API) |

## 4. Fitur Aplikasi

| Bagian | Fitur | Kaitan rubrik |
|---|---|---|
| **Analisis kelas** (`/`) | daftar peringkat prioritas, pencarian ID (`/`), filter Tinggi/Sedang/Rendah/Hanya rujukan, urutkan kolom, unduh CSV siswa perlu perhatian, evaluasi otomatis bila unggahan memiliki skor terukur | *Implementation*, *Evaluation* |
| **Panel detail siswa** (*drawer*) | prioritas & skor 0–100, hingga 3 faktor utama dengan median kelas, saran tindakan berurutan (rujukan di atas), rincian C1–C8 + posisi persentil, grafik sebaran kelas, serta stabilitas saran ±10%/±20% | *Explainability*, *Sensitivity* |
| **Analisis satu siswa** | isian 11 fitur dengan nilai tengah referensi + contoh Risiko tinggi/rendah; menilai siswa terhadap 20.000 populasi referensi | *Implementation* |
| **Pengaturan** | pilih sumber data, unggah CSV/XLSX (tabel atau Google Form), ubah batas Tinggi/Sedang, pilih profil bobot (*Sama rata*, *Penilaian pakar*, *Berdasarkan data*, *Atur sendiri*), tampilkan/sembunyikan skor | *Sensitivity* |
| **Cara perhitungan** (`/cara-perhitungan`) | satu-satunya halaman beristilah teknis: rumus TOPSIS & contoh hitung tangan, aturan saran, bobot, akurasi RF, perbandingan 5 algoritma, validasi peringkat & arah kriteria, stabilitas bobot, serta pemeriksaan keadilan per gender | *Algorithm*, *Evaluation*, *Fairness* |

## 5. Cara Menjalankan & Memperbarui

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest                          # verifikasi seluruh pengujian
.venv/bin/python -m uvicorn web.app:app --port 8000 # buka http://localhost:8000
```

Bila ekspor Google Form riil telah tersedia di `data/questionnaire/private/export.csv`:

```bash
.venv/bin/python scripts/inspect_questionnaire.py data/questionnaire/private/export.csv
SPK_REFERENCE_KIND=questionnaire SPK_REFERENCE_PATH=data/questionnaire/private/export.csv .venv/bin/python scripts/train_model.py --stage real
```

## 6. Pemantauan, Pemeliharaan, Privasi

| Aspek | Mekanisme |
|---|---|
| Kinerja pada data baru | Unggah ekspor berlabel di antarmuka untuk melihat evaluasi batch, atau jalankan `scripts/evaluate_model.py` |
| Pelatihan ulang | Jalankan `scripts/train_model.py --stage real`; strategi dengan MAE CV terendah (`S0`–`S3`) dipilih otomatis |
| Versi model | `models/model_card.json` mencatat sumber latih, tanggal, versi `scikit-learn` (wajib cocok saat muat), parameter, dan `holdout_ids` |
| Privasi | Unggahan hanya di memori server (`MAX_UPLOADS = 10`, maks 5 MB); kolom pribadi tidak pernah keluar dari `questionnaire.py`; kelompok gender `< 5` orang disembunyikan |
| Keamanan penggunaan | Penafian "alat bantu skrining, bukan diagnosis" di halaman utama & footer; rujukan profesional otomatis untuk prediksi ≥ 4,53 (10% teratas) |

## 7. Peninjauan Proyek

**Yang berhasil:** pemisahan tegas antara antarmuka konselor bebas jargon (`/`) dan dokumentasi teknis lengkap (`/cara-perhitungan`), perhitungan TOPSIS eksak terhadap contoh hitung tangan, evaluasi terpisah pada 4.000 data *holdout*, serta kesiapan *pipeline* konversi kuesioner dan pelatihan ulang untuk data riil.

**Pengembangan lanjutan:** pengumpulan data kuesioner riil SMA untuk pelatihan ulang model, pengisian `data/weights/expert_ratings.csv` dari guru BK/psikolog, serta formulir evaluasi kegunaan antarmuka oleh calon pengguna.
