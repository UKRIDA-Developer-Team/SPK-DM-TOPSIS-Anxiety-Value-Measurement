[[TOC]]

[[PAGEBREAK]]

# Pendahuluan

Laporan ini mendokumentasikan teknik Data Mining pada proyek akhir **Sistem Pendukung Keputusan Rekomendasi Penanganan Kecemasan Siswa**. Laporan ini bukan proyek baru. Fokusnya adalah validasi teknis *pipeline* Data Mining dengan metodologi **CRISP-DM** (*Cross-Industry Standard Process for Data Mining*): pemahaman masalah, pemahaman dan persiapan data, pemodelan Random Forest, evaluasi, dan integrasi model ke aplikasi web berbasis Starlette (`web/app.py`). Aplikasi tersebut menggabungkan prediksi Data Mining dengan metode SPK TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*).

Bagian bertanda ⟦ISI …⟧ diisi setelah *pipeline* dijalankan pada data kuesioner riil yang bersifat rahasia. Angka agregatnya dihasilkan otomatis oleh `scripts/train_model.py --stage real`.

[[PAGEBREAK]]
# 1. Business Understanding




---

## 1.1 Latar Belakang Masalah

Kecemasan (*anxiety*) adalah kekhawatiran berlebih yang memengaruhi pikiran, emosi, dan aktivitas sehari-hari. Pada siswa, pemicunya banyak berasal dari tekanan akademik: ujian, tugas yang menumpuk, tuntutan nilai, dan ekspektasi orang tua. Dampaknya berantai: konsentrasi turun, tugas terlambat, motivasi melemah, hingga prestasi dan kesejahteraan mental menurun.

Indikasi kecemasan sering tidak disadari oleh siswa, guru, maupun orang tua. Identifikasi masih bergantung pada observasi guru Bimbingan Konseling (BK). Cara ini punya tiga keterbatasan:

1. **Kapasitas terbatas.** Jumlah guru BK jauh lebih sedikit daripada siswa, sehingga penjaringan menyeluruh sulit dilakukan secara rutin.
2. **Reaktif.** Penanganan biasanya dimulai setelah gejala jelas atau prestasi sudah turun.
3. **Subjektif.** Pilihan bentuk penanganan sering bergantung pada pengalaman pribadi, tanpa dasar multikriteria yang terdokumentasi dan dapat ditelusuri.

Padahal data tentang kebiasaan belajar, tidur, aktivitas fisik, tekanan keluarga, dan kelelahan dapat dikumpulkan dengan kuesioner singkat. Data ini dapat diolah dengan **data mining** untuk memperkirakan tingkat kecemasan, lalu dengan **Sistem Pendukung Keputusan (SPK)** untuk menentukan siapa yang ditangani lebih dulu dan penanganan apa yang paling sesuai.

> **Catatan etis.** Sistem ini adalah alat bantu **skrining dan pendukung keputusan**, bukan alat diagnosis klinis. Keputusan akhir tetap pada guru BK dan/atau tenaga profesional.

## 1.2 Tujuan Bisnis

Membangun aplikasi web yang membantu guru BK:

1. **Mendeteksi dini** siswa dengan indikasi kecemasan tinggi dari data kuesioner, tanpa menanyakan gejala secara langsung.
2. **Menyusun prioritas** siswa yang perlu ditangani lebih dulu, sehingga waktu BK yang terbatas dipakai secara adil dan terukur.
3. **Merekomendasikan bentuk penanganan** dari lima label, lengkap dengan alasan yang dapat dijelaskan kepada siswa dan orang tua.

| Kode | Label penanganan | Kapan diberikan | Bentuk penanganan |
|---|---|---|---|
| L1 | Konseling | Ci TOPSIS di 20% teratas | Konseling individual dengan guru BK; rujukan profesional bila perlu |
| L2 | Olahraga | aktivitas fisik adalah masalah utama | Program aktivitas fisik terjadwal |
| L3 | Belajar | ketidakseimbangan belajar (jam belajar sangat panjang atau nilai rendah) | Pelatihan manajemen waktu dan strategi belajar |
| L4 | Tidur | kurang tidur adalah masalah utama | Program perbaikan pola tidur (*sleep hygiene*) |
| L5 | Chill/Healing | prioritas rendah, tidak ada area lemah menonjol | *Wellness* umum: relaksasi, manajemen stres ringan |

## 1.3 Tujuan Data Mining

| Kode | Tujuan | Teknik |
|---|---|---|
| DM-1 | Memprediksi skor kecemasan (0–10) dari faktor gaya hidup dan akademik | Regresi *Random Forest* |
| DM-2 | Mengidentifikasi faktor yang paling berpengaruh terhadap skor kecemasan | *Feature importance* (Gini) dan korelasi |
| DM-3 | Menyediakan input kriteria SPK: prediksi kecemasan menjadi salah satu kriteria TOPSIS | Integrasi RF → TOPSIS |
| DM-4 | Menyesuaikan model dengan populasi sasaran (siswa SMA) | Pelatihan ulang pada data kuesioner riil |

**Titik temu Data Mining dan SPK.** Data mining bekerja pada tahap *diagnosis* (seberapa tinggi indikasi kecemasan dan faktor apa yang dominan). TOPSIS bekerja pada tahap *preskripsi*: siapa lebih dulu (kedekatan ke profil paling urgen) dan penanganan apa yang paling tepat (aturan label).

## 1.4 Faktor dan Kriteria

Delapan kriteria TOPSIS diturunkan dari faktor penyebab kecemasan (sesuai notebook, langkah 3):

