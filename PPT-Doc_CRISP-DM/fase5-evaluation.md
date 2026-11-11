# Fase 5 — Evaluation

**Proyek:** SPK Rekomendasi Penanganan Kecemasan Siswa (Random Forest + TOPSIS)
**Metodologi:** CRISP-DM — Fase 5 dari 6

---

## 1. Kerangka Evaluasi

| Lapis | Pertanyaan | Metode |
|---|---|---|
| Teknis (Data Mining 1) | Seberapa akurat prediksi skor kecemasan? | MAE, MSE, RMSE, R², validasi silang 5-fold, perbandingan 5 algoritma |
| Keputusan (SPK + DM 2) | Apakah peringkat TOPSIS selaras dengan kecemasan terukur dan stabil? | Korelasi Spearman ρ, *hit rate* 20% teratas, cek arah kriteria, uji sensitivitas ±10%/±20% |
| Etika (*Fairness*) | Apakah galat prediksi dan sebaran saran adil antar gender? | MAE/RMSE dan distribusi saran per kelompok gender |
| Bisnis | Apakah tujuan Fase 1 tercapai? | Kriteria keberhasilan D1–D4 dan S1–S4 |

## 2. Metrik Regresi

### 2.1 Model dasar (Kaggle), 4.000 data *holdout* (16.000 data latih)

| Model | MAE CV (5-fold) | MAE uji | RMSE uji | R² uji |
|---|---|---|---|---|
| Baseline rata-rata | 1,2233 ± 0,0087 | 1,2175 | 1,5089 | −0,0008 |
| **Random Forest (dipakai)** | **0,7734 ± 0,0048** | **0,7657** | **0,9523** | **0,6014** |

Rata-rata prediksi meleset ±0,77 poin pada skala 0–10 dan menjelaskan 60,1% variasi skor kecemasan pada 4.000 siswa yang belum pernah dilihat model.

### 2.2 Analisis galat & perbandingan algoritma

- Rentang prediksi model sintetis berada di `0,30–7,26` dibanding rentang aktual `0,00–9,11` (rata-rata prediksi antar pohon menarik nilai ekstrem ke tengah). Karena itu aturan pengaman memakai **persentil ke-90** (`4,53`) dari distribusi prediksi referensi.
- Perbandingan lengkap 5 algoritma tersedia di `models/model_comparison.json` dan halaman `/cara-perhitungan` (Fase 4 §2.3): Regresi Linear (`MAE uji 0,7600`) dan Gradient Boosting (`MAE uji 0,7598`) selisih ≤ 0,006 poin dari Random Forest (`0,7657`), sedangkan Decision Tree tunggal (`0,8212`) dan baseline rata-rata (`1,2175`) jauh lebih tinggi galatnya.

### 2.3 Pelatihan ulang pada data riil (siap pakai)

| Uji | Data | Hasil |
|---|---|---|
| Pemilihan strategi (`spk/retrain.py`) | *Repeated 5-fold CV* pada 80% data kuesioner | ⟦ISI setelah `scripts/train_model.py --stage real`⟧ |
| *Holdout* riil | 20% data kuesioner yang tidak dipakai memilih | ⟦ISI: MAE/RMSE/R² strategi terpilih vs S0⟧ |
| Data baru (`scripts/evaluate_model.py` / unggahan) | respons berlabel berikutnya | ⟦ISI⟧ |

## 3. Evaluasi Modul Keputusan (TOPSIS & Validasi Data Mining)

### 3.1 Kesesuaian hitung tangan & validasi peringkat (`spk/validation.py`)

- **Uji hitung tangan (`tests/test_topsis.py`, `docs/hand-calculation.md`):** memverifikasi contoh 4 siswa (A–D) hingga 6 angka desimal, kasus khusus kolom nol, siswa identik (`Cᵢ = 0,5`), serta pemeringkatan nilai seri (*min rank*: nilai seri berbagi peringkat dan peringkat berikutnya dilewati, mis. 1, 2, 2, 4).
- **Keselarasan dengan kecemasan terukur (separuh *holdout*, `n = 2.000`):**

| Profil bobot | Korelasi Spearman ρ vs kecemasan terukur | Tertangkap di 20% teratas (*top-20% hit*) |
|---|---|---|
| Sama rata (bawaan) | **0,707** | **61,0%** |
| Berdasarkan data (`∝ \|ρ\|`) | **0,737** | **59,0%** |

- **Pemeriksaan arah kriteria (`n = 4.000` *holdout*):**

| Kode | Kriteria | Arah diasumsikan | Spearman ρ | Hasil |
|---|---|---|---|---|
| C1 | Jam belajar per hari | `+` (benefit) | +0,237 | sesuai |
| C2 | Nilai rata-rata rapor | `−` (cost) | +0,052 | **lemah** |
| C3 | Prediksi kecemasan (RF) | `+` (benefit) | +0,764 | sesuai |
| C4 | Jam tidur per malam | `−` (cost) | −0,206 | sesuai |
| C5 | Hari olahraga per minggu | `−` (cost) | −0,104 | sesuai |
| C6 | Tekanan finansial | `+` (benefit) | +0,349 | sesuai |
| C7 | Ekspektasi keluarga | `+` (benefit) | +0,243 | sesuai |
| C8 | Kelelahan (*burnout*) | `+` (benefit) | +0,675 | sesuai |

