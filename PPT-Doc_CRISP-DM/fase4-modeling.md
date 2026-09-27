# Fase 4 — Modeling

**Proyek:** SPK Rekomendasi Penanganan Kecemasan Siswa (Random Forest + TOPSIS)
**Metodologi:** CRISP-DM — Fase 4 dari 6

---

## 1. Gambaran Umum

| Modul | Teknik | Masukan | Keluaran |
|---|---|---|---|
| M1 — Prediksi (Data Mining) | Random Forest Regressor | 11 fitur siswa | `rf_anxiety_score` (0–10) |
| M2 — Faktor dominan | *Gini feature importance* | model M1 | peringkat faktor |
| M3 — Pelatihan ulang | 7 strategi transfer Kaggle → data riil | model M1 + data kuesioner | model aktif |
| M4 — Keputusan (SPK) | TOPSIS + aturan label | 7 fitur + `rf_anxiety_score` | nilai preferensi Ci, peringkat, label 1 dari 5 penanganan |

Alur: **fitur siswa → RF → prediksi kecemasan → TOPSIS → prioritas (Ci) + label penanganan**. Prediksi RF menjadi salah satu kriteria TOPSIS. Di titik inilah Data Mining dan SPK terintegrasi.

## 2. M1 — Random Forest Regressor

### 2.1 Alasan pemilihan

Target (`anxiety_score`) kontinu, jadi masalahnya adalah **regresi**. Random Forest dipilih karena:

- Menangkap hubungan non-linear dan interaksi antarfaktor tanpa asumsi bentuk hubungan.
- Tahan terhadap *outlier* dan skala fitur yang berbeda, tanpa normalisasi.
- Menyediakan *feature importance* untuk penjelasan.
- Cocok untuk jawaban kuesioner ordinal dan data berukuran kecil, dengan *bagging* yang mengurangi *overfitting*.

### 2.2 Konfigurasi parameter

| Parameter | Nilai | Alasan |
|---|---|---|
| `n_estimators` | 200 | cukup banyak pohon agar prediksi stabil; waktu latih ±0,3 detik |
| `max_depth` | 10 | membatasi kedalaman agar tidak menghafal data latih |
| `min_samples_split` | 2 | bawaan scikit-learn |
| `min_samples_leaf` | 2 (3 untuk data riil) | daun minimal 2–3 sampel: mengurangi *overfitting* dan hafalan data pribadi |
| `max_features` | `"sqrt"` | tiap pemisahan hanya melihat √11 ≈ 3 fitur, sehingga pohon lebih beragam |
| `random_state` | 42 | hasil dapat direproduksi |
| `n_jobs` | −1 | memakai semua inti CPU |

Model dilatih pada 8.000 baris latih Kaggle (Fase 3) dan disimpan sebagai `app/models/rf_anxiety_model.joblib`, dengan metadata di `rf_anxiety_model_metadata.json`.

### 2.3 Perbandingan dengan algoritma lain

Semua algoritma dilatih pada data latih yang sama dengan validasi silang 5-fold, lalu diuji pada data uji yang sama (`scripts/train.py --stage compare`).

| Algoritma | MAE CV | RMSE CV | R² CV | MAE uji | R² uji |
|---|---|---|---|---|---|
| Baseline rata-rata | 1,2238 | 1,5134 | −0,0010 | 1,2370 | −0,0024 |
| Regresi linear | **0,7684** | **0,9549** | **0,6014** | **0,7548** | **0,6245** |
| Decision Tree (kedalaman 10) | 0,8814 | 1,1127 | 0,4583 | 0,8672 | 0,4955 |
| Gradient Boosting | 0,7728 | 0,9616 | 0,5958 | 0,7667 | 0,6155 |
| **Random Forest (dipakai)** | 0,7790 | 0,9663 | 0,5918 | 0,7668 | 0,6136 |

Pada data Kaggle, regresi linear sedikit lebih akurat. Selisih MAE-nya 0,01 poin pada skala 0–10. Hal ini wajar karena data Kaggle tampak sintetis dengan hubungan yang hampir linear. RF tetap dipakai karena:

1. Kinerjanya setara, jauh lebih baik dari baseline dan dari pohon tunggal.
2. Data kuesioner riil berbentuk ordinal dan tidak dijamin linear.
3. Metode pelatihan ulang dengan *warm start* (M3) memerlukan model *ensemble* pohon.

### 2.4 M2 — Faktor dominan

| Peringkat | Fitur | *Importance* |
|---|---|---|
| 1 | stress_level | 0,4268 |
| 2 | burnout_score | 0,3036 |
| 3 | financial_stress | 0,0630 |
| 4 | exam_pressure | 0,0493 |
| 5 | family_expectation | 0,0386 |
| 6 | study_hours_per_day | 0,0327 |
| 7 | sleep_hours | 0,0273 |
| 8 | physical_activity | 0,0228 |
| 9 | academic_performance | 0,0211 |
| 10 | age | 0,0113 |
| 11 | gender | 0,0035 |