| Kriteria | Jenis | Makna "lebih urgen" |
|---|---|---|
| Prediksi kecemasan (RF) | benefit | makin tinggi makin butuh |
| Jam belajar per hari | benefit | beban belajar panjang |
| Nilai rata-rata rapor | cost | makin rendah makin butuh |
| Jam tidur | cost | makin sedikit makin butuh |
| Hari olahraga per minggu | cost | makin jarang makin butuh |
| Tekanan finansial | benefit | makin tinggi makin butuh |
| Ekspektasi keluarga | benefit | makin tinggi makin butuh |
| Skor kelelahan (*burnout*) | benefit | makin tinggi makin butuh |

Dalam proyek ini, **benefit** berarti nilai tinggi mendekatkan siswa ke solusi ideal positif A+ (siswa paling urgen), sehingga siswa lebih diprioritaskan. **Cost** berarti nilai rendah yang mendekatkan ke A+.

## 1.5 Kriteria Keberhasilan

### 1.5.1 Data Mining

| Kode | Kriteria | Target | Hasil |
|---|---|---|---|
| D1 | Model lebih baik dari baseline rata-rata | MAE < baseline | Tercapai (0,766 vs 1,217 pada 4.000 data uji Kaggle) |
| D2 | Daya jelaskan model | R² ≥ 0,60 | Tercapai (0,601 pada 4.000 data uji Kaggle) |
| D3 | Faktor dominan masuk akal secara teori | Faktor stres/kelelahan di peringkat atas | Tercapai (stres 0,451, *burnout* 0,309) |
| D4 | Kinerja pada data riil | MAE lebih rendah dari model Kaggle tanpa latih ulang | ⟦ISI dari laporan data riil⟧ |

### 1.5.2 SPK

| Kode | Kriteria | Target | Hasil |
|---|---|---|---|
| S1 | Stabilitas terhadap perubahan bobot | ≥ 90% label tetap saat bobot diubah acak ±10% | Tercapai (99,1% pada 20.000 data referensi; 97,8% Konseling tetap) |
| S2 | Setiap rekomendasi dapat dijelaskan | 100% hasil disertai faktor utama, rincian posisi per kriteria, dan saran | Tercapai di aplikasi (serta langkah TOPSIS di `/cara-perhitungan`) |
| S3 | Aturan pengaman | Siswa berisiko tinggi selalu mendapat rujukan konseling | Tercapai (10% prediksi tertinggi, ambang ≥ 4,53) |
| S4 | Kebergunaan | Skor rata-rata evaluasi pengguna (Google Form, skala 1–5) ≥ 4 | ⟦ISI setelah uji pengguna⟧ |

## 1.6 Rencana Proyek

| Fase | Aktivitas | Keluaran |
|---|---|---|
| 1. Business Understanding | Merumuskan masalah, tujuan, kriteria, dan alternatif | Dokumen ini |
| 2. Data Understanding | Memahami dataset Kaggle dan kuesioner riil | Kamus data, statistik deskriptif |
| 3. Data Preparation | Sampling, encoding, pemetaan kuesioner → fitur, pembagian data | Dataset siap model |
| 4. Modeling | Random Forest, perbandingan 5 algoritma, TOPSIS + aturan area dominan | Model + matriks keputusan |
| 5. Evaluation | Metrik regresi, validasi keselarasan TOPSIS, sensitivitas bobot, keadilan per gender | Laporan evaluasi |
| 6. Deployment | Aplikasi web Starlette (`web/app.py`): Analisis kelas, Analisis satu siswa, Cara perhitungan | Aplikasi lokal/daring + dokumentasi |


[[PAGEBREAK]]

# 2. Data Understanding




---

## 2.1 Sumber Data

Proyek memakai dua sumber data dengan peran berbeda.

| Aspek | Data pralatih (Kaggle) | Data riil (kuesioner) |
|---|---|---|
| Sumber | Kaggle `sharmajicoder/student-mental-health-and-burnout`, berkas `student_mental_health_burnout_1M.csv` | Google Form yang disebarkan tim ke siswa SMA |
| Ukuran asli | 1.000.000 baris × 20 kolom | ⟦ISI: jumlah respons⟧ baris × ±50 kolom |
| Yang dipakai | Sampel acak 2% = **20.000 baris** (`random_state=42`) | Seluruh respons valid setelah pembersihan |
| Populasi | Mahasiswa, usia 17–29 | Siswa SMA, usia ±15–18 |
| Peran | Pralatih (16.000 latih, 4.000 uji) dan populasi referensi pembanding (20.000 baris) | Pelatihan ulang dan pengujian model |
| Kerahasiaan | Publik | **Rahasia**: tidak masuk repositori |

Alasan dua sumber: data Kaggle besar dan lengkap sehingga cocok untuk membangun model awal, tetapi populasinya bukan siswa SMA. Data kuesioner sesuai populasi sasaran, tetapi jumlahnya kecil. Model dilatih lebih dulu pada Kaggle, lalu disesuaikan dengan data kuesioner.

## 2.2 Deskripsi Data Kaggle (20.000 baris)

Tidak ada nilai hilang dan tidak ada baris duplikat pada sampel.