Tujuh dari delapan kriteria sejalan dengan jenis benefit/cost-nya. C2 (nilai rapor) berasosiasi lemah (`|ρ| < 0,10`) pada data sintetis, namun arah `cost` tetap dipertahankan karena aturan intervensi Belajar bergantung padanya; hal ini dilaporkan terbuka pada halaman `/cara-perhitungan`.

### 3.2 Sensitivitas dan stabilitas bobot (`spk/sensitivity.py`)

Diuji pada seluruh **20.000 siswa data referensi** dengan bobot sama rata:

**Gangguan acak serentak (`100×`, `U(1 − p, 1 + p)`):**

| Gangguan | Label saran tetap | Minimum tetap | Kelompok Konseling tetap | Spearman ρ |
|---|---|---|---|---|
| **±10%** | **99,1%** | 98,2% | 97,8% | 0,9987 |
| **±20%** | **98,3%** | 95,9% | 95,7% | 0,9946 |

**Pergeseran per satu kriteria (`%` siswa yang label sarannya berubah):**

| Kriteria | −20% | −10% | +10% | +20% |
|---|---|---|---|---|
| C1 Jam belajar per hari | 1,2% | 0,6% | 0,8% | 1,5% |
| C2 Nilai rata-rata rapor | 0,1% | 0,0% | 0,1% | 0,1% |
| C3 Prediksi kecemasan (RF) | 0,5% | 0,2% | 0,3% | 0,5% |
| C4 Jam tidur per malam | 0,3% | 0,2% | 0,2% | 0,4% |
| C5 Hari olahraga per minggu | 1,6% | 0,8% | 0,8% | 1,7% |
| C6 Tekanan finansial | 1,1% | 0,6% | 0,7% | 1,3% |
| C7 Ekspektasi keluarga | 0,8% | 0,4% | 0,5% | 0,9% |
| C8 Kelelahan (*burnout*) | 1,9% | 0,9% | 0,7% | 1,4% |

Perubahan ±10% pada satu bobot hanya mengubah paling banyak **0,9%** label saran, jauh melampaui syarat S1 (≥ 90% stabil). Pada antarmuka siswa (*drawer* & *Analisis satu siswa*), tersedia pula tabel stabilitas 32 skenario per siswa.

## 4. Keadilan (*Fairness*)

Pemeriksaan pada **4.000 siswa *holdout*** (tidak pernah dilihat saat pelatihan):

| Gender | n | MAE | RMSE | Rata-rata prediksi | Rata-rata aktual |
|---|---|---|---|---|---|
| Female | 1.901 | 0,783 | 0,970 | 2,99 | 3,00 |
| Male | 1.896 | 0,749 | 0,935 | 3,04 | 3,09 |
| Other | 203 | 0,758 | 0,951 | 2,95 | 2,99 |

Selisih MAE antar gender kecil (0,034 poin). Sebaran saran pada **20.000 data referensi** (bobot sama rata) juga merata antar kelompok:

| Gender | n | Konseling | Olahraga | Belajar | Tidur | Chill/Healing | Rujukan |
|---|---|---|---|---|---|---|---|
| Female | 9.632 | 19,8% | 14,3% | 25,0% | 13,3% | 27,6% | 10,2% |
| Male | 9.561 | 20,2% | 14,4% | 25,9% | 12,4% | 27,1% | 9,9% |
| Other | 807 | 19,3% | 15,7% | 24,8% | 13,0% | 27,1% | 8,6% |

Kelompok di bawah 5 siswa disembunyikan secara otomatis (`spk/validation.py::MIN_GROUP = 5`) demi privasi.

## 5. Evaluasi terhadap Tujuan Bisnis

| Tujuan (Fase 1) | Bukti | Status |
|---|---|---|
| Deteksi dini | prediksi RF dari 11 faktor non-gejala + aturan rujukan 10% teratas (`≥ 4,53`) | tercapai |
| Prioritas siswa | skor prioritas TOPSIS 0–100 + filter/cari/urutkan + ekspor CSV siswa perlu perhatian | tercapai |
| Rekomendasi beralasan | faktor utama berdasar pangsa jarak `D−²`, median pembanding, saran area dominan, stabilitas bobot | tercapai |
| Sesuai populasi SMA | pipeline pelatihan ulang `spk/retrain.py` siap pakai | ⟦ISI setelah data riil⟧ |
| Diterima pengguna | uji pengguna pada antarmuka baru | ⟦ISI setelah uji pengguna⟧ |

## 6. Keputusan Lanjutan

1. Mempertahankan model dasar sintetis hingga ekspor kuesioner riil terkumpul dan lolos pemeriksaan `scripts/inspect_questionnaire.py`.
2. Mengumpulkan penilaian pakar guru BK/psikolog ke `data/weights/expert_ratings.csv` untuk mengaktifkan profil bobot *Penilaian pakar*.
3. Pengembangan lanjutan: segmentasi siswa (*clustering*), formulir evaluasi pengguna, dan pengumpulan data longitudinal.
