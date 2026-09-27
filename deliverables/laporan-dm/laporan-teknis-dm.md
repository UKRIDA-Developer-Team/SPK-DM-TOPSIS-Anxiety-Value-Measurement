[[TOC]]

[[PAGEBREAK]]

# Pendahuluan

Laporan ini mendokumentasikan teknik Data Mining pada proyek akhir **Sistem Pendukung Keputusan Rekomendasi Penanganan Kecemasan Siswa**. Laporan ini bukan proyek baru. Fokusnya adalah validasi teknis *pipeline* Data Mining dengan metodologi **CRISP-DM** (*Cross-Industry Standard Process for Data Mining*): pemahaman masalah, pemahaman dan persiapan data, pemodelan Random Forest, evaluasi, dan integrasi model ke aplikasi web berbasis Streamlit. Aplikasi tersebut menggabungkan prediksi Data Mining dengan metode SPK TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*).

Bagian bertanda ⟦ISI …⟧ diisi setelah *pipeline* dijalankan pada data kuesioner riil yang bersifat rahasia. Angka agregatnya dihasilkan otomatis oleh `scripts/train.py --stage real`.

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
| D1 | Model lebih baik dari baseline rata-rata | MAE < baseline | Tercapai (0,767 vs 1,237 pada data uji Kaggle) |
| D2 | Daya jelaskan model | R² ≥ 0,60 | Tercapai (0,614 pada data uji Kaggle) |
| D3 | Faktor dominan masuk akal secara teori | Faktor stres/kelelahan di peringkat atas | Tercapai (stres 0,43, *burnout* 0,30) |
| D4 | Kinerja pada data riil | MAE lebih rendah dari model Kaggle tanpa latih ulang | ⟦ISI dari laporan data riil⟧ |

### 1.5.2 SPK

| Kode | Kriteria | Target | Hasil |
|---|---|---|---|
| S1 | Stabilitas terhadap perubahan bobot | ≥ 90% label tetap saat bobot diubah acak ±10% | Profil A: 99,1%; B: 99,7%; C: 99,9% |
| S2 | Setiap rekomendasi dapat dijelaskan | 100% hasil disertai langkah perhitungan TOPSIS, jejak aturan label, dan alasan | Tercapai di aplikasi |
| S3 | Aturan pengaman | Siswa berisiko tinggi selalu mendapat rujukan konseling | Tercapai (10% prediksi tertinggi) |
| S4 | Kebergunaan | Skor rata-rata evaluasi pengguna (Google Form, skala 1–5) ≥ 4 | ⟦ISI setelah uji pengguna⟧ |

## 1.6 Rencana Proyek

| Fase | Aktivitas | Keluaran |
|---|---|---|
| 1. Business Understanding | Merumuskan masalah, tujuan, kriteria, dan alternatif | Dokumen ini |
| 2. Data Understanding | Memahami dataset Kaggle dan kuesioner riil | Kamus data, statistik deskriptif |
| 3. Data Preparation | Sampling, encoding, pemetaan kuesioner → fitur, pembagian data | Dataset siap model |
| 4. Modeling | Random Forest, pelatihan ulang, TOPSIS + aturan label | Model + matriks keputusan |
| 5. Evaluation | Metrik regresi, perbandingan algoritma, sensitivitas bobot, keadilan | Laporan evaluasi |
| 6. Deployment | Aplikasi Streamlit bilingual di Streamlit Community Cloud | Aplikasi daring + panduan |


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
| Peran | Pralatih model; 10.000 baris menjadi populasi referensi TOPSIS | Pelatihan ulang dan pengujian model |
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

"Ekstra" berarti butir disimpan untuk analisis korelasi dan satu eksperimen model yang diperluas. Butir ini tidak dipakai model yang dideploy, karena model harus tetap sejajar dengan 11 fitur Kaggle.

### 2.3.1 Statistik data kuesioner

⟦ISI dari `app/models/real_summary.json` dan `app/reports/private/real_data_report.md` setelah pipeline dijalankan: jumlah respons, jumlah baris bersih, duplikat, *straight-lining*, sebaran gender, statistik tiap fitur, korelasi fitur dan butir ekstra dengan skor kecemasan.⟧

## 2.4 Kualitas Data