| Atribut | Tipe | Rata-rata | Std | Min | Median | Maks | Peran |
|---|---|---|---|---|---|---|---|
| age | numerik | 23,01 | 3,75 | 17 | 23 | 29 | fitur |
| gender | kategorikal | Female 9.632 · Male 9.561 · Other 807 | | | | | fitur |
| academic_year | ordinal | 2,51 | 1,12 | 1 | 3 | 4 | tidak dipakai |
| study_hours_per_day | numerik | 5,03 | 1,97 | 0,00 | 5,01 | 13,23 | fitur + kriteria |
| exam_pressure | numerik | 6,01 | 1,55 | 1,00 | 6,02 | 10,00 | fitur |
| academic_performance | numerik | 71,10 | 5,66 | 47,56 | 71,10 | 92,89 | fitur + kriteria |
| stress_level | numerik | 4,27 | 1,67 | 0,00 | 4,27 | 10,00 | fitur |
| **anxiety_score** | numerik | 3,01 | 1,52 | 0,00 | 2,98 | 9,11 | **target** |
| depression_score | numerik | 1,28 | 1,22 | 0,00 | 1,05 | 7,86 | tidak dipakai (hasil) |
| sleep_hours | numerik | 6,50 | 1,49 | 3,00 | 6,50 | 10,00 | fitur + kriteria |
| physical_activity | numerik | 3,02 | 1,47 | 0,00 | 3,00 | 7,00 | fitur + kriteria |
| social_support | numerik | 5,01 | 1,98 | 0,00 | 5,00 | 10,00 | tidak dipakai |
| screen_time | numerik | 5,04 | 1,95 | 1,00 | 5,02 | 12,00 | tidak dipakai |
| internet_usage | numerik | 5,06 | 2,14 | 1,00 | 5,04 | 13,70 | tidak dipakai |
| financial_stress | numerik | 5,00 | 1,99 | 0,00 | 4,99 | 10,00 | fitur + kriteria |
| family_expectation | numerik | 6,00 | 1,94 | 0,00 | 6,02 | 10,00 | fitur + kriteria |
| burnout_score | numerik | 1,79 | 1,67 | 0,00 | 1,51 | 9,85 | fitur + kriteria |
| mental_health_index | numerik | 7,01 | 1,31 | 2,02 | 7,06 | 10,00 | tidak dipakai (hasil) |
| risk_level | kategorikal | Low 15.321 · Medium 4.376 · High 303 | | | | | tidak dipakai (hasil) |
| dropout_risk | numerik | 1,33 | 1,35 | 0,00 | 1,00 | 8,56 | tidak dipakai (hasil) |

### 2.2.1 Korelasi dengan skor kecemasan

| Atribut | r (Pearson) | Atribut | r (Pearson) |
|---|---|---|---|
| stress_level | 0,761 | study_hours_per_day | 0,272 |
| burnout_score | 0,674 | family_expectation | 0,260 |
| depression_score | 0,474 | academic_performance | 0,056 |
| dropout_risk | 0,470 | physical_activity | −0,122 |
| financial_stress | 0,360 | sleep_hours | −0,205 |
| exam_pressure | 0,351 | mental_health_index | −0,869 |

Temuan penting:

- `stress_level` dan `burnout_score` paling kuat berhubungan dengan kecemasan.
- `mental_health_index`, `depression_score`, `dropout_risk`, dan `risk_level` adalah **variabel hasil** yang sangat terkait dengan target. Memakainya sebagai fitur menimbulkan *label leakage*, jadi keempatnya dikeluarkan.
- `social_support`, `screen_time`, dan `internet_usage` hampir tidak berkorelasi (|r| < 0,01) sehingga tidak dipakai.
- `academic_year` tidak berlaku untuk siswa SMA dan juga tidak berkorelasi.

## 2.3 Deskripsi Data Kuesioner

Kuesioner (lampiran `context.pdf`) terdiri atas bagian berikut. Bentuk jawaban: pilihan rentang, skala Likert 5 titik, atau isian angka.

| Bagian | Contoh butir | Dipakai untuk |
|---|---|---|
| Identitas | jenis kelamin, tanggal lahir, nama sekolah, sumber informasi, nama teman | gender dan usia; sisanya **data pribadi yang dibuang** |
| Kebiasaan belajar | jam belajar per hari, belajar larut malam, waktu tidak cukup, tugas terlambat | jam belajar, tingkat stres |
| Tidur | durasi tidur, jam mulai tidur, kurang tidur, mengantuk di kelas | jam tidur (+ ekstra) |
| Akademik | nilai rata-rata rapor, persentase kehadiran | nilai rapor (+ ekstra) |
| Media sosial | durasi harian, saat belajar, sebelum tidur | ekstra |
| Tuntutan dan tekanan | tugas bersamaan, tertekan ujian, takut mengecewakan orang tua, tuntutan nilai keluarga | tekanan ujian, stres, ekspektasi keluarga |
| Aktivitas fisik | hari olahraga per minggu, menit per sesi, aktivitas ringan | aktivitas fisik (+ ekstra) |
| Kegiatan di luar sekolah | jumlah ekskul, jam per minggu, lomba | ekstra |
| Kelelahan | sulit membagi waktu, kelelahan, kehilangan minat, rasa percaya diri | *burnout* |
| Pertemanan | diterima, teman dipercaya, dukungan, tekanan konformitas, konflik | ekstra |
| **Psikologis** | gugup/cemas, sulit mengendalikan khawatir, konsentrasi (dibalik), pikiran terganggu, sulit menyelesaikan tugas | **target skor kecemasan** |
| Pola makan | uang saku cukup, jajan, minuman manis/berkafein, makan saat tertekan, melewatkan makan | tekanan finansial (+ ekstra) |

"Ekstra" berarti butir tetap berada di ekspor mentah untuk eksplorasi korelasi atau eksperimen perluasan (`S4_real_extended`), tetapi tidak dipakai oleh model yang dideploy agar tetap sejajar dengan 11 fitur Kaggle.

### 2.3.1 Statistik data kuesioner

⟦ISI dari `models/real_summary.json` dan `reports/private/real_data_report.md` setelah pipeline `--stage real` dijalankan: jumlah respons, jumlah baris bersih, duplikat, *straight-lining*, reliabilitas Cronbach's alpha, sebaran gender, dan metrik strategi terpilih.⟧

## 2.4 Kualitas Data

