# Fase 4 — Modeling

**Proyek:** SPK Rekomendasi Penanganan Kecemasan Siswa (Random Forest + TOPSIS)
**Metodologi:** CRISP-DM — Fase 4 dari 6

---

## 1. Gambaran Umum

| Modul | Teknik | Masukan | Keluaran |
|---|---|---|---|
| M1 — Prediksi (Data Mining 1) | Random Forest Regressor (`spk/model.py`) | 11 fitur siswa | `predicted_anxiety` (0–10) |
| M2 — Faktor dominan | *Gini feature importance* | model M1 | peringkat pengaruh fitur |
| M3 — Pelatihan ulang | 7 strategi transfer Kaggle → data riil (`spk/retrain.py`) | model M1 + data kuesioner | model aktif + `real_summary.json` |
| M4 — Keputusan (SPK) | TOPSIS + aturan area dominan (`spk/topsis.py`, `recommend.py`) | 7 fitur + `predicted_anxiety` | kedekatan `Ci`, peringkat, saran & rujukan |
| M5 — Validasi (Data Mining 2) | Spearman ρ, *hit rate* 20% teratas, cek arah (`spk/validation.py`) | *holdout* tak terlihat model | bukti keselarasan peringkat vs skor terukur |

Alur: **fitur siswa → RF → prediksi kecemasan (C3) → TOPSIS (C1–C8) → peringkat prioritas (`Ci`) + saran area dominan**.

## 2. M1 — Random Forest Regressor

### 2.1 Alasan pemilihan

Target (`anxiety_score`) kontinu pada skala 0–10, sehingga tugasnya adalah **regresi**. Random Forest dipilih karena:

- Menangkap hubungan non-linear dan interaksi antarfaktor tanpa asumsi bentuk fungsi.
- Tahan terhadap *outlier* dan skala fitur yang berbeda, tanpa normalisasi praproses.
- Menyediakan *feature importance* untuk menjelaskan kontribusi prediktor.
- Cocok untuk data kuesioner ordinal dan mendukung perluasan pohon (*warm start*) saat data riil terkumpul.

### 2.2 Konfigurasi parameter

| Parameter | Nilai | Alasan |
|---|---|---|
| `n_estimators` | 200 | cukup banyak pohon agar prediksi rata-rata stabil |
| `max_depth` | 10 | membatasi kedalaman pohon agar tidak menghafal data latih |
| `min_samples_split` | 2 | bawaan scikit-learn |
| `min_samples_leaf` | 2 (`3` untuk data riil) | daun minimal 2–3 sampel: mengurangi *overfitting* |
| `max_features` | `"sqrt"` | tiap pemisahan hanya memeriksa √11 ≈ 3 fitur |
| `random_state` | 42 | hasil dapat direproduksi |
| `n_jobs` | −1 | memakai semua inti CPU |

Model dilatih pada **16.000 baris latih** (80% dari 20.000 sampel sintetis) dan diuji pada **4.000 baris *holdout***. Hasilnya disimpan sebagai `models/rf_anxiety.joblib` beserta `models/model_card.json`.

### 2.3 Perbandingan dengan algoritma lain

Kelima kandidat dilatih pada 16.000 data latih dengan validasi silang 5-fold dan diuji pada 4.000 *holdout* yang sama (`scripts/train_model.py --stage compare` → `models/model_comparison.json`):

| Algoritma | MAE CV | RMSE CV | R² CV | MAE uji | R² uji |
|---|---|---|---|---|---|
| Baseline rata-rata | 1,2233 | 1,5171 | −0,0001 | 1,2175 | −0,0008 |
| Regresi linear | **0,7663** | **0,9551** | **0,6037** | 0,7600 | 0,6079 |
| Decision Tree (kedalaman 10) | 0,8488 | 1,0707 | 0,5019 | 0,8212 | 0,5279 |
| Gradient Boosting | 0,7690 | 0,9576 | 0,6016 | **0,7598** | **0,6087** |
| **Random Forest (dipakai)** | 0,7734 | 0,9624 | 0,5976 | 0,7657 | 0,6014 |