| Dimensi | Kaggle | Kuesioner (pemeriksaan otomatis `spk/gform.py`) |
|---|---|---|
| Kelengkapan | 0 nilai hilang | nilai hilang per fitur dilaporkan; diisi median data latih |
| Duplikat | 0 | baris jawaban identik dibuang |
| Validitas | rentang wajar | nilai di luar rentang (mis. rapor > 100) dikosongkan; jawaban yang tidak dikenali dilaporkan |
| Kesungguhan | – | *straight-lining* (semua Likert sama) dihitung |
| Privasi | tidak ada data pribadi | kolom pribadi dibuang segera setelah usia dihitung |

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
| 1 | Sampling | 1 juta → 20.000 (2%), lalu 10.000 (50%) untuk RF | seluruh respons | `spk/data.py`, `spk/model.py::split` |
| 2 | Seleksi atribut | 11 fitur + target; buang variabel hasil | petakan ±50 kolom ke *field* | `config.FEATURES`, `gform_mapping.json` |
| 3 | Pembersihan | tidak ada nilai hilang/duplikat | duplikat, rentang, jawaban tak dikenal, data pribadi | `spk/gform.py` |
| 4 | Encoding | `gender` → kode tetap | teks jawaban → angka | `data.encode_gender`, `gform.encode` |
| 5 | Konstruksi fitur | – | 11 fitur skala Kaggle + target | `gform.derive` |
| 6 | Imputasi | – | median data latih | `gform.impute` |
| 7 | Pembagian data | 80% latih / 20% uji | 80% pengembangan / 20% *holdout* + CV 5-fold ×2 | `model.split`, `spk/retrain.py` |

## 3.2 Data Kaggle

### 3.2.1 Sampling

Berkas 1 juta baris terlalu besar untuk Google Colab dan deployment, jadi diambil sampel acak **2% (20.000 baris)** dengan `random_state=42`. Sampel ini disimpan sebagai `app/data/dataset.csv`. Untuk melatih RF, diambil lagi **50% (10.000 baris)**.

### 3.2.2 Seleksi atribut

- **Target:** `anxiety_score`.
- **Fitur (11):** `age`, `gender`, `study_hours_per_day`, `academic_performance`, `exam_pressure`, `stress_level`, `sleep_hours`, `physical_activity`, `financial_stress`, `family_expectation`, `burnout_score`.
- **Dibuang:** `depression_score`, `mental_health_index`, `risk_level`, `dropout_risk` (variabel hasil → *leakage*); `social_support`, `screen_time`, `internet_usage` (korelasi ≈ 0); `academic_year` (tidak berlaku untuk SMA).

### 3.2.3 Encoding

`gender` dikodekan dengan pemetaan tetap `Female=0, Male=1, Other=2`. Pemetaan ini sama dengan hasil `LabelEncoder` pada notebook (urutan alfabet). Pemetaan ditulis eksplisit di `config.GENDER_MAP` agar aplikasi tidak bergantung pada objek encoder yang tersimpan.

Random Forest tidak memerlukan normalisasi fitur, sehingga fitur numerik dipakai apa adanya.

### 3.2.4 Pembagian data

Dari 10.000 baris: **8.000 latih** dan **2.000 uji** (`test_size=0.2`, `random_state=42`). Rata-rata target pada data latih 3,00 dan pada data uji 3,07, jadi sebaran keduanya seimbang.

## 3.3 Data Kuesioner (Google Form)

### 3.3.1 Pencocokan kolom

Ekspor Google Form memakai judul pertanyaan sebagai nama kolom. Pertanyaan grid tertulis sebagai `Judul grid [teks baris]`. Berkas `spk/gform_mapping.json` mencocokkan setiap *field* dengan potongan teks pertanyaan. Beberapa judul dipakai dua kali di formulir, misalnya "Rata-Rata Jam Belajar Per Hari" dan "Target pengumpulan tugas". Untuk kasus ini, sistem memilih kolom yang jawabannya paling banyak dapat dibaca oleh *parser* field tersebut. Skrip `scripts/inspect_gform.py` menampilkan hasil pencocokan sebelum pelatihan.

### 3.3.2 Pembersihan

