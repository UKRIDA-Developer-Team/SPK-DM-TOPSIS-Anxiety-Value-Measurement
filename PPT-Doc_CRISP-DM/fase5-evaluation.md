# Fase 5 — Evaluation

**Proyek:** SPK Rekomendasi Penanganan Kecemasan Siswa (Random Forest + TOPSIS)
**Metodologi:** CRISP-DM — Fase 5 dari 6

---

## 1. Kerangka Evaluasi

| Lapis | Pertanyaan | Metode |
|---|---|---|
| Teknis (Data Mining) | Seberapa akurat prediksi skor kecemasan? | MAE, MSE, RMSE, R², perbandingan algoritma, analisis galat |
| Keputusan (SPK) | Apakah rekomendasi stabil dan masuk akal? | Uji sensitivitas bobot, perbandingan profil, contoh kasus |
| Etika | Apakah hasil adil antar kelompok? | MAE dan sebaran rekomendasi per gender |
| Bisnis | Apakah tujuan Fase 1 tercapai? | Kriteria keberhasilan, evaluasi pengguna |

## 2. Metrik Regresi

Masalahnya regresi, jadi metrik yang dipakai:

| Metrik | Rumus | Arti |
|---|---|---|
| MAE | (1/n) Σ \|y − ŷ\| | rata-rata selisih absolut, dalam satuan skor (0–10) |
| MSE | (1/n) Σ (y − ŷ)² | menghukum kesalahan besar |
| RMSE | √MSE | seperti MSE, dalam satuan skor |
| R² | 1 − SS_res / SS_tot | porsi variasi target yang dijelaskan model |

### 2.1 Model dasar (Kaggle), data uji 2.000 baris

| MAE | MSE | RMSE | R² |
|---|---|---|---|
| **0,7668** | 0,9112 | 0,9546 | **0,6136** |

Rata-rata prediksi meleset ±0,77 poin pada skala 0–10, dan model menjelaskan 61% variasi skor kecemasan. Hasil ini sama persis dengan notebook Colab, yang diverifikasi otomatis di `tests/test_topsis.py`.

### 2.2 Analisis galat

- Grafik aktual vs prediksi (halaman Analisis) menunjukkan titik mengikuti garis diagonal. Prediksi untuk skor ekstrem cenderung **ditarik ke tengah**: rentang prediksi 0,37–7,09, sedangkan rentang aktual 0–9,11. Ini sifat umum Random Forest, yang merata-ratakan pohon.
- Konsekuensinya, siswa dengan kecemasan sangat tinggi dapat terprediksi lebih rendah dari sebenarnya. Karena itu aturan pengaman memakai **persentil** (10% prediksi tertinggi), bukan ambang absolut.

### 2.3 Perbandingan algoritma

Lihat Fase 4 §2.3. RF setara dengan regresi linear dan gradient boosting (selisih MAE ≤ 0,012), jauh lebih baik dari baseline (MAE 1,237) dan pohon tunggal (MAE 0,867).

### 2.4 Pelatihan ulang dan pengujian pada data riil

| Uji | Data | Hasil |
|---|---|---|
| Pemilihan strategi | CV 5-fold × 2 pada 80% data kuesioner | ⟦ISI: MAE CV per strategi⟧ |
| *Holdout* | 20% data kuesioner yang tidak dipakai memilih | ⟦ISI: MAE/RMSE/R² model terpilih vs model Kaggle (S0)⟧ |
| Data baru | respons yang masuk setelah pelatihan (`scripts/evaluate.py` atau unggah di aplikasi) | ⟦ISI⟧ |

Kriteria D4 (Fase 1) tercapai bila MAE model terpilih lebih rendah dari S0 pada *holdout*.

## 3. Evaluasi Modul Keputusan (TOPSIS)

### 3.1 Kesesuaian dengan notebook