Tingkat stres dan kelelahan menyumbang 73% kepentingan, sejalan dengan korelasi di Fase 2. Gender hampir tidak berpengaruh (0,35%), sehingga risiko bias gender kecil (diperiksa di Fase 5).

## 3. M3 — Pelatihan Ulang dengan Data Riil

Tujuannya adalah menyesuaikan model dari populasi mahasiswa (Kaggle) ke siswa SMA (kuesioner). Tujuh strategi dibandingkan (`spk/retrain.py`):

| Kode | Strategi | Penjelasan |
|---|---|---|
| S0 | Kaggle saja | model M1 tanpa pelatihan ulang (pembanding) |
| S1 | Data riil saja | RF baru hanya dari kuesioner (`min_samples_leaf=3`) |
| S2 (w = 1, 10, 50) | Gabungan berbobot | 8.000 baris Kaggle + data riil; tiap baris riil diberi bobot w |
| S3 (+200, +600) | *Warm start* | 200 pohon Kaggle dipertahankan, lalu ditambah 200 atau 600 pohon baru yang dilatih pada data riil |
| S4 | Data riil diperluas | S1 ditambah butir ekstra kuesioner (media sosial, pertemanan, pola makan, dll.); hanya dilaporkan, tidak dideploy |

Strategi dengan **MAE validasi silang terendah** di antara S0–S3 dipilih, lalu dilatih ulang pada seluruh respons. Hasilnya disimpan sebagai `rf_real_model.joblib`, dan aplikasi otomatis memakainya.

⟦ISI dari `reports/private/real_data_report.md`: tabel MAE/RMSE/R² CV dan holdout untuk S0–S4, strategi terpilih, *feature importance* model aktif.⟧

## 4. M4 — TOPSIS

TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*) menilai setiap alternatif berdasarkan jaraknya ke dua titik acuan: solusi ideal positif (A+) dan solusi ideal negatif (A−). Pada proyek ini **alternatif TOPSIS adalah siswa**. A+ adalah profil siswa **paling urgen**, sedangkan A− profil siswa **paling tidak urgen**. Siswa yang dekat ke A+ dan jauh dari A− mendapat prioritas penanganan lebih tinggi. Implementasi mengikuti notebook `code/EskulSPK2026_Week8_TOPSIS_fix.ipynb` (langkah 3–10) dan berada di `app/spk/topsis.py`.

### 4.1 Langkah

1. **Matriks keputusan X** (langkah 4). Setiap siswa memiliki 8 nilai kriteria (Fase 1 §4).
2. **Normalisasi vektor** (langkah 5): *rᵢⱼ = xᵢⱼ / √(Σᵢ xᵢⱼ²)*. Setiap kolom menjadi vektor satuan, sehingga kriteria berskala 0–100 (nilai rapor) sebanding dengan kriteria berskala 0–10.
3. **Matriks ternormalisasi terbobot** (langkah 6): *vᵢⱼ = wⱼ · rᵢⱼ*.
4. **Solusi ideal** (langkah 7):
   - A+ⱼ = maks vᵢⱼ untuk kriteria *benefit*, min vᵢⱼ untuk *cost* (siswa paling urgen);
   - A−ⱼ = min vᵢⱼ untuk *benefit*, maks vᵢⱼ untuk *cost* (siswa paling tidak urgen).
5. **Jarak Euclidean** (langkah 8): *Dᵢ+ = √Σⱼ(vᵢⱼ − A+ⱼ)²* dan *Dᵢ− = √Σⱼ(vᵢⱼ − A−ⱼ)²*.
6. **Nilai preferensi** (langkah 9): *Cᵢ = Dᵢ− / (Dᵢ+ + Dᵢ−)*, dengan 0 ≤ Cᵢ ≤ 1. Ci tinggi berarti siswa dekat ke A+ dan perlu ditangani lebih dulu. Siswa diurutkan dengan `rank(method="dense")` dari Ci tertinggi.
7. **Label penanganan** (langkah 10), diperiksa berurutan; label = syarat pertama yang terpenuhi:

| Urutan | Syarat | Label | Arti |
|---|---|---|---|
| 1 | Ci ≥ persentil 80 populasi (20% teratas) | **Konseling** | Ci tertinggi, butuh konseling segera |
| 2 | aktivitas fisik < Q1 | **Olahraga** | aktivitas fisik adalah masalah utama |
| 3 | jam belajar > Q3 **atau** nilai rapor < Q1 | **Belajar** | ketidakseimbangan belajar terdeteksi |
| 4 | jam tidur < Q1 | **Tidur** | kurang tidur adalah masalah utama |
| 5 | tidak ada syarat di atas | **Chill/Healing** | prioritas rendah, *wellness* umum |

