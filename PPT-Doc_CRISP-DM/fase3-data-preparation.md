# Fase 3 — Data Preparation

**Proyek:** SPK Rekomendasi Penanganan Kecemasan Siswa (Random Forest + TOPSIS)
**Metodologi:** CRISP-DM — Fase 3 dari 6

---

## 1. Ringkasan Langkah

| # | Langkah | Data Kaggle | Data kuesioner | Kode |
|---|---|---|---|---|
| 1 | Sampling | 1 juta → 20.000 (2%) | seluruh respons | `spk/data/repository.py` |
| 2 | Seleksi atribut | 11 fitur + target; buang variabel hasil | petakan kolom ekspor ke 17+5 butir | `spk/criteria.py`, `questionnaire_mapping.json` |
| 3 | Pembersihan | 0 nilai hilang/duplikat | duplikat, rentang, jawaban tak dikenal, data pribadi | `spk/data/questionnaire.py`, `schema.py` |
| 4 | Encoding | `gender` → `0/1/2` | teks jawaban → angka | `spk/model.py::encode`, `questionnaire.py::parse` |
| 5 | Konstruksi fitur | – | 11 fitur skala Kaggle + target | `questionnaire.py::derive` |
| 6 | Penanganan nilai hilang | – | baris tidak lengkap dibuang & dilaporkan | `schema.py::validate` |
| 7 | Pembagian data | 80% latih (16.000) / 20% uji (4.000) | 80% pengembangan / 20% *holdout* + CV 5-fold ×2 | `model.py::train`, `spk/retrain.py` |

## 2. Data Kaggle

### 2.1 Sampling

Berkas 1 juta baris terlalu besar untuk repositori dan uji cepat, sehingga diambil sampel acak **2% (20.000 baris)** dengan `random_state=42`. Sampel ini disimpan sebagai `data/synthetic/students_synthetic.csv` (hanya 11 fitur + `anxiety_score`, tanpa kolom kebocoran target) dan sekaligus dipakai sebagai populasi pembanding untuk *Analisis satu siswa*. Untuk contoh kelas di tampilan awal, `scripts/make_demo_class.py` mengambil **12 siswa** berusia 17–19 dari *holdout* (`data/demo/demo_class_DUMMY.csv`, ditandai `DUMMY`).

### 2.2 Seleksi atribut

- **Target:** `anxiety_score` (dipakai untuk melatih model dan memvalidasi peringkat; tidak pernah menjadi kriteria TOPSIS).
- **Fitur (11):** `age`, `gender`, `study_hours_per_day`, `academic_performance`, `exam_pressure`, `stress_level`, `sleep_hours`, `physical_activity`, `financial_stress`, `family_expectation`, `burnout_score`.
- **Dibuang:** `depression_score`, `mental_health_index`, `risk_level`, `dropout_risk` (variabel hasil → *leakage*); `social_support`, `screen_time`, `internet_usage` (korelasi ≈ 0); `academic_year` (tidak berlaku untuk SMA).

### 2.3 Encoding

`gender` dikodekan secara eksplisit di `spk/model.py::GENDER_CODES` dengan pemetaan tetap `Female=0, Male=1, Other=2` (urutan alfabet, konsisten dengan `LabelEncoder` di notebook). Random Forest tidak memerlukan normalisasi skala fitur, sehingga 10 fitur numerik dipakai apa adanya.

### 2.4 Pembagian data

