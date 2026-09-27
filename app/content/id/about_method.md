### Data

| Sumber | Isi | Peran |
|---|---|---|
| Kaggle *Student Mental Health & Burnout* (1 juta baris) | Sampel acak 2% = 20.000 baris, 20 kolom | Pralatih model; 10.000 baris menjadi populasi referensi TOPSIS |
| Kuesioner Google Form siswa SMA | ±50 pertanyaan (akademik, tidur, media sosial, keluarga, aktivitas fisik, kelelahan, pertemanan, psikologis, pola makan) | Pelatihan ulang model dengan data riil; pengujian pada data baru |

Data kuesioner bersifat **rahasia**: berkas mentah tidak pernah masuk repositori, kolom pribadi (waktu isi, tanggal lahir, nama sekolah, nama teman) dibuang segera setelah usia dihitung, dan aplikasi hanya memuat ringkasan agregat.

### Persiapan data

- **Kaggle**: tanpa nilai hilang; `gender` dikodekan tetap (`Female=0, Male=1, Other=2`, sama dengan LabelEncoder di notebook); 50% sampel (10.000 baris) dibagi 80/20 menjadi data latih/uji (`random_state=42`).
- **Google Form → 11 fitur model** (`spk/gform.py`): jawaban teks diubah ke angka, lalu diskalakan ke rentang fitur Kaggle:
  - jam belajar & jam tidur: teks rentang ("1 jam 30 menit") → jam;
  - tekanan ujian: Likert 1-5 → 1-10;
  - tingkat stres: rata-rata ternormalisasi dari tugas bersamaan, waktu tidak cukup, tugas terlambat, belajar larut malam × 10;
  - tekanan finansial: kebalikan dari "uang saku cukup" × 10;
  - ekspektasi keluarga & burnout: rata-rata butir terkait × 10;
  - **target** skor kecemasan: jumlah 5 butir *Psikologis* (butir konsentrasi dibalik), 0-20 → 0-10.
  Butir pembentuk target **tidak pernah** dipakai sebagai fitur (mencegah *label leakage*).

### Pemodelan (Data Mining)

**Random Forest Regressor** (200 pohon, kedalaman maksimum 10, `min_samples_leaf=2`, `max_features="sqrt"`) memprediksi `anxiety_score`. Dengan data riil, tujuh strategi dibandingkan lewat *repeated 5-fold cross-validation*: model Kaggle apa adanya, RF hanya data riil, gabungan Kaggle + riil dengan bobot 1/10/50, dan *warm start* (menambah 200/600 pohon yang dilatih pada data riil). Strategi dengan MAE terendah dipakai.

### Keputusan (SPK - TOPSIS)

Mengikuti notebook `EskulSPK2026_Week8_TOPSIS_fix.ipynb`:

1. **Kriteria** (8): jam belajar, nilai rapor, prediksi kecemasan RF, jam tidur, aktivitas fisik, tekanan finansial, ekspektasi keluarga, burnout. *Benefit* = makin tinggi makin urgen; *cost* (nilai rapor, jam tidur, aktivitas fisik) = makin rendah makin urgen.
2. **Matriks keputusan** X (siswa × kriteria) → **normalisasi vektor** `r = x / √Σx²` → **terbobot** `v = w·r`.
3. **Solusi ideal**: A+ = siswa paling urgen (maks benefit, min cost), A− = paling tidak urgen.
4. **Jarak** `D+ = √Σ(v − A+)²`, `D− = √Σ(v − A−)²` → **nilai preferensi** `Ci = D− / (D+ + D−)`; Ci tinggi = prioritas tinggi.
5. **Label**: Ci di 20% teratas → Konseling; selain itu aktivitas fisik < Q1 → Olahraga; jam belajar > Q3 atau nilai < Q1 → Belajar; jam tidur < Q1 → Tidur; sisanya → Chill/Healing.

Norma vektor, A+/A−, dan ambang diambil dari **populasi referensi** (10.000 siswa sampel RF notebook), sehingga satu siswa baru pun dapat dinilai dan hasilnya sama persis dengan notebook untuk siswa di populasi itu. Bobot: **A** sama rata (notebook), **B** berbasis domain, **C** entropi (objektif, dari data).

### Evaluasi

MAE, RMSE, R² pada data uji; perbandingan dengan regresi linear, pohon keputusan, gradient boosting, dan baseline rata-rata; uji sensitivitas bobot ±10%/±20% per siswa dan populasi; stabilitas 100 iterasi acak (label tetap, kelompok Konseling tetap, korelasi peringkat Spearman); perbandingan tiga profil bobot; pemeriksaan keadilan per gender; evaluasi pada respons baru lewat unggahan berkas.