- **Data pribadi dibuang:** *timestamp*, tanggal lahir, nama sekolah, sumber informasi, nama teman, dan email. Pembuangan terjadi segera setelah usia dihitung. Setiap baris diberi ID anonim `R0001…`.
- **Duplikat:** baris dengan jawaban identik dibuang.
- **Rentang:** nilai rapor di luar 0–100 dan jam di luar rentang pertanyaan dikosongkan.
- **Jawaban tak dikenal** dihitung dan dicontohkan di laporan privat agar pemetaan dapat diperbaiki.
- ***Straight-lining***: jumlah baris dengan semua jawaban Likert sama dilaporkan.

### 3.3.3 Encoding jawaban

| Jenis jawaban | Contoh | Menjadi |
|---|---|---|
| Rentang jam | "Dibawah 30 menit", "1 jam 30 menit", "12 jam" | 0,25 · 1,5 · 12 |
| Likert frekuensi | Tidak pernah … Sangat sering | 1 … 5 |
| Likert persetujuan | Sangat tidak setuju … Sangat setuju | 1 … 5 |
| Ordinal 4 tingkat | Tidak pernah / 1 kali / 2-3 kali / 4-5 kali | 1 … 4 |
| Hari olahraga | 0 / 1-2 / 3-4 / 5-6 / 7 hari | 0 · 1,5 · 3,5 · 5,5 · 7 (titik tengah) |
| Jenis kelamin | Laki-laki / Perempuan | Male / Female |

*Parser* juga menerima variasi penulisan: huruf besar/kecil, tanda pisah "–" atau "-", dan nomor urut di depan opsi.

### 3.3.4 Konstruksi fitur (pemetaan ke skala Kaggle)

Agar model Kaggle dapat dipakai dan dilatih ulang, jawaban kuesioner diubah ke rentang yang sama dengan fitur Kaggle. `unit(x)` berarti skala ordinal 1…n dipetakan ke 0…1.

| Fitur model | Rumus |
|---|---|
| age | ⌊(timestamp − tanggal lahir) / 365,25⌋ |
| gender | jenis kelamin |
| study_hours_per_day | jam belajar (jam) |
| academic_performance | nilai rata-rata rapor |
| exam_pressure | 1 + (tertekan ujian − 1) × 9/4 → 1–10 |
| stress_level | 10 × rata-rata unit(tugas bersamaan, waktu tidak cukup, tugas terlambat, belajar larut malam) |
| sleep_hours | durasi tidur (jam) |
| physical_activity | hari olahraga per minggu |
| financial_stress | 10 × (5 − uang saku cukup) / 4 (dibalik) |
| family_expectation | 10 × rata-rata unit(takut mengecewakan orang tua, tuntutan nilai keluarga) |
| burnout_score | 10 × rata-rata unit(sulit membagi waktu, kelelahan, kehilangan minat) |
| **anxiety_score** (target) | [Σ(P − 1) untuk P01, P02, P04, P05 + (5 − P03)] / 2 → 0–10 |

Lima butir Psikologis (P01–P05) hanya membentuk target dan **tidak pernah** menjadi fitur, sehingga tidak ada *label leakage*. Rumus diuji otomatis di `tests/test_gform.py`.

### 3.3.5 Imputasi

Fitur yang kosong diisi median data kuesioner. Untuk gender, dipakai modus. Nilai median disimpan di metadata model (`impute_medians`), sehingga unggahan baru di aplikasi diisi dengan nilai yang sama persis. Baris tanpa target dibuang dari pelatihan.

### 3.3.6 Pembagian data

- **80% pengembangan dan 20% holdout** (`random_state=42`) bila respons ≥ 30.
- Pada data pengembangan dijalankan ***repeated k-fold cross-validation*** (5 lipatan × 2 ulangan) untuk memilih strategi pelatihan ulang (Fase 4).
- Model akhir dilatih ulang pada seluruh respons dengan strategi terpilih.

⟦ISI dari laporan data riil: jumlah baris mentah → bersih, jumlah pengembangan/holdout, jumlah nilai yang diimputasi.⟧

## 3.4 Penyiapan Data untuk TOPSIS

Sesuai notebook (langkah 1–2), populasi TOPSIS adalah **10.000 siswa sampel RF** (50% dari 20.000, `random_state=42`). Setiap siswa diberi `rf_anxiety_score` hasil prediksi RF, lalu matriks keputusan dibentuk dari 8 kriteria: 7 fitur langsung ditambah `rf_anxiety_score`. Notebook memeriksa nilai hilang dan mengisinya dengan median; pada data Kaggle tidak ada nilai hilang.