Dari 20.000 baris: **16.000 latih (80%)** dan **4.000 uji/*holdout* (20%)** (`random_state=42`). Rata-rata target pada data latih **3,00** dan pada data uji **3,04**, sehingga sebarannya seimbang. ID baris *holdout* disimpan di `models/model_card.json` agar semua validasi hanya memakai siswa yang belum pernah dilihat model.

## 3. Data Kuesioner (Google Form)

### 3.1 Pencocokan kolom

Ekspor Google Form memakai judul pertanyaan sebagai nama kolom. Berkas `spk/data/questionnaire_mapping.json` mencocokkan setiap butir melalui aturan `contains` (tidak peka huruf besar/kecil dan spasi/tanda pisah). Dua judul yang muncul berulang kali (*Rata-Rata Jam Belajar Per Hari* dan *Target pengumpulan tugas*) dibedakan secara eksplisit dengan nomor kemunculan (`occurrence: 1` dan `2`). Skrip `scripts/inspect_questionnaire.py` memeriksa hasil pemetaan, kualitas data, dan reliabilitas sebelum pelatihan.

### 3.2 Pembersihan

- **Data pribadi dibuang:** kolom seperti nama sekolah, sumber informasi, teman, stempel waktu, dan tanggal lahir tidak pernah disalin keluar dari `spk/data/questionnaire.py`; hanya angka hasil turunan yang masuk tabel siswa (`R0001…`).
- **Duplikat:** baris dengan jawaban identik dibuang (`duplicates_removed`).
- **Rentang:** nilai di luar batas wajar (`schema.py::validate`, mis. rapor di luar 0–100, tidur di luar 3–12 jam) dikosongkan.
- **Jawaban tak dikenal** dicatat pada laporan konversi (`unparsed_answers`) dengan hingga 3 contoh nilai bermasalah.
- ***Straight-lining* & reliabilitas:** jumlah baris yang menjawab seragam di seluruh skala Likert (`straight_lining_rows`) dan **Cronbach's alpha** tiap konstruk multi-butir (`stress_level`, `family_expectation`, `burnout_score`, `anxiety_score`) dihitung otomatis.

### 3.3 Encoding jawaban

| Jenis jawaban | Contoh | Menjadi |
|---|---|---|
| Rentang jam | "Dibawah 30 menit", "1 jam 30 menit", "8" | 0,25 · 1,5 · 8 |
| Likert frekuensi (`freq5`) | Tidak pernah … Sangat sering | 1 … 5 |
| Likert persetujuan (`agree5`) | Sangat tidak setuju … Sangat setuju | 1 … 5 |
| Ordinal 4 tingkat (`late_night4`, `insufficient4`, `late_tasks4`) | Tidak pernah / 1 kali / 2-3 kali / 4-5 kali | 1 … 4 |
| Hari olahraga | 0 / 1-2 / 3-4 / 5-6 / 7 hari | 0 · 1,5 · 3,5 · 5,5 · 7 (titik tengah) |
| Jenis kelamin | Laki-laki / Perempuan / Other | Male / Female / Other |

*Parser* menerima variasi penulisan huruf besar/kecil, tanda pisah "–" atau "-", serta nomor urut di depan opsi jawaban.

### 3.4 Konstruksi fitur (pemetaan ke skala Kaggle)

Agar model Kaggle dapat dipakai dan dilatih ulang, jawaban kuesioner diubah ke rentang fitur Kaggle (`unit(code) = (code − 1) / (levels − 1)` memetakan skor ordinal `1…n` ke `0…1`):

| Fitur model | Rumus |
|---|---|
| `age` | `⌊(timestamp − tanggal lahir) / 365,25⌋` |
| `gender` | jenis kelamin (`Female` / `Male` / `Other`) |
| `study_hours_per_day` | jam belajar (jam, 0–14) |
| `academic_performance` | nilai rata-rata rapor (0–100) |
| `exam_pressure` | `1 + (tertekan ujian − 1) × 9/4` → 1–10 |
| `stress_level` | `10 × rata-rata unit(tugas bersamaan, waktu tidak cukup, tugas terlambat, belajar larut malam)` → 0–10 |
| `sleep_hours` | durasi tidur malam (jam, 3–12) |
| `physical_activity` | hari olahraga per minggu (0–7) |
| `financial_stress` | `10 × (5 − uang saku cukup) / 4` (dibalik) → 0–10 |
| `family_expectation` | `10 × rata-rata unit(takut mengecewakan orang tua, tuntutan nilai keluarga)` → 0–10 |
| `burnout_score` | `10 × rata-rata unit(sulit membagi waktu, kelelahan, kehilangan minat)` → 0–10 |
| **`anxiety_score`** (target) | `[Σ(P − 1) untuk P01, P02, P04, P05 + (5 − P03)] / 2` → 0–10 |

Lima butir Psikologis (P01–P05) bersifat opsional untuk skrining rutin dan **tidak pernah** menjadi fitur prediktor, sehingga bebas *label leakage*.

### 3.5 Kebijakan nilai hilang & pembagian data riil

- Pada aplikasi (`spk/data/schema.py::validate`), baris dengan fitur kosong atau di luar rentang **dibuang dan dilaporkan**, bukan diisi median agar tidak menggeser peringkat siswa secara diam-diam.
- Untuk pelatihan ulang pada data riil (`spk/retrain.py`), data berlabel dibagi **80% pengembangan dan 20% *holdout*** bila responden ≥ 30, lalu dijalankan *repeated k-fold cross-validation* (5 lipatan × 2 ulangan) untuk memilih strategi transfer terbaik.

⟦ISI dari `reports/private/real_data_report.md`: jumlah baris mentah → bersih, jumlah pengembangan/holdout, duplikat, *straight-lining*.⟧

## 4. Penyiapan Data untuk TOPSIS

Setiap sumber data diseragamkan oleh `spk/data/repository.py` menjadi tabel siswa tervalidasi (`StudentData`). Untuk kelompok atau kelas yang diunggah, TOPSIS menghitung norma vektor (`√Σx²`), solusi ideal (`A+`/`A−`), kuartil (`Q1`/`Q3`), dan ambang Konseling langsung pada kelompok yang sedang diurutkan (tanpa pemotongan/kliping terhadap tabel min/maks lama). Untuk *Analisis satu siswa* (`pipeline.assess_one`), siswa baru digabungkan ke **20.000 siswa referensi** dan TOPSIS dijalankan utuh untuk semua baris.

## 5. Keluaran Fase

| Berkas | Isi | Di repositori? |
|---|---|---|
| `data/synthetic/students_synthetic.csv` | 20.000 baris sampel Kaggle (11 fitur + target) | ya |
| `data/demo/demo_class_DUMMY.csv` | 12 baris contoh kelas dari *holdout* (usia 17–19) | ya |
| `data/questionnaire/sample_export_SYNTHETIC.csv` | 250 baris ekspor kuesioner **sintetis** untuk uji | ya |
| `data/questionnaire/private/` | ekspor kuesioner riil | **tidak** (gitignore) |
| `models/model_card.json` | parameter model, metrik, `holdout_ids`, `safety_threshold` | ya |