8. **Aturan pengaman** (tambahan aplikasi): bila prediksi kecemasan ≥ persentil 90 populasi referensi, konseling dan rujukan selalu ditampilkan, apa pun labelnya.

Pembagian peran: **TOPSIS menentukan urutan prioritas dan kelompok Konseling**. Label lain ditentukan oleh area lemah siswa berdasarkan kuartil populasi, sehingga rekomendasi menyasar masalah yang paling menonjol.

### 4.2 Populasi referensi

Notebook menghitung TOPSIS untuk satu populasi sekaligus: 10.000 siswa sampel RF (Fase 3). Norma vektor, A+/A−, ambang persentil 80, dan kuartil semuanya bergantung pada populasi itu. Satu siswa baru tidak memiliki populasi, sehingga aplikasi menyimpan besaran tersebut sebagai **populasi referensi** di metadata model (`topsis_reference`):

| Kriteria | √Σx² | min | maks | Q1 | Q3 |
|---|---|---|---|---|---|
| Jam belajar | 540,43 | 0,00 | 13,23 | 3,73 | 6,34 |
| Nilai rapor | 7.127,19 | 48,37 | 92,89 | 67,15 | 74,92 |
| Prediksi kecemasan (RF) | 322,08 | 0,37 | 7,09 | 2,17 | 3,81 |
| Jam tidur | 666,58 | 3,00 | 10,00 | 5,48 | 7,54 |
| Aktivitas fisik | 335,89 | 0,00 | 7,00 | 1,99 | 4,04 |
| Tekanan finansial | 536,92 | 0,00 | 10,00 | 3,60 | 6,35 |
| Ekspektasi keluarga | 629,83 | 0,00 | 10,00 | 4,68 | 7,32 |
| *Burnout* | 246,72 | 0,00 | 9,85 | 0,14 | 2,93 |

Siswa baru dinormalisasi dengan norma referensi. Nilainya lebih dulu dipotong ke rentang [min, maks] referensi, sehingga tidak ada siswa yang "melewati" solusi ideal. Untuk siswa yang termasuk populasi referensi, hasilnya **identik** dengan notebook. Dengan cara ini, hasil satu siswa juga tidak bergantung pada siapa saja yang ikut diunggah, yang merupakan kelemahan umum TOPSIS (*rank reversal*). Saat mengunggah banyak siswa, pengguna dapat mematikan opsi referensi agar berkas tersebut dihitung sebagai populasinya sendiri, persis seperti notebook.

### 4.3 Profil bobot

| Kriteria | A — sama rata (notebook) | B — berbasis domain | C — entropi (objektif) |
|---|---|---|---|
| Jam belajar | 0,125 | 0,08 | 0,089 |
| Nilai rapor | 0,125 | 0,05 | 0,003 |
| Prediksi kecemasan (RF) | 0,125 | 0,25 | 0,082 |
| Jam tidur | 0,125 | 0,15 | 0,028 |
| Aktivitas fisik | 0,125 | 0,07 | 0,141 |
| Tekanan finansial | 0,125 | 0,10 | 0,093 |
| Ekspektasi keluarga | 0,125 | 0,10 | 0,058 |
| *Burnout* | 0,125 | 0,20 | 0,506 |

- **A — sama rata.** Bobot notebook (langkah 3): setiap kriteria 1/8. Menjadi bawaan aplikasi.
- **B — berbasis domain.** Penilaian tim: prediksi kecemasan adalah kondisi yang disaring sehingga bobotnya terbesar; *burnout* dan kurang tidur paling dekat kaitannya dengan kecemasan; nilai rapor paling kecil karena bisa rendah karena banyak sebab lain.
- **C — entropi.** Bobot objektif dari sebaran data referensi: *pᵢⱼ = xᵢⱼ / Σᵢxᵢⱼ*, *Eⱼ = −(1/ln m) Σᵢ pᵢⱼ ln pᵢⱼ*, *wⱼ = (1 − Eⱼ) / Σ(1 − Eₖ)*. Kriteria yang sebarannya paling tidak merata mendapat bobot terbesar. *Burnout* memiliki banyak nilai nol dan ekor panjang, sehingga bobotnya 0,51; nilai rapor hampir seragam (48–93) sehingga bobotnya hampir nol.

### 4.4 Contoh perhitungan (siswa STU01115, profil A)

Siswa berusia 22 tahun. Nilai Ci siswa ini (0,361205) sama dengan keluaran notebook langkah 9 untuk baris indeks 1114.