Pada data sintetis Kaggle, Regresi Linear dan Gradient Boosting hanya unggul tipis (~0,006 poin MAE pada skala 0–10). Random Forest dipertahankan karena selisihnya sangat kecil, konsisten dengan notebook kelompok, tahan terhadap pola non-linear pada data kuesioner riil, serta mendukung strategi *warm start* pada pelatihan ulang.

### 2.4 M2 — Faktor dominan

| Peringkat | Fitur | *Importance* |
|---|---|---|
| 1 | `stress_level` | 0,4509 |
| 2 | `burnout_score` | 0,3087 |
| 3 | `financial_stress` | 0,0632 |
| 4 | `exam_pressure` | 0,0472 |
| 5 | `family_expectation` | 0,0358 |
| 6 | `study_hours_per_day` | 0,0279 |
| 7 | `sleep_hours` | 0,0220 |
| 8 | `physical_activity` | 0,0179 |
| 9 | `academic_performance` | 0,0155 |
| 10 | `age` | 0,0084 |
| 11 | `gender` | 0,0024 |

Tingkat stres dan kelelahan menyumbang 76% kepentingan model, sejalan dengan korelasi di Fase 2. Pengaruh gender hanya 0,24%, sehingga risiko bias gender kecil (diperiksa lebih lanjut di Fase 5).

## 3. M3 — Pelatihan Ulang dengan Data Riil

Untuk menyesuaikan model dari mahasiswa (Kaggle) ke siswa SMA ketika data kuesioner riil tersedia, `spk/retrain.py` membandingkan tujuh strategi melalui *repeated k-fold CV*:

| Kode | Strategi | Penjelasan |
|---|---|---|
| `S0_synthetic` | Model dasar apa adanya | model Kaggle tanpa pelatihan ulang (pembanding) |
| `S1_real` | Data riil saja | RF baru hanya dari kuesioner (`min_samples_leaf=3`) |
| `S2_combined_w1/w10/w50` | Gabungan berbobot | 16.000 baris latih sintetis + data riil dengan bobot baris riil 1, 10, atau 50 |
| `S3_warm_200/600` | *Warm start* | 200 pohon sintetis dipertahankan, lalu ditambah 200 atau 600 pohon dari data riil |
| `S4_real_extended` | Data riil diperluas | S1 ditambah butir ekstra kuesioner; hanya dilaporkan, tidak dideploy |

Strategi terbaik (`S0`–`S3`, MAE CV terendah) dilatih ulang pada seluruh data riil lewat `scripts/train_model.py --stage real`. Saat ini aplikasi masih memakai model sintetis (`models/rf_anxiety.joblib`) karena belum ada data kuesioner riil.

⟦ISI dari `reports/private/real_data_report.md`: tabel perbandingan CV dan holdout `S0`–`S4` setelah data riil tersedia.⟧

## 4. M4 — TOPSIS dan Aturan Saran

TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*) menilai setiap **siswa sebagai alternatif** berdasarkan jaraknya ke profil paling urgen (`A+`) dan profil paling aman (`A−`). Implementasi inti berada di `spk/topsis.py`, kriteria di `spk/criteria.py`, pembobotan di `spk/weights.py`, dan aturan tindakan di `spk/recommend.py`.

### 4.1 Langkah TOPSIS

1. **Matriks keputusan `X`**: baris = siswa dalam kelompok yang diurutkan, kolom = 8 kriteria (`C1` jam belajar [benefit], `C2` nilai rapor [cost], `C3` prediksi kecemasan RF [benefit], `C4` jam tidur [cost], `C5` hari olahraga [cost], `C6` tekanan finansial [benefit], `C7` ekspektasi keluarga [benefit], `C8` *burnout* [benefit]).
2. **Normalisasi vektor:** `rᵢⱼ = xᵢⱼ / √(Σᵢ xᵢⱼ²)`. Kolom bernilai 0 semua diabaikan dan dicatat sebagai peringatan.
3. **Matriks ternormalisasi terbobot:** `vᵢⱼ = wⱼ · rᵢⱼ`, dengan `Σwⱼ = 1`.
4. **Solusi ideal dari kelompok:** `A+ⱼ = maks vᵢⱼ` (benefit) atau `min vᵢⱼ` (cost); `A−ⱼ` kebalikannya.
5. **Jarak Euclidean:** `Dᵢ+ = √Σⱼ(vᵢⱼ − A+ⱼ)²` dan `Dᵢ− = √Σⱼ(vᵢⱼ − A−ⱼ)²`.
6. **Kedekatan:** `Cᵢ = Dᵢ− / (Dᵢ+ + Dᵢ−)` (atau `0,5` bila semua siswa identik). Peringkat diurutkan dari `Cᵢ` terbesar; skor ditampilkan sebagai `100 × Cᵢ`.
7. **Aturan saran (`spk/recommend.py`):**
   - **Konseling:** `Cᵢ` termasuk 20% teratas di kelompok (dapat diatur sebagai batas prioritas Tinggi).
   - **Area dominan:** selain itu, cek area tindakan (`Olahraga`: hari olahraga < Q1; `Belajar`: jam belajar > Q3 atau nilai rapor < Q1; `Tidur`: jam tidur < Q1). Bila lebih dari satu terpenuhi, pilih area dengan tingkat keparahan terjauh ke ekor buruk (`(Q1 − x)/(Q1 − min)` atau `(x − Q3)/(maks − Q3)`); area lain yang terpenuhi ikut dicantumkan sebagai area tambahan.
   - **Chill/Healing:** bila tidak ada area lemah yang terpenuhi.