TOPSIS membutuhkan besaran populasi: norma vektor `√Σx²`, min/maks (untuk A+/A−), kuartil (untuk aturan label), dan persentil 80 Ci (ambang Konseling). Besaran ini dihitung saat pelatihan dan disimpan di metadata (`topsis_reference`), agar satu siswa pun dapat dinilai terhadap populasi yang sama. Distribusi Ci disimpan untuk setiap profil bobot dan setiap skenario sensitivitas (8 kriteria × 4 perubahan). Populasi referensi diambil dari data Kaggle, atau dari data riil bila respons ≥ 50. Hanya agregat yang disimpan, tidak ada baris individu.

## 3.5 Keluaran Fase

| Berkas | Isi | Di repositori? |
|---|---|---|
| `app/data/dataset.csv` | 20.000 baris sampel Kaggle | ya |
| `app/data/private/gform_raw.csv` | ekspor kuesioner mentah | **tidak** (gitignore) |
| `app/data/sample_gform.csv` | 250 baris ekspor **sintetis** untuk uji dan demo | ya |
| metadata model | `topsis_reference` (agregat), `impute_medians`, `gender_map` | ya |


[[PAGEBREAK]]

# 4. Modeling




---

## 4.1 Gambaran Umum

| Modul | Teknik | Masukan | Keluaran |
|---|---|---|---|
| M1 — Prediksi (Data Mining) | Random Forest Regressor | 11 fitur siswa | `rf_anxiety_score` (0–10) |
| M2 — Faktor dominan | *Gini feature importance* | model M1 | peringkat faktor |
| M3 — Pelatihan ulang | 7 strategi transfer Kaggle → data riil | model M1 + data kuesioner | model aktif |
| M4 — Keputusan (SPK) | TOPSIS + aturan label | 7 fitur + `rf_anxiety_score` | nilai preferensi Ci, peringkat, label 1 dari 5 penanganan |

Alur: **fitur siswa → RF → prediksi kecemasan → TOPSIS → prioritas (Ci) + label penanganan**. Prediksi RF menjadi salah satu kriteria TOPSIS. Di titik inilah Data Mining dan SPK terintegrasi.

## 4.2 M1 — Random Forest Regressor

### 4.2.1 Alasan pemilihan

Target (`anxiety_score`) kontinu, jadi masalahnya adalah **regresi**. Random Forest dipilih karena:

- Menangkap hubungan non-linear dan interaksi antarfaktor tanpa asumsi bentuk hubungan.
- Tahan terhadap *outlier* dan skala fitur yang berbeda, tanpa normalisasi.
- Menyediakan *feature importance* untuk penjelasan.
- Cocok untuk jawaban kuesioner ordinal dan data berukuran kecil, dengan *bagging* yang mengurangi *overfitting*.

### 4.2.2 Konfigurasi parameter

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

### 4.2.3 Perbandingan dengan algoritma lain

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

### 4.2.4 M2 — Faktor dominan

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

## 4.3 M3 — Pelatihan Ulang dengan Data Riil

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

## 4.4 M4 — TOPSIS

TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*) menilai setiap alternatif berdasarkan jaraknya ke dua titik acuan: solusi ideal positif (A+) dan solusi ideal negatif (A−). Pada proyek ini **alternatif TOPSIS adalah siswa**. A+ adalah profil siswa **paling urgen**, sedangkan A− profil siswa **paling tidak urgen**. Siswa yang dekat ke A+ dan jauh dari A− mendapat prioritas penanganan lebih tinggi. Implementasi mengikuti notebook `code/EskulSPK2026_Week8_TOPSIS_fix.ipynb` (langkah 3–10) dan berada di `app/spk/topsis.py`.

### 4.4.1 Langkah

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

### 4.4.2 Populasi referensi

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

### 4.4.3 Profil bobot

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

### 4.4.4 Contoh perhitungan (siswa STU01115, profil A)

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

### 4.4.5 Hasil pada populasi referensi (10.000 siswa)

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

## 4.5 Keluaran Fase

| Berkas | Isi |
|---|---|
| `app/models/rf_anxiety_model.joblib` + metadata | model dasar (Kaggle), metrik, populasi referensi TOPSIS (`topsis_reference`) |
| `app/models/model_comparison.json` | perbandingan 5 algoritma |
| `app/models/rf_real_model.joblib` + metadata + `real_summary.json` | model aktif setelah data riil (agregat saja) |
| `app/spk/topsis.py`, `config.py` | implementasi TOPSIS, aturan label, dan profil bobot |