Uji otomatis `tests/test_topsis.py` memastikan aplikasi mereproduksi keluaran notebook Minggu 8: Ci lima baris pertama (mis. 0,319774 dan 0,361205), siswa paling urgen (indeks 15427, Ci 0,852575), nilai A+/A−, dan jumlah label (Belajar 2.774, Chill/Healing 2.688, Konseling 2.000, Olahraga 1.724, Tidur 814). Uji tambahan memeriksa contoh hitung tangan: siswa yang sama dengan A+ mendapat Ci = 1, sama dengan A− mendapat Ci = 0, dan tepat di tengah mendapat Ci = 0,5. Satu siswa yang dinilai sendiri juga harus mendapat Ci dan label yang sama dengan saat dinilai bersama populasinya.

### 3.2 Sensitivitas bobot (langkah 13 notebook)

Notebook merencanakan langkah 13 (*sensitivity analysis*, variasi bobot) tetapi belum mengimplementasikannya. Aplikasi melengkapinya dengan tiga uji.

**Per kriteria.** Bobot satu kriteria diubah −20%, −10%, +10%, dan +20%, lalu bobot lain dinormalkan ulang agar Σw = 1. Yang dihitung adalah porsi siswa (dari 10.000) yang labelnya berubah. Ambang Konseling juga dihitung ulang dengan bobot yang sama.

| Kriteria (profil A) | −20% | −10% | +10% | +20% |
|---|---|---|---|---|
| Jam belajar | 1,3% | 0,8% | 0,7% | 1,6% |
| Nilai rapor | 0,1% | 0,0% | 0,1% | 0,1% |
| Prediksi kecemasan | 0,5% | 0,3% | 0,3% | 0,5% |
| Jam tidur | 0,4% | 0,2% | 0,2% | 0,4% |
| Aktivitas fisik | 1,7% | 0,8% | 0,8% | 1,7% |
| Tekanan finansial | 1,2% | 0,6% | 0,7% | 1,3% |
| Ekspektasi keluarga | 0,9% | 0,5% | 0,5% | 1,0% |
| *Burnout* | 1,9% | 0,9% | 0,9% | 1,5% |

Perubahan ±10% pada satu bobot mengubah paling banyak 0,9% label. Kriteria paling sensitif adalah *burnout* dan aktivitas fisik, karena sebarannya paling lebar sehingga paling menentukan jarak ke A+ dan A−.

**Acak menyeluruh.** Semua bobot dikalikan faktor acak U(1 − p, 1 + p) sebanyak 100 kali, lalu populasi dinilai ulang. Tiga ukuran dicatat: porsi label yang tetap, porsi kelompok Konseling awal yang tetap Konseling, dan korelasi peringkat Spearman antara Ci awal dan Ci baru.

| Profil | p | Label tetap | Kelompok Konseling tetap | Spearman ρ | Iterasi terburuk (label) |
|---|---|---|---|---|---|
| A | ±10% | **99,1%** | 97,7% | 0,9987 | 98,2% |
| A | ±20% | 98,2% | 95,5% | 0,9946 | 95,8% |
| B | ±10% | 99,7% | 99,2% | 0,9997 | 99,2% |
| B | ±20% | 99,3% | 98,2% | 0,9989 | 98,3% |
| C | ±10% | 99,9% | 99,8% | 0,9998 | 99,7% |
| C | ±20% | 99,8% | 99,6% | 0,9993 | 99,3% |

Semua profil memenuhi kriteria S1 (≥ 90% label tetap pada ±10%). Stabilitas tinggi ini wajar karena hanya label Konseling yang bergantung pada bobot, sedangkan label lain memakai kuartil kriteria. Profil A paling "peka" karena semua kriteria berbobot sama, sehingga lebih banyak siswa berada di dekat ambang Konseling. Profil C paling stabil karena didominasi satu kriteria (*burnout*).

**Per siswa.** Halaman Rekomendasi menampilkan tabel 8 kriteria × 4 perubahan untuk siswa yang sedang dinilai, berisi label dan persentil Ci tiap skenario. Sel yang labelnya berubah diwarnai. Siswa yang labelnya berubah berarti berada di dekat ambang Konseling, dan aplikasi menyarankan peninjauan manual.

### 3.3 Perbandingan profil

| Pasangan profil | Spearman ρ peringkat | Kelompok Konseling yang sama | Label sama |
|---|---|---|---|
| A vs B | 0,961 | 89,0% | 95,6% |
| A vs C | 0,941 | 82,8% | 93,1% |
| B vs C | 0,967 | 90,1% | 96,0% |