| Dimensi | Kaggle | Kuesioner (pemeriksaan otomatis `spk/data/questionnaire.py` & `schema.py`) |
|---|---|---|
| Kelengkapan | 0 nilai hilang | baris dengan fitur kosong atau tidak valid **dibuang dan dilaporkan** (tidak diisi tebakan agar peringkat tidak bergeser diam-diam) |
| Duplikat | 0 | baris jawaban identik dibuang |
| Validitas | rentang wajar | nilai di luar rentang (mis. rapor > 100, tidur < 3 atau > 12 jam) dikosongkan dan barisnya dilewati; jawaban yang tidak dikenali dilaporkan |
| Kesungguhan & reliabilitas | – | *straight-lining* (semua skala Likert sama) dan **Cronbach's alpha** per konstruk dihitung |
| Privasi | tidak ada data pribadi | kolom pribadi (nama sekolah, tanggal lahir, stempel waktu, dll.) dibuang dan tidak pernah masuk tabel siswa |

## 2.5 Keterbatasan

- Dataset Kaggle kemungkinan besar sintetis dan berasal dari mahasiswa, bukan siswa SMA. Karena itu model dilatih ulang dengan data riil.
- Tingkat stres dan tekanan finansial pada kuesioner adalah **proksi**, sehingga maknanya tidak identik dengan kolom Kaggle.
- Data kuesioner bersifat *self-report* dan *cross-sectional*: rawan bias sosial dan tidak menunjukkan sebab-akibat.
- Sampel kuesioner tidak acak (disebar lewat sekolah, media sosial, dan teman), sehingga generalisasinya terbatas.


[[PAGEBREAK]]

# 3. Data Preparation




---

## 3.1 Ringkasan Langkah

| # | Langkah | Data Kaggle | Data kuesioner | Kode |
|---|---|---|---|---|
| 1 | Sampling | 1 juta → 20.000 (2%) | seluruh respons | `spk/data/repository.py` |
| 2 | Seleksi atribut | 11 fitur + target; buang variabel hasil | petakan kolom ekspor ke 17+5 butir | `spk/criteria.py`, `questionnaire_mapping.json` |
| 3 | Pembersihan | 0 nilai hilang/duplikat | duplikat, rentang, jawaban tak dikenal, data pribadi | `spk/data/questionnaire.py`, `schema.py` |
| 4 | Encoding | `gender` → `0/1/2` | teks jawaban → angka | `spk/model.py::encode`, `questionnaire.py::parse` |
| 5 | Konstruksi fitur | – | 11 fitur skala Kaggle + target | `questionnaire.py::derive` |
| 6 | Penanganan nilai hilang | – | baris tidak lengkap dibuang & dilaporkan | `schema.py::validate` |
| 7 | Pembagian data | 80% latih (16.000) / 20% uji (4.000) | 80% pengembangan / 20% *holdout* + CV 5-fold ×2 | `model.py::train`, `spk/retrain.py` |

## 3.2 Data Kaggle

### 3.2.1 Sampling

Berkas 1 juta baris terlalu besar untuk repositori dan uji cepat, sehingga diambil sampel acak **2% (20.000 baris)** dengan `random_state=42`. Sampel ini disimpan sebagai `data/synthetic/students_synthetic.csv` (hanya 11 fitur + `anxiety_score`, tanpa kolom kebocoran target) dan sekaligus dipakai sebagai populasi pembanding untuk *Analisis satu siswa*. Untuk contoh kelas di tampilan awal, `scripts/make_demo_class.py` mengambil **12 siswa** berusia 17–19 dari *holdout* (`data/demo/demo_class_DUMMY.csv`, ditandai `DUMMY`).

### 3.2.2 Seleksi atribut

- **Target:** `anxiety_score` (dipakai untuk melatih model dan memvalidasi peringkat; tidak pernah menjadi kriteria TOPSIS).
- **Fitur (11):** `age`, `gender`, `study_hours_per_day`, `academic_performance`, `exam_pressure`, `stress_level`, `sleep_hours`, `physical_activity`, `financial_stress`, `family_expectation`, `burnout_score`.
- **Dibuang:** `depression_score`, `mental_health_index`, `risk_level`, `dropout_risk` (variabel hasil → *leakage*); `social_support`, `screen_time`, `internet_usage` (korelasi ≈ 0); `academic_year` (tidak berlaku untuk SMA).

### 3.2.3 Encoding

`gender` dikodekan secara eksplisit di `spk/model.py::GENDER_CODES` dengan pemetaan tetap `Female=0, Male=1, Other=2` (urutan alfabet, konsisten dengan `LabelEncoder` di notebook). Random Forest tidak memerlukan normalisasi skala fitur, sehingga 10 fitur numerik dipakai apa adanya.

### 3.2.4 Pembagian data