[[PAGEBREAK]]

# 5. Evaluation




---

## 5.1 Kerangka Evaluasi

| Lapis | Pertanyaan | Metode |
|---|---|---|
| Teknis (Data Mining) | Seberapa akurat prediksi skor kecemasan? | MAE, MSE, RMSE, R², perbandingan algoritma, analisis galat |
| Keputusan (SPK) | Apakah rekomendasi stabil dan masuk akal? | Uji sensitivitas bobot, perbandingan profil, contoh kasus |
| Etika | Apakah hasil adil antar kelompok? | MAE dan sebaran rekomendasi per gender |
| Bisnis | Apakah tujuan Fase 1 tercapai? | Kriteria keberhasilan, evaluasi pengguna |

## 5.2 Metrik Regresi

Masalahnya regresi, jadi metrik yang dipakai:

| Metrik | Rumus | Arti |
|---|---|---|
| MAE | (1/n) Σ \|y − ŷ\| | rata-rata selisih absolut, dalam satuan skor (0–10) |
| MSE | (1/n) Σ (y − ŷ)² | menghukum kesalahan besar |
| RMSE | √MSE | seperti MSE, dalam satuan skor |
| R² | 1 − SS_res / SS_tot | porsi variasi target yang dijelaskan model |

### 5.2.1 Model dasar (Kaggle), data uji 2.000 baris

| MAE | MSE | RMSE | R² |
|---|---|---|---|
| **0,7668** | 0,9112 | 0,9546 | **0,6136** |

Rata-rata prediksi meleset ±0,77 poin pada skala 0–10, dan model menjelaskan 61% variasi skor kecemasan. Hasil ini sama persis dengan notebook Colab, yang diverifikasi otomatis di `tests/test_topsis.py`.

### 5.2.2 Analisis galat

- Grafik aktual vs prediksi (halaman Analisis) menunjukkan titik mengikuti garis diagonal. Prediksi untuk skor ekstrem cenderung **ditarik ke tengah**: rentang prediksi 0,37–7,09, sedangkan rentang aktual 0–9,11. Ini sifat umum Random Forest, yang merata-ratakan pohon.
- Konsekuensinya, siswa dengan kecemasan sangat tinggi dapat terprediksi lebih rendah dari sebenarnya. Karena itu aturan pengaman memakai **persentil** (10% prediksi tertinggi), bukan ambang absolut.

### 5.2.3 Perbandingan algoritma

Lihat Fase 4 §2.3. RF setara dengan regresi linear dan gradient boosting (selisih MAE ≤ 0,012), jauh lebih baik dari baseline (MAE 1,237) dan pohon tunggal (MAE 0,867).

### 5.2.4 Pelatihan ulang dan pengujian pada data riil

| Uji | Data | Hasil |
|---|---|---|
| Pemilihan strategi | CV 5-fold × 2 pada 80% data kuesioner | ⟦ISI: MAE CV per strategi⟧ |
| *Holdout* | 20% data kuesioner yang tidak dipakai memilih | ⟦ISI: MAE/RMSE/R² model terpilih vs model Kaggle (S0)⟧ |
| Data baru | respons yang masuk setelah pelatihan (`scripts/evaluate.py` atau unggah di aplikasi) | ⟦ISI⟧ |

Kriteria D4 (Fase 1) tercapai bila MAE model terpilih lebih rendah dari S0 pada *holdout*.

## 5.3 Evaluasi Modul Keputusan (TOPSIS)

### 5.3.1 Kesesuaian dengan notebook

Uji otomatis `tests/test_topsis.py` memastikan aplikasi mereproduksi keluaran notebook Minggu 8: Ci lima baris pertama (mis. 0,319774 dan 0,361205), siswa paling urgen (indeks 15427, Ci 0,852575), nilai A+/A−, dan jumlah label (Belajar 2.774, Chill/Healing 2.688, Konseling 2.000, Olahraga 1.724, Tidur 814). Uji tambahan memeriksa contoh hitung tangan: siswa yang sama dengan A+ mendapat Ci = 1, sama dengan A− mendapat Ci = 0, dan tepat di tengah mendapat Ci = 0,5. Satu siswa yang dinilai sendiri juga harus mendapat Ci dan label yang sama dengan saat dinilai bersama populasinya.