8. **Aturan pengaman rujukan:** bila prediksi kecemasan ≥ **4,53** (persentil ke-90 prediksi pada 20.000 data referensi), saran selalu menjadi **Konseling + rujukan profesional**, apa pun peringkatnya.

### 4.2 Satu siswa & profil bobot

- **Analisis satu siswa (`pipeline.assess_one`):** siswa baru digabungkan ke **20.000 siswa referensi** dan TOPSIS dijalankan utuh tanpa pemotongan/kliping ke tabel statis, sehingga hasilnya konsisten dengan rumus buku teks dan bebas distorsi kliping.
- **Empat sumber bobot (`spk/weights.py`):**

| Profil | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | Keterangan |
|---|---|---|---|---|---|---|---|---|---|
| **Sama rata** (bawaan) | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | bobot notebook; netral sebelum ada penilaian pakar |
| **Penilaian pakar** | – | – | – | – | – | – | – | – | rata-rata skor 1–5 guru BK/psikolog (`data/weights/expert_ratings.csv`) |
| **Berdasarkan data** | 0,082 | 0,015 | 0,299 | 0,081 | 0,033 | 0,139 | 0,087 | 0,263 | sebanding dengan `|Spearman ρ|` terhadap skor terukur (pada separuh holdout) |
| **Atur sendiri** | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | disesuaikan pengguna dan dinormalkan ke jumlah 1 |

### 4.3 Contoh hasil (kelas contoh & populasi 20.000 siswa)

Pada kelas contoh 12 siswa (`data/demo/demo_class_DUMMY.csv`, bobot sama rata):

- Peringkat 1 adalah **DUMMY-04** (`D+ = 0,0188`, `D− = 0,1271`, **`Cᵢ = 0,8712`**, skor `87,1`, prediksi `5,89` ≥ `4,53`) → **Konseling + rujukan profesional** (area lain: Tidur, Belajar).
- Peringkat 12 adalah **DUMMY-01** (`Cᵢ = 0,2101`, prediksi `1,13`) → **Chill/Healing**.
- Pada seluruh **20.000 data referensi** (bobot sama rata, ambang Konseling `Cᵢ ≥ 0,455`): `Chill/Healing` **5.455**, `Belajar` **5.048**, `Olahraga` **2.873**, `Tidur` **2.557**, `Konseling` **2.067**, dan `Konseling + rujukan profesional` **2.000** (tepat 10%).

## 5. Keluaran Fase

| Berkas | Isi |
|---|---|
| `models/rf_anxiety.joblib` + `models/model_card.json` | model dasar (16.000 latih / 4.000 *holdout*), metrik, `holdout_ids`, ambang rujukan (`4,53`) |
| `models/model_comparison.json` | hasil perbandingan 5 algoritma pada 16.000 latih / 4.000 *holdout* |
| `spk/topsis.py`, `weights.py`, `recommend.py`, `pipeline.py` | implementasi TOPSIS murni, profil bobot, aturan area dominan, dan alur evaluasi |
| `spk/retrain.py` | pipeline perbandingan 7 strategi transfer untuk data kuesioner riil (siap pakai) |