| Kriteria | Jenis | x | r = x/√Σx² | v = 0,125·r | A+ | A− |
|---|---|---|---|---|---|---|
| Jam belajar | benefit | 4,072 | 0,007535 | 0,000942 | 0,003059 | 0,000000 |
| Nilai rapor | cost | 73,538 | 0,010318 | 0,001290 | 0,000848 | 0,001629 |
| Prediksi kecemasan | benefit | 3,323 | 0,010316 | 0,001289 | 0,002752 | 0,000142 |
| Jam tidur | cost | 5,243 | 0,007865 | 0,000983 | 0,000563 | 0,001875 |
| Aktivitas fisik | cost | 3,267 | 0,009727 | 0,001216 | 0,000000 | 0,002605 |
| Tekanan finansial | benefit | 5,367 | 0,009996 | 0,001250 | 0,002328 | 0,000000 |
| Ekspektasi keluarga | benefit | 6,532 | 0,010371 | 0,001296 | 0,001985 | 0,000000 |
| *Burnout* | benefit | 1,545 | 0,006264 | 0,000783 | 0,004993 | 0,000000 |

Contoh jam belajar: r = 4,072 / 540,43 = 0,007535, lalu v = 0,125 × 0,007535 = 0,000942.

- **D+** = √Σ(v − A+)² = **0,005276**. Penyumbang terbesar adalah *burnout* (0,000783 vs A+ 0,004993): *burnout* siswa ini rendah, sehingga ia jauh dari profil paling urgen.
- **D−** = √Σ(v − A−)² = **0,002983**.
- **Ci** = 0,002983 / (0,005276 + 0,002983) = **0,361**, lebih tinggi dari 48% siswa referensi.

Label: Ci 0,361 < ambang Konseling 0,458 → bukan Konseling. Aktivitas fisik 3,27 ≥ Q1 1,99 → bukan Olahraga. Jam belajar 4,07 ≤ Q3 6,34 dan nilai 73,5 ≥ Q1 67,2 → bukan Belajar. Jam tidur 5,24 < Q1 5,48 → **Tidur**.

Penjelasan yang dihasilkan aplikasi: *"Ci di bawah ambang 20% teratas (0,458); syarat pertama yang terpenuhi adalah kurang tidur, sehingga label = Tidur."* Uji sensitivitas per siswa: label tidak berubah pada 32 dari 32 skenario, dan persentil Ci hanya bergerak antara 46 dan 50.

Sebagai pembanding, siswa paling urgen (STU15428) memiliki D+ = 0,001191, D− = 0,006890, dan **Ci = 0,853** (peringkat 1, sama dengan notebook). Ia mendapat label **Konseling**, dan syarat Olahraga, Belajar, serta Tidur juga terpenuhi. Semua syarat itu ditampilkan di aplikasi sebagai "area lain yang juga perlu perhatian".

### 4.5 Hasil pada populasi referensi (10.000 siswa)

| Label | Profil A (notebook) | Profil B | Profil C |
|---|---|---|---|
| Konseling | 2.000 | 2.000 | 2.000 |
| Olahraga | 1.724 | 1.874 | 1.897 |
| Belajar | 2.774 | 2.734 | 2.747 |
| Tidur | 814 | 764 | 743 |
| Chill/Healing | 2.688 | 2.628 | 2.613 |
| Ambang Konseling (Ci persentil 80) | 0,458 | 0,419 | 0,345 |

Profil A mereproduksi hitungan notebook persis. Konseling selalu 20% karena ditentukan oleh persentil Ci. Yang berubah antarprofil adalah **siapa** yang masuk 20% teratas. Siswa yang keluar dari kelompok itu berpindah ke label berbasis kuartil, sehingga jumlah Olahraga, Belajar, Tidur, dan Chill/Healing ikut bergeser sedikit.

Korelasi Ci dengan kriteria (profil A): *burnout* 0,91, prediksi kecemasan 0,91, jam belajar 0,45, tekanan finansial 0,43, ekspektasi keluarga 0,31, nilai rapor 0,11, jam tidur −0,32, aktivitas fisik −0,35. Arahnya sesuai jenis kriteria: kriteria *cost* berkorelasi negatif.

## 5. Keluaran Fase

| Berkas | Isi |
|---|---|
| `app/models/rf_anxiety_model.joblib` + metadata | model dasar (Kaggle), metrik, populasi referensi TOPSIS (`topsis_reference`) |
| `app/models/model_comparison.json` | perbandingan 5 algoritma |
| `app/models/rf_real_model.joblib` + metadata + `real_summary.json` | model aktif setelah data riil (agregat saja) |
| `app/spk/topsis.py`, `config.py` | implementasi TOPSIS, aturan label, dan profil bobot |