### 5.3.2 Sensitivitas bobot (langkah 13 notebook)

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

### 5.3.3 Perbandingan profil

| Pasangan profil | Spearman ρ peringkat | Kelompok Konseling yang sama | Label sama |
|---|---|---|---|
| A vs B | 0,961 | 89,0% | 95,6% |
| A vs C | 0,941 | 82,8% | 93,1% |
| B vs C | 0,967 | 90,1% | 96,0% |

Tiga cara pembobotan yang sangat berbeda (sama rata, pakar, dan objektif dari data) menghasilkan urutan prioritas yang hampir sama (ρ ≥ 0,94). Artinya, hasil TOPSIS tidak bergantung berlebihan pada pilihan bobot tertentu. Perbedaan terbesar adalah A vs C: 17% kelompok Konseling berbeda, karena profil C hampir hanya melihat *burnout*. Profil A dipertahankan sebagai bawaan karena sesuai notebook dan tidak mengabaikan kriteria mana pun.

### 5.3.4 Contoh kasus

Siswa STU01115 (Fase 4 §4.4) mendapat label **Tidur**. Jam tidurnya 5,2 jam, di bawah kuartil bawah populasi (5,5 jam), sedangkan aktivitas fisik, jam belajar, dan nilainya masih dalam rentang wajar. Ci-nya 0,361 (persentil 48), jadi siswa ini bukan prioritas utama. Hasil ini masuk akal secara domain: masalahnya spesifik (kurang tidur), bukan kecemasan tinggi.

Profil contoh "Risiko tinggi" di aplikasi (prediksi kecemasan 6,63, *burnout* 8, tidur 4,5 jam) mendapat Ci 0,809 (persentil 99,8) dan label **Konseling** di ketiga profil, dengan aturan pengaman aktif. Profil "Risiko rendah" mendapat Ci 0,200 dan label **Chill/Healing**.

## 5.4 Keadilan (*Fairness*)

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

## 5.5 Evaluasi terhadap Tujuan Bisnis

| Tujuan (Fase 1) | Bukti | Status |
|---|---|---|
| Deteksi dini | prediksi skor dari faktor non-gejala; persentil terhadap populasi | tercapai |
| Prioritas siswa | nilai preferensi Ci + unggah banyak siswa + unduh daftar | tercapai |
| Rekomendasi beralasan | jejak aturan label, langkah perhitungan TOPSIS, posisi per kriteria, kalimat alasan, uji sensitivitas | tercapai |
| Sesuai populasi SMA | pelatihan ulang dengan kuesioner | ⟦ISI setelah data riil⟧ |
| Diterima pengguna | Google Form evaluasi (pemahaman, kesesuaian, manfaat, stabilitas, tampilan) | ⟦ISI setelah uji pengguna⟧ |

## 5.6 Keputusan Lanjutan

1. **Lanjut ke deployment** dengan model Kaggle sebagai model awal dan profil A sebagai bawaan.
2. Jalankan pipeline data riil begitu ekspor kuesioner tersedia, lalu perbarui metrik di laporan ini. Populasi referensi TOPSIS ikut beralih ke data riil bila respons ≥ 50.
3. Validasi aturan label dan bobot profil B dengan guru BK atau psikolog, yaitu kesesuaian label pada 20–30 kasus.
4. Pengembangan lanjutan: bobot AHP dari penilaian pakar, segmentasi siswa (*clustering*), dan aturan label yang juga memakai kriteria tekanan finansial dan keluarga.


[[PAGEBREAK]]

# 6. Deployment




---

## 6.1 Rencana Deployment

| Aktivitas CRISP-DM | Wujud pada proyek |
|---|---|
| *Plan deployment* | Aplikasi web **Streamlit** bilingual (ID/EN), di-*hosting* gratis di **Streamlit Community Cloud** dari repositori GitHub |
| *Plan monitoring & maintenance* | Pipeline pelatihan ulang dengan data kuesioner baru; evaluasi pada data baru |
| *Produce final report* | Laporan teknis ini, panduan pengguna, presentasi |
| *Review project* | Bagian 7 |

**Mengapa Streamlit:** antarmuka multi-halaman bawaan, komponen grafik dan tabel yang lengkap, *caching* model, dan *hosting* gratis yang langsung terhubung ke GitHub, sesuai rekomendasi rubrik proyek.