Dari 20.000 baris: **16.000 latih (80%)** dan **4.000 uji/*holdout* (20%)** (`random_state=42`). Rata-rata target pada data latih **3,00** dan pada data uji **3,04**, sehingga sebarannya seimbang. ID baris *holdout* disimpan di `models/model_card.json` agar semua validasi hanya memakai siswa yang belum pernah dilihat model.

## 3.3 Data Kuesioner (Google Form)

### 3.3.1 Pencocokan kolom

Ekspor Google Form memakai judul pertanyaan sebagai nama kolom. Berkas `spk/data/questionnaire_mapping.json` mencocokkan setiap butir melalui aturan `contains` (tidak peka huruf besar/kecil dan spasi/tanda pisah). Dua judul yang muncul berulang kali (*Rata-Rata Jam Belajar Per Hari* dan *Target pengumpulan tugas*) dibedakan secara eksplisit dengan nomor kemunculan (`occurrence: 1` dan `2`). Skrip `scripts/inspect_questionnaire.py` memeriksa hasil pemetaan, kualitas data, dan reliabilitas sebelum pelatihan.

### 3.3.2 Pembersihan

- **Data pribadi dibuang:** kolom seperti nama sekolah, sumber informasi, teman, stempel waktu, dan tanggal lahir tidak pernah disalin keluar dari `spk/data/questionnaire.py`; hanya angka hasil turunan yang masuk tabel siswa (`R0001…`).
- **Duplikat:** baris dengan jawaban identik dibuang (`duplicates_removed`).
- **Rentang:** nilai di luar batas wajar (`schema.py::validate`, mis. rapor di luar 0–100, tidur di luar 3–12 jam) dikosongkan.
- **Jawaban tak dikenal** dicatat pada laporan konversi (`unparsed_answers`) dengan hingga 3 contoh nilai bermasalah.
- ***Straight-lining* & reliabilitas:** jumlah baris yang menjawab seragam di seluruh skala Likert (`straight_lining_rows`) dan **Cronbach's alpha** tiap konstruk multi-butir (`stress_level`, `family_expectation`, `burnout_score`, `anxiety_score`) dihitung otomatis.

### 3.3.3 Encoding jawaban

| Jenis jawaban | Contoh | Menjadi |
|---|---|---|
| Rentang jam | "Dibawah 30 menit", "1 jam 30 menit", "8" | 0,25 · 1,5 · 8 |
| Likert frekuensi (`freq5`) | Tidak pernah … Sangat sering | 1 … 5 |
| Likert persetujuan (`agree5`) | Sangat tidak setuju … Sangat setuju | 1 … 5 |
| Ordinal 4 tingkat (`late_night4`, `insufficient4`, `late_tasks4`) | Tidak pernah / 1 kali / 2-3 kali / 4-5 kali | 1 … 4 |
| Hari olahraga | 0 / 1-2 / 3-4 / 5-6 / 7 hari | 0 · 1,5 · 3,5 · 5,5 · 7 (titik tengah) |
| Jenis kelamin | Laki-laki / Perempuan / Other | Male / Female / Other |

*Parser* menerima variasi penulisan huruf besar/kecil, tanda pisah "–" atau "-", serta nomor urut di depan opsi jawaban.

### 3.3.4 Konstruksi fitur (pemetaan ke skala Kaggle)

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

### 3.3.5 Kebijakan nilai hilang & pembagian data riil

- Pada aplikasi (`spk/data/schema.py::validate`), baris dengan fitur kosong atau di luar rentang **dibuang dan dilaporkan**, bukan diisi median agar tidak menggeser peringkat siswa secara diam-diam.
- Untuk pelatihan ulang pada data riil (`spk/retrain.py`), data berlabel dibagi **80% pengembangan dan 20% *holdout*** bila responden ≥ 30, lalu dijalankan *repeated k-fold cross-validation* (5 lipatan × 2 ulangan) untuk memilih strategi transfer terbaik.

⟦ISI dari `reports/private/real_data_report.md`: jumlah baris mentah → bersih, jumlah pengembangan/holdout, duplikat, *straight-lining*.⟧

## 3.4 Penyiapan Data untuk TOPSIS

Setiap sumber data diseragamkan oleh `spk/data/repository.py` menjadi tabel siswa tervalidasi (`StudentData`). Untuk kelompok atau kelas yang diunggah, TOPSIS menghitung norma vektor (`√Σx²`), solusi ideal (`A+`/`A−`), kuartil (`Q1`/`Q3`), dan ambang Konseling langsung pada kelompok yang sedang diurutkan (tanpa pemotongan/kliping terhadap tabel min/maks lama). Untuk *Analisis satu siswa* (`pipeline.assess_one`), siswa baru digabungkan ke **20.000 siswa referensi** dan TOPSIS dijalankan utuh untuk semua baris.

## 3.5 Keluaran Fase

| Berkas | Isi | Di repositori? |
|---|---|---|
| `data/synthetic/students_synthetic.csv` | 20.000 baris sampel Kaggle (11 fitur + target) | ya |
| `data/demo/demo_class_DUMMY.csv` | 12 baris contoh kelas dari *holdout* (usia 17–19) | ya |
| `data/questionnaire/sample_export_SYNTHETIC.csv` | 250 baris ekspor kuesioner **sintetis** untuk uji | ya |
| `data/questionnaire/private/` | ekspor kuesioner riil | **tidak** (gitignore) |
| `models/model_card.json` | parameter model, metrik, `holdout_ids`, `safety_threshold` | ya |


[[PAGEBREAK]]

# 4. Modeling




---

## 4.1 Gambaran Umum

| Modul | Teknik | Masukan | Keluaran |
|---|---|---|---|
| M1 — Prediksi (Data Mining 1) | Random Forest Regressor (`spk/model.py`) | 11 fitur siswa | `predicted_anxiety` (0–10) |
| M2 — Faktor dominan | *Gini feature importance* | model M1 | peringkat pengaruh fitur |
| M3 — Pelatihan ulang | 7 strategi transfer Kaggle → data riil (`spk/retrain.py`) | model M1 + data kuesioner | model aktif + `real_summary.json` |
| M4 — Keputusan (SPK) | TOPSIS + aturan area dominan (`spk/topsis.py`, `recommend.py`) | 7 fitur + `predicted_anxiety` | kedekatan `Ci`, peringkat, saran & rujukan |
| M5 — Validasi (Data Mining 2) | Spearman ρ, *hit rate* 20% teratas, cek arah (`spk/validation.py`) | *holdout* tak terlihat model | bukti keselarasan peringkat vs skor terukur |

Alur: **fitur siswa → RF → prediksi kecemasan (C3) → TOPSIS (C1–C8) → peringkat prioritas (`Ci`) + saran area dominan**.

## 4.2 M1 — Random Forest Regressor

### 4.2.1 Alasan pemilihan

Target (`anxiety_score`) kontinu pada skala 0–10, sehingga tugasnya adalah **regresi**. Random Forest dipilih karena:

- Menangkap hubungan non-linear dan interaksi antarfaktor tanpa asumsi bentuk fungsi.
- Tahan terhadap *outlier* dan skala fitur yang berbeda, tanpa normalisasi praproses.
- Menyediakan *feature importance* untuk menjelaskan kontribusi prediktor.
- Cocok untuk data kuesioner ordinal dan mendukung perluasan pohon (*warm start*) saat data riil terkumpul.

### 4.2.2 Konfigurasi parameter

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

### 4.2.3 Perbandingan dengan algoritma lain

Kelima kandidat dilatih pada 16.000 data latih dengan validasi silang 5-fold dan diuji pada 4.000 *holdout* yang sama (`scripts/train_model.py --stage compare` → `models/model_comparison.json`):

| Algoritma | MAE CV | RMSE CV | R² CV | MAE uji | R² uji |
|---|---|---|---|---|---|
| Baseline rata-rata | 1,2233 | 1,5171 | −0,0001 | 1,2175 | −0,0008 |
| Regresi linear | **0,7663** | **0,9551** | **0,6037** | 0,7600 | 0,6079 |
| Decision Tree (kedalaman 10) | 0,8488 | 1,0707 | 0,5019 | 0,8212 | 0,5279 |
| Gradient Boosting | 0,7690 | 0,9576 | 0,6016 | **0,7598** | **0,6087** |
| **Random Forest (dipakai)** | 0,7734 | 0,9624 | 0,5976 | 0,7657 | 0,6014 |

Pada data sintetis Kaggle, Regresi Linear dan Gradient Boosting hanya unggul tipis (~0,006 poin MAE pada skala 0–10). Random Forest dipertahankan karena selisihnya sangat kecil, konsisten dengan notebook kelompok, tahan terhadap pola non-linear pada data kuesioner riil, serta mendukung strategi *warm start* pada pelatihan ulang.

### 4.2.4 M2 — Faktor dominan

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

## 4.3 M3 — Pelatihan Ulang dengan Data Riil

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

## 4.4 M4 — TOPSIS dan Aturan Saran

TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*) menilai setiap **siswa sebagai alternatif** berdasarkan jaraknya ke profil paling urgen (`A+`) dan profil paling aman (`A−`). Implementasi inti berada di `spk/topsis.py`, kriteria di `spk/criteria.py`, pembobotan di `spk/weights.py`, dan aturan tindakan di `spk/recommend.py`.

### 4.4.1 Langkah TOPSIS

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

### 4.4.2 Satu siswa & profil bobot

- **Analisis satu siswa (`pipeline.assess_one`):** siswa baru digabungkan ke **20.000 siswa referensi** dan TOPSIS dijalankan utuh tanpa pemotongan/kliping ke tabel statis, sehingga hasilnya konsisten dengan rumus buku teks dan bebas distorsi kliping.
- **Empat sumber bobot (`spk/weights.py`):**

| Profil | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | Keterangan |
|---|---|---|---|---|---|---|---|---|---|
| **Sama rata** (bawaan) | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | bobot notebook; netral sebelum ada penilaian pakar |
| **Penilaian pakar** | – | – | – | – | – | – | – | – | rata-rata skor 1–5 guru BK/psikolog (`data/weights/expert_ratings.csv`) |
| **Berdasarkan data** | 0,082 | 0,015 | 0,299 | 0,081 | 0,033 | 0,139 | 0,087 | 0,263 | sebanding dengan `|Spearman ρ|` terhadap skor terukur (pada separuh holdout) |
| **Atur sendiri** | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | ≥ 0 | disesuaikan pengguna dan dinormalkan ke jumlah 1 |

### 4.4.3 Contoh hasil (kelas contoh & populasi 20.000 siswa)

Pada kelas contoh 12 siswa (`data/demo/demo_class_DUMMY.csv`, bobot sama rata):

- Peringkat 1 adalah **DUMMY-04** (`D+ = 0,0188`, `D− = 0,1271`, **`Cᵢ = 0,8712`**, skor `87,1`, prediksi `5,89` ≥ `4,53`) → **Konseling + rujukan profesional** (area lain: Tidur, Belajar).
- Peringkat 12 adalah **DUMMY-01** (`Cᵢ = 0,2101`, prediksi `1,13`) → **Chill/Healing**.
- Pada seluruh **20.000 data referensi** (bobot sama rata, ambang Konseling `Cᵢ ≥ 0,455`): `Chill/Healing` **5.455**, `Belajar` **5.048**, `Olahraga` **2.873**, `Tidur` **2.557**, `Konseling` **2.067**, dan `Konseling + rujukan profesional` **2.000** (tepat 10%).

## 4.5 Keluaran Fase

| Berkas | Isi |
|---|---|
| `models/rf_anxiety.joblib` + `models/model_card.json` | model dasar (16.000 latih / 4.000 *holdout*), metrik, `holdout_ids`, ambang rujukan (`4,53`) |
| `models/model_comparison.json` | hasil perbandingan 5 algoritma pada 16.000 latih / 4.000 *holdout* |
| `spk/topsis.py`, `weights.py`, `recommend.py`, `pipeline.py` | implementasi TOPSIS murni, profil bobot, aturan area dominan, dan alur evaluasi |
| `spk/retrain.py` | pipeline perbandingan 7 strategi transfer untuk data kuesioner riil (siap pakai) |


[[PAGEBREAK]]

# 5. Evaluation




---

## 5.1 Kerangka Evaluasi

| Lapis | Pertanyaan | Metode |
|---|---|---|
| Teknis (Data Mining 1) | Seberapa akurat prediksi skor kecemasan? | MAE, MSE, RMSE, R², validasi silang 5-fold, perbandingan 5 algoritma |
| Keputusan (SPK + DM 2) | Apakah peringkat TOPSIS selaras dengan kecemasan terukur dan stabil? | Korelasi Spearman ρ, *hit rate* 20% teratas, cek arah kriteria, uji sensitivitas ±10%/±20% |
| Etika (*Fairness*) | Apakah galat prediksi dan sebaran saran adil antar gender? | MAE/RMSE dan distribusi saran per kelompok gender |
| Bisnis | Apakah tujuan Fase 1 tercapai? | Kriteria keberhasilan D1–D4 dan S1–S4 |

## 5.2 Metrik Regresi

### 5.2.1 Model dasar (Kaggle), 4.000 data *holdout* (16.000 data latih)

| Model | MAE CV (5-fold) | MAE uji | RMSE uji | R² uji |
|---|---|---|---|---|
| Baseline rata-rata | 1,2233 ± 0,0087 | 1,2175 | 1,5089 | −0,0008 |
| **Random Forest (dipakai)** | **0,7734 ± 0,0048** | **0,7657** | **0,9523** | **0,6014** |

Rata-rata prediksi meleset ±0,77 poin pada skala 0–10 dan menjelaskan 60,1% variasi skor kecemasan pada 4.000 siswa yang belum pernah dilihat model.

### 5.2.2 Analisis galat & perbandingan algoritma

- Rentang prediksi model sintetis berada di `0,30–7,26` dibanding rentang aktual `0,00–9,11` (rata-rata prediksi antar pohon menarik nilai ekstrem ke tengah). Karena itu aturan pengaman memakai **persentil ke-90** (`4,53`) dari distribusi prediksi referensi.
- Perbandingan lengkap 5 algoritma tersedia di `models/model_comparison.json` dan halaman `/cara-perhitungan` (Fase 4 §2.3): Regresi Linear (`MAE uji 0,7600`) dan Gradient Boosting (`MAE uji 0,7598`) selisih ≤ 0,006 poin dari Random Forest (`0,7657`), sedangkan Decision Tree tunggal (`0,8212`) dan baseline rata-rata (`1,2175`) jauh lebih tinggi galatnya.

### 5.2.3 Pelatihan ulang pada data riil (siap pakai)

| Uji | Data | Hasil |
|---|---|---|
| Pemilihan strategi (`spk/retrain.py`) | *Repeated 5-fold CV* pada 80% data kuesioner | ⟦ISI setelah `scripts/train_model.py --stage real`⟧ |
| *Holdout* riil | 20% data kuesioner yang tidak dipakai memilih | ⟦ISI: MAE/RMSE/R² strategi terpilih vs S0⟧ |
| Data baru (`scripts/evaluate_model.py` / unggahan) | respons berlabel berikutnya | ⟦ISI⟧ |

## 5.3 Evaluasi Modul Keputusan (TOPSIS & Validasi Data Mining)

### 5.3.1 Kesesuaian hitung tangan & validasi peringkat (`spk/validation.py`)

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

### 5.3.2 Sensitivitas dan stabilitas bobot (`spk/sensitivity.py`)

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

## 5.4 Keadilan (*Fairness*)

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

## 5.5 Evaluasi terhadap Tujuan Bisnis

| Tujuan (Fase 1) | Bukti | Status |
|---|---|---|
| Deteksi dini | prediksi RF dari 11 faktor non-gejala + aturan rujukan 10% teratas (`≥ 4,53`) | tercapai |
| Prioritas siswa | skor prioritas TOPSIS 0–100 + filter/cari/urutkan + ekspor CSV siswa perlu perhatian | tercapai |
| Rekomendasi beralasan | faktor utama berdasar pangsa jarak `D−²`, median pembanding, saran area dominan, stabilitas bobot | tercapai |
| Sesuai populasi SMA | pipeline pelatihan ulang `spk/retrain.py` siap pakai | ⟦ISI setelah data riil⟧ |
| Diterima pengguna | uji pengguna pada antarmuka baru | ⟦ISI setelah uji pengguna⟧ |

## 5.6 Keputusan Lanjutan

1. Mempertahankan model dasar sintetis hingga ekspor kuesioner riil terkumpul dan lolos pemeriksaan `scripts/inspect_questionnaire.py`.
2. Mengumpulkan penilaian pakar guru BK/psikolog ke `data/weights/expert_ratings.csv` untuk mengaktifkan profil bobot *Penilaian pakar*.
3. Pengembangan lanjutan: segmentasi siswa (*clustering*), formulir evaluasi pengguna, dan pengumpulan data longitudinal.


[[PAGEBREAK]]

# 6. Deployment




---

## 6.1 Rencana Deployment

| Aktivitas CRISP-DM | Wujud pada proyek |
|---|---|
| *Plan deployment* | Aplikasi web **Starlette + Uvicorn** (`web/app.py`) dengan antarmuka HTML/CSS/JS murni berbahasa Indonesia yang ramah guru BK |
| *Plan monitoring & maintenance* | Pemeriksa kualitas kuesioner (`inspect_questionnaire.py`), evaluator data baru (`evaluate_model.py`), dan pelatihan ulang 7 strategi (`train_model.py --stage real`) |
| *Produce final report* | Dokumentasi arsitektur (`docs/APP-EXPLAINED.md`), hitungan tangan (`docs/hand-calculation.md`), laporan teknis DM, dan presentasi |
| *Review project* | Bagian 7 |

**Mengapa Starlette + API JSON:** alur kerja guru BK berpusat pada daftar prioritas ("siapa dulu, lakukan apa") dalam satu layar tanpa ganti tab dan tanpa istilah teknis TOPSIS di layar utama. Seluruh perhitungan tetap murni di `spk/` dan terpisah dari lapisan web.

## 6.2 Arsitektur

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

## 6.3 Struktur Kode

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

## 6.4 Fitur Aplikasi

| Bagian | Fitur | Kaitan rubrik |
|---|---|---|
| **Analisis kelas** (`/`) | daftar peringkat prioritas, pencarian ID (`/`), filter Tinggi/Sedang/Rendah/Hanya rujukan, urutkan kolom, unduh CSV siswa perlu perhatian, evaluasi otomatis bila unggahan memiliki skor terukur | *Implementation*, *Evaluation* |
| **Panel detail siswa** (*drawer*) | prioritas & skor 0–100, hingga 3 faktor utama dengan median kelas, saran tindakan berurutan (rujukan di atas), rincian C1–C8 + posisi persentil, grafik sebaran kelas, serta stabilitas saran ±10%/±20% | *Explainability*, *Sensitivity* |
| **Analisis satu siswa** | isian 11 fitur dengan nilai tengah referensi + contoh Risiko tinggi/rendah; menilai siswa terhadap 20.000 populasi referensi | *Implementation* |
| **Pengaturan** | pilih sumber data, unggah CSV/XLSX (tabel atau Google Form), ubah batas Tinggi/Sedang, pilih profil bobot (*Sama rata*, *Penilaian pakar*, *Berdasarkan data*, *Atur sendiri*), tampilkan/sembunyikan skor | *Sensitivity* |
| **Cara perhitungan** (`/cara-perhitungan`) | satu-satunya halaman beristilah teknis: rumus TOPSIS & contoh hitung tangan, aturan saran, bobot, akurasi RF, perbandingan 5 algoritma, validasi peringkat & arah kriteria, stabilitas bobot, serta pemeriksaan keadilan per gender | *Algorithm*, *Evaluation*, *Fairness* |

## 6.5 Cara Menjalankan & Memperbarui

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

## 6.6 Pemantauan, Pemeliharaan, Privasi

| Aspek | Mekanisme |
|---|---|
| Kinerja pada data baru | Unggah ekspor berlabel di antarmuka untuk melihat evaluasi batch, atau jalankan `scripts/evaluate_model.py` |
| Pelatihan ulang | Jalankan `scripts/train_model.py --stage real`; strategi dengan MAE CV terendah (`S0`–`S3`) dipilih otomatis |
| Versi model | `models/model_card.json` mencatat sumber latih, tanggal, versi `scikit-learn` (wajib cocok saat muat), parameter, dan `holdout_ids` |
| Privasi | Unggahan hanya di memori server (`MAX_UPLOADS = 10`, maks 5 MB); kolom pribadi tidak pernah keluar dari `questionnaire.py`; kelompok gender `< 5` orang disembunyikan |
| Keamanan penggunaan | Penafian "alat bantu skrining, bukan diagnosis" di halaman utama & footer; rujukan profesional otomatis untuk prediksi ≥ 4,53 (10% teratas) |

## 6.7 Peninjauan Proyek

**Yang berhasil:** pemisahan tegas antara antarmuka konselor bebas jargon (`/`) dan dokumentasi teknis lengkap (`/cara-perhitungan`), perhitungan TOPSIS eksak terhadap contoh hitung tangan, evaluasi terpisah pada 4.000 data *holdout*, serta kesiapan *pipeline* konversi kuesioner dan pelatihan ulang untuk data riil.

**Pengembangan lanjutan:** pengumpulan data kuesioner riil SMA untuk pelatihan ulang model, pengisian `data/weights/expert_ratings.csv` dari guru BK/psikolog, serta formulir evaluasi kegunaan antarmuka oleh calon pengguna.


[[PAGEBREAK]]

# Lampiran Teknis

## A. Repositori dan Aplikasi

| Item | Tautan / lokasi |
|---|---|
| Repositori GitHub | https://github.com/UKRIDA-Developer-Team/SPK-DM-TOPSIS-Anxiety-Value-Measurement (privat) |
| Aplikasi web | `web/app.py` (Starlette + API JSON + `/cara-perhitungan`; lihat `README.md` & `docs/APP-EXPLAINED.md`) |
| Notebook Colab | `code/EskulSPK2026_Week8_TOPSIS_fix.ipynb` (Minggu 5–7: tahap sebelumnya) |
| Modul inti | `spk/` (logika murni tanpa kode web) dan `scripts/` |

## B. Menjalankan Ulang Pipeline

```
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/train_model.py --stage synthetic   # model dasar (holdout MAE 0,7657)
.venv/bin/python scripts/train_model.py --stage compare     # perbandingan 5 algoritma
.venv/bin/python scripts/inspect_questionnaire.py data/questionnaire/sample_export_SYNTHETIC.csv
.venv/bin/python scripts/evaluate_model.py data/questionnaire/sample_export_SYNTHETIC.csv
# Dengan data riil di data/questionnaire/private/export.csv:
SPK_REFERENCE_KIND=questionnaire SPK_REFERENCE_PATH=data/questionnaire/private/export.csv \
  .venv/bin/python scripts/train_model.py --stage real
.venv/bin/python -m pytest                                  # uji otomatis
.venv/bin/python -m uvicorn web.app:app --port 8000
```

## C. Versi Pustaka

| Pustaka | Versi |
|---|---|
| Python | 3.12+ |
| scikit-learn | 1.9.1 |
| pandas | 3.0.6 |
| numpy | 2.5.3 |
| joblib | 1.6.0 |
| starlette | 1.7.0 |
| uvicorn | 0.54.0 |
| jinja2 | 3.1.6 |
| openpyxl | 3.1.5 |