Tiga cara pembobotan yang sangat berbeda (sama rata, pakar, dan objektif dari data) menghasilkan urutan prioritas yang hampir sama (ρ ≥ 0,94). Artinya, hasil TOPSIS tidak bergantung berlebihan pada pilihan bobot tertentu. Perbedaan terbesar adalah A vs C: 17% kelompok Konseling berbeda, karena profil C hampir hanya melihat *burnout*. Profil A dipertahankan sebagai bawaan karena sesuai notebook dan tidak mengabaikan kriteria mana pun.

### 3.4 Contoh kasus

Siswa STU01115 (Fase 4 §4.4) mendapat label **Tidur**. Jam tidurnya 5,2 jam, di bawah kuartil bawah populasi (5,5 jam), sedangkan aktivitas fisik, jam belajar, dan nilainya masih dalam rentang wajar. Ci-nya 0,361 (persentil 48), jadi siswa ini bukan prioritas utama. Hasil ini masuk akal secara domain: masalahnya spesifik (kurang tidur), bukan kecemasan tinggi.

Profil contoh "Risiko tinggi" di aplikasi (prediksi kecemasan 6,63, *burnout* 8, tidur 4,5 jam) mendapat Ci 0,809 (persentil 99,8) dan label **Konseling** di ketiga profil, dengan aturan pengaman aktif. Profil "Risiko rendah" mendapat Ci 0,200 dan label **Chill/Healing**.

## 4. Keadilan (*Fairness*)

| Gender | n (uji) | MAE |
|---|---|---|
| Female | 964 | 0,768 |
| Male | 948 | 0,767 |
| Other | 88 | 0,751 |

Selisih MAE antar gender < 0,02 poin. Sebaran label profil A per gender pada populasi referensi juga hampir sama:

| Gender | Konseling | Olahraga | Belajar | Tidur | Chill/Healing |
|---|---|---|---|---|---|
| Female (n = 4.854) | 19,5% | 16,9% | 27,9% | 8,2% | 27,5% |
| Male (n = 4.710) | 20,7% | 17,3% | 27,5% | 8,1% | 26,4% |
| Other (n = 436) | 18,3% | 20,2% | 28,7% | 7,6% | 25,2% |

Jadi tidak ditemukan bias gender yang berarti. Gender juga bukan kriteria TOPSIS. Untuk data riil, pemeriksaan yang sama dijalankan pada *holdout* ⟦ISI⟧. Kelompok dengan kurang dari 5 orang tidak ditampilkan demi privasi.

## 5. Evaluasi terhadap Tujuan Bisnis

| Tujuan (Fase 1) | Bukti | Status |
|---|---|---|
| Deteksi dini | prediksi skor dari faktor non-gejala; persentil terhadap populasi | tercapai |
| Prioritas siswa | nilai preferensi Ci + unggah banyak siswa + unduh daftar | tercapai |
| Rekomendasi beralasan | jejak aturan label, langkah perhitungan TOPSIS, posisi per kriteria, kalimat alasan, uji sensitivitas | tercapai |
| Sesuai populasi SMA | pelatihan ulang dengan kuesioner | ⟦ISI setelah data riil⟧ |
| Diterima pengguna | Google Form evaluasi (pemahaman, kesesuaian, manfaat, stabilitas, tampilan) | ⟦ISI setelah uji pengguna⟧ |

## 6. Keputusan Lanjutan

1. **Lanjut ke deployment** dengan model Kaggle sebagai model awal dan profil A sebagai bawaan.
2. Jalankan pipeline data riil begitu ekspor kuesioner tersedia, lalu perbarui metrik di laporan ini. Populasi referensi TOPSIS ikut beralih ke data riil bila respons ≥ 50.
3. Validasi aturan label dan bobot profil B dengan guru BK atau psikolog, yaitu kesesuaian label pada 20–30 kasus.
4. Pengembangan lanjutan: bobot AHP dari penilaian pakar, segmentasi siswa (*clustering*), dan aturan label yang juga memakai kriteria tekanan finansial dan keluarga.