## 6.2 Arsitektur

```
 Pelatihan offline (laptop / Colab)                    Streamlit Community Cloud
 ─────────────────────────────────                     ─────────────────────────────────────────────
 Kaggle 1M ─► 20k sampel ─┐                             streamlit_app.py (navigasi, bahasa, profil bobot)
                          ├─► scripts/train.py ─► models/   │
 Google Form (rahasia) ───┘   kaggle | real |     *.joblib  ├─ Beranda
                              compare              + meta   ├─ Rekomendasi ─► spk/gform.py  (jawaban → fitur)
                                                  (agregat) │                 spk/model.py  (prediksi RF)
                                                            │                 spk/topsis.py (TOPSIS, label, sensitivitas)
                                                            │                 spk/recommend.py, explain.py
                                                            ├─ Analisis    ─► spk/plots.py
                                                            └─ Tentang
```

Prinsipnya: **aplikasi tidak pernah melatih model**. Pelatihan berjalan *offline*. Aplikasi hanya memuat model `.joblib` beserta metadata (fitur, pemetaan gender, populasi referensi TOPSIS, median imputasi, kuantil referensi) lalu melakukan inferensi. *Preprocessing* saat inferensi memakai kode dan nilai yang sama persis dengan saat pelatihan: `gform.derive`, `GENDER_MAP`, `topsis_reference`, dan `impute_medians`.

## 6.3 Struktur Kode

| Berkas | Tanggung jawab |
|---|---|
| `app/streamlit_app.py` | titik masuk, `st.navigation`, sidebar (bahasa, profil bobot, info model, penafian) |
| `app/app_pages/home.py` | masalah, pengguna, alur kerja, tombol mulai |
| `app/app_pages/recommendation.py` | input satu siswa (kuesioner/lanjutan), hasil + alasan + sensitivitas; unggah banyak siswa + evaluasi data baru |
| `app/app_pages/analysis.py` | data, model, TOPSIS, sensitivitas, keadilan |
| `app/app_pages/about.py` | metode, arsitektur, keterbatasan, etika |
| `app/spk/*.py` | logika murni tanpa Streamlit, diuji dengan `pytest` |
| `app/scripts/*.py` | pelatihan, inspeksi kuesioner, evaluasi, data sintetis |
| `app/tests/` | 47 uji otomatis: *parsing* kuesioner, kesamaan dengan notebook TOPSIS, contoh hitung tangan, pelatihan ulang, setiap halaman di kedua bahasa |

## 6.4 Fitur Aplikasi

| Halaman | Fitur | Kaitan rubrik |
|---|---|---|
| Beranda | rumusan masalah, pengguna, alur, metrik model | *Problem formulation* |
| Rekomendasi — satu siswa | mode kuesioner (pertanyaan Google Form) atau 11 nilai fitur; prediksi + persentil; nilai preferensi Ci; label + jejak aturan label; area lain yang perlu perhatian; grafik posisi antara A− dan A+; langkah perhitungan TOPSIS; kalimat alasan; uji sensitivitas per siswa; aturan pengaman | *Implementation*, *Explainability* |
| Rekomendasi — banyak siswa | unggah ekspor Google Form (.csv/.xlsx) atau CSV 11 kolom; kolom pribadi dibuang otomatis; peringkat Ci + label; pilihan populasi referensi atau batch sendiri (seperti notebook); unduh hasil; evaluasi MAE/RMSE/R² bila jawaban Psikologis tersedia | *Implementation*, *Evaluation* |
| Analisis | statistik data Kaggle dan agregat data riil; metrik, aktual vs prediksi, galat, *feature importance*, perbandingan algoritma dan strategi; tabel A+/A−; grafik TOPSIS dari notebook (sebaran Ci, korelasi, 10 teratas/terbawah, radar, sebaran label); stabilitas ±10%/±20%; peta sensitivitas; perbandingan profil; keadilan per gender | *Evaluation & Sensitivity*, *Data & Criteria* |
| Tentang | data, *preprocessing*, pemetaan kuesioner, RF, TOPSIS, keterbatasan, etika | *Algorithm*, *Architecture*, *Ethics* |
| Sidebar | ID/EN, profil bobot A/B/C (sama rata, domain, entropi; hasil langsung berubah), versi model | *Sensitivity* |

## 6.5 Langkah Deployment

1. Pastikan `app/models/` berisi model aktif dan metadata. Setelah data riil dijalankan, tambahkan `rf_real_model.joblib`, metadatanya, dan `real_summary.json`. Data mentah **tidak** ikut di-*commit*.
2. *Push* ke GitHub (repositori privat tim ⟦ISI: nama repositori⟧, cabang `main`).
3. Di share.streamlit.io, pilih *Create app* → repositori → cabang `main` → berkas `app/streamlit_app.py` → Python 3.12. Beri Streamlit akses ke repositori privat.
4. Uji URL publik: setiap halaman dalam ID dan EN, satu penilaian siswa, dan unggah `data/sample_gform.csv`.

Versi pustaka dipatok di `app/requirements.txt` (scikit-learn 1.9.1 sama dengan versi pembuat model) agar berkas `.joblib` dapat dimuat di server.

⟦ISI: URL aplikasi setelah deploy⟧

## 6.6 Pemantauan, Pemeliharaan, Privasi

| Aspek | Mekanisme |
|---|---|
| Kinerja pada data baru | unggah ekspor baru di tab "Banyak siswa" atau jalankan `scripts/evaluate.py`; bandingkan model aktif dengan model Kaggle |
| Pelatihan ulang | jalankan `scripts/train.py --stage real` saat respons bertambah; strategi terbaik dipilih ulang otomatis |
| Versi model | metadata mencatat sumber data, strategi, jumlah baris, dan waktu pelatihan; ditampilkan di sidebar |
| Privasi | tidak ada penyimpanan data di aplikasi; unggahan diproses di memori; kolom pribadi dibuang; unduhan tanpa identitas; repositori privat; sel agregat < 5 orang disembunyikan; laporan berisi contoh jawaban disimpan di folder yang di-*gitignore* |
| Keamanan penggunaan | penafian "bukan diagnosis" di setiap halaman; aturan pengaman rujukan untuk 10% prediksi tertinggi |

## 6.7 Peninjauan Proyek

**Yang berhasil:** integrasi RF → TOPSIS berjalan dari satu siswa hingga 10.000 siswa, dengan hasil identik dengan notebook Minggu 8. Setiap label dapat ditelusuri ke langkah perhitungan TOPSIS dan aturan label. Pipeline data riil siap pakai begitu ekspor tersedia.

**Yang ditambahkan selama deployment:** populasi referensi agar satu siswa dapat dinilai; langkah 13 notebook (analisis sensitivitas bobot); profil bobot domain dan entropi; aturan pengaman.

**Pengembangan lanjutan:** validasi aturan label dan bobot oleh pakar BK (mis. dengan AHP); segmentasi siswa (*clustering*); pengumpulan data berkala (longitudinal).


[[PAGEBREAK]]

# Lampiran Teknis

## A. Repositori dan Aplikasi

| Item | Tautan / lokasi |
|---|---|
| Repositori GitHub | ⟦ISI: URL repositori tim⟧ (privat; akses diberikan kepada penilai) |
| Aplikasi daring | ⟦ISI: URL Streamlit Community Cloud⟧ |
| Notebook Colab | `code/EskulSPK2026_Week8_TOPSIS_fix.ipynb` (Minggu 5–7: tahap sebelumnya) |
| Kode aplikasi | `app/` (lihat `app/README.md`) |

## B. Menjalankan Ulang Pipeline

```
cd app
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-train.txt
python scripts/train.py --stage kaggle --csv data/dataset.csv     # model dasar (MAE 0,7668)
python scripts/train.py --stage compare                           # perbandingan algoritma
python scripts/train.py --stage reference                         # populasi referensi TOPSIS
python scripts/inspect_gform.py data/private/gform_raw.csv        # cek pemetaan kuesioner
python scripts/train.py --stage real --gform data/private/gform_raw.csv
python scripts/evaluate.py --gform data/private/gform_new.csv     # uji data baru
pytest                                                            # uji otomatis
streamlit run streamlit_app.py
```

## C. Versi Pustaka

| Pustaka | Versi |
|---|---|
| Python | 3.12+ |
| scikit-learn | 1.9.1 |
| pandas | 3.0.6 |
| numpy | 2.5.3 |
| streamlit | 1.64.0 |
| matplotlib / seaborn | 3.11.2 / 0.13.2 |
