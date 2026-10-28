# BAB 1. PENDAHULUAN & INTELLIGENCE

## 1.1 Identifikasi Permasalahan

Kesehatan mental remaja adalah masalah yang nyata dan terukur. Organisasi Kesehatan Dunia mencatat bahwa satu dari tujuh remaja berusia 10–19 tahun mengalami gangguan mental, dan kecemasan termasuk penyebab utama kesakitan serta disabilitas pada usia tersebut (World Health Organization, 2025). Di Indonesia, survei I-NAMHS menemukan bahwa sekitar satu dari tiga remaja berusia 10–17 tahun mengalami masalah kesehatan mental dalam 12 bulan terakhir. Gangguan kecemasan adalah jenis yang paling banyak ditemukan, tetapi hanya 2,6% remaja dengan masalah tersebut yang pernah mengakses layanan kesehatan mental atau konseling (Center for Reproductive Health, University of Queensland dan Johns Hopkins Bloomberg School of Public Health, 2022).

Di sekolah, pihak yang paling dekat untuk menangani masalah ini adalah guru Bimbingan dan Konseling (BK). Peraturan menetapkan rasio satu guru BK untuk sekitar 150 siswa (Kementerian Pendidikan dan Kebudayaan, 2014). Dengan beban sebesar itu, penjaringan siswa yang cemas masih bergantung pada pengamatan dan laporan sukarela. Akibatnya muncul tiga masalah:

1. **Kapasitas terbatas.** Guru BK tidak mungkin mengenali kondisi setiap siswa secara rutin.
2. **Reaktif.** Penanganan baru dimulai setelah gejala tampak atau nilai turun.
3. **Subjektif.** Keputusan siswa mana yang didahulukan dan penanganan apa yang diberikan jarang didasarkan pada kriteria tertulis yang dapat diperiksa ulang.

Data menunjukkan bahwa masalah ini dapat dipetakan dari faktor yang mudah ditanyakan. Pada sampel 20.000 baris dataset *Student Mental Health and Burnout* (sharmajicoder, t.t.), skor kecemasan berkorelasi kuat dengan tingkat stres (r = 0,761) dan *burnout* (r = 0,674), berkorelasi sedang dengan tekanan finansial (r = 0,360), tekanan ujian (r = 0,351), jam belajar (r = 0,272), dan ekspektasi keluarga (r = 0,260), serta berkorelasi negatif dengan jam tidur (r = −0,205) dan aktivitas fisik (r = −0,122). Penelitian terdahulu juga menunjukkan bahwa *machine learning* dapat mengenali kecemasan dari data kuesioner (Bhatnagar, Agarwal dan Sharma, 2023; Wang *et al.*, 2025), sementara TOPSIS telah dipakai untuk mengurutkan siswa penerima layanan BK (Widhiyanti, Candiasa dan Aryanto, 2021). Belum ada alat yang menggabungkan perkiraan tingkat kecemasan, urutan prioritas, dan rekomendasi penanganan.

Rumusan masalah yang dicari solusinya:

1. Bagaimana memperkirakan tingkat kecemasan siswa dari faktor gaya hidup dan akademik?
2. Siswa mana yang perlu ditangani lebih dahulu, dengan dasar yang terukur dan dapat ditelusuri?
3. Bentuk penanganan apa yang paling sesuai untuk setiap siswa, beserta alasannya?

## 1.2 Aktivitas Fase Intelligence

Dalam model pengambilan keputusan Simon, fase *intelligence* adalah tahap mengamati lingkungan untuk menemukan kondisi yang memerlukan keputusan dan merumuskan masalahnya (Simon, 1960; Turban, Sharda dan Delen, 2011). Aktivitas kelompok pada fase ini dirangkum pada Tabel 1.

Tabel 1. Aktivitas fase Intelligence

| No | Aktivitas | Cara | Hasil |
|---|---|---|---|
| 1 | Brainstorming dan pembagian tugas | Diskusi kelompok, pembuatan logbook | Rencana kerja dan pembagian tugas |
| 2 | Studi literatur masalah | Menelaah laporan WHO, survei I-NAMHS, regulasi BK, penelitian prediksi kecemasan dan SPK BK | Bukti bahwa kecemasan remaja tinggi dan layanan terbatas |
| 3 | Perumusan masalah dan tujuan | Dokumen *business understanding* (Minggu 2) | Tiga rumusan masalah, delapan kriteria, lima label penanganan |
| 4 | Penelusuran data sekunder | Mencari dataset publik di Kaggle yang memuat faktor pemicu dan skor kecemasan | Dataset 1 juta baris; diambil sampel 20.000 baris |
| 5 | Penyusunan instrumen data primer | Kuesioner Google Form untuk siswa SMA (±50 butir) | Kuesioner dan pemetaan jawaban ke 11 fitur model |
| 6 | Analisis data eksploratif | Statistik deskriptif, korelasi, cek kualitas data (Minggu 3) | Faktor dominan dan kolom yang harus dikeluarkan (*leakage*) |
| 7 | Kategorisasi masalah dan pengguna | Analisis karakteristik keputusan | Masalah semi-terstruktur; pengguna utama guru BK |

## 1.3 Pengumpulan dan Analisis Data

Proyek memakai dua sumber data (Tabel 2). Data Kaggle besar dan lengkap sehingga cocok untuk melatih model awal, tetapi populasinya mahasiswa. Data kuesioner sesuai dengan sasaran (siswa SMA), tetapi jumlahnya kecil. Karena itu, model dilatih lebih dulu dengan data Kaggle, lalu disiapkan untuk dilatih ulang dengan data kuesioner.

Tabel 2. Sumber data

| Aspek | Data sekunder (Kaggle) | Data primer (kuesioner) |
|---|---|---|
| Sumber | Kaggle `sharmajicoder/student-mental-health-and-burnout` | Google Form yang disebarkan kelompok kepada siswa SMA |
| Cara memperoleh | Unduh dengan `kagglehub`, sampel acak 2% (`random_state` = 42) | Penyebaran tautan melalui sekolah, media sosial, dan teman |
| Jumlah data | 1.000.000 baris × 20 kolom; dipakai 20.000 baris | ⟦ISI: jumlah respons valid⟧ baris × ±50 kolom |
| Jenis data | Numerik kontinu dan kategorikal | Pilihan rentang, skala Likert 5 titik, isian angka |
| Populasi | Mahasiswa usia 17–29 tahun | Siswa SMA |
| Peran | Pralatih model; 10.000 baris menjadi populasi referensi TOPSIS | Pelatihan ulang dan pengujian model |
| Kerahasiaan | Publik | Rahasia; tidak masuk repositori; data pribadi dibuang |

Dari 20 kolom Kaggle, dipakai 11 fitur dan satu target (Tabel 3). Sampel tidak memiliki nilai hilang maupun duplikat. Empat kolom hasil (`mental_health_index`, `depression_score`, `dropout_risk`, `risk_level`) dikeluarkan karena merupakan turunan langsung kondisi mental sehingga menimbulkan *label leakage*. Kolom `social_support`, `screen_time`, `internet_usage`, dan `academic_year` tidak dipakai.

Tabel 3. Variabel yang dipakai (data Kaggle, 20.000 baris)

| Variabel | Arti | Rata-rata | Min | Maks | Peran |
|---|---|---|---|---|---|
| age | usia (tahun) | 23,01 | 17 | 29 | fitur |
| gender | jenis kelamin | Female 9.632 · Male 9.561 · Other 807 | | | fitur |
| study_hours_per_day | jam belajar per hari | 5,03 | 0,00 | 13,23 | fitur + kriteria C1 |
| academic_performance | nilai rata-rata (0–100) | 71,10 | 47,56 | 92,89 | fitur + kriteria C2 |
| exam_pressure | tekanan ujian (1–10) | 6,01 | 1,00 | 10,00 | fitur |
| stress_level | tingkat stres (0–10) | 4,27 | 0,00 | 10,00 | fitur |
| sleep_hours | jam tidur per malam | 6,50 | 3,00 | 10,00 | fitur + kriteria C4 |
| physical_activity | hari olahraga per minggu | 3,02 | 0,00 | 7,00 | fitur + kriteria C5 |
| financial_stress | tekanan finansial (0–10) | 5,00 | 0,00 | 10,00 | fitur + kriteria C6 |
| family_expectation | ekspektasi keluarga (0–10) | 6,00 | 0,00 | 10,00 | fitur + kriteria C7 |
| burnout_score | skor kelelahan (0–10) | 1,79 | 0,00 | 9,85 | fitur + kriteria C8 |
| **anxiety_score** | skor kecemasan (0–10) | 3,01 | 0,00 | 9,11 | **target**; prediksinya menjadi kriteria C3 |

Kuesioner berisi butir tentang identitas, kebiasaan belajar, tidur, nilai rapor, media sosial, tuntutan dan tekanan, aktivitas fisik, kegiatan di luar sekolah, kelelahan, pertemanan, butir psikologis, dan pola makan. Lima butir psikologis (gugup atau cemas, sulit mengendalikan khawatir, konsentrasi, pikiran terganggu, sulit menyelesaikan tugas) mengadaptasi pendekatan skrining GAD-7 (Spitzer *et al.*, 2006) dan hanya dipakai untuk membentuk label skor kecemasan. Jawaban lain diubah menjadi 11 fitur berskala sama dengan data Kaggle oleh modul `spk/gform.py`. Data kuesioner sudah dibersihkan pada Minggu 4; statistiknya: ⟦ISI dari `app/models/real_summary.json` setelah pipeline dijalankan⟧.

Data dipakai untuk memahami masalah dengan tiga cara: (1) korelasi menunjukkan faktor yang paling berkaitan dengan kecemasan, sehingga menjadi dasar kriteria SPK; (2) 10.000 baris sampel model menjadi populasi referensi TOPSIS, yaitu sumber norma vektor, solusi ideal, kuartil, dan ambang Konseling; dan (3) model yang dilatih pada data ini menghasilkan prediksi kecemasan yang menjadi salah satu kriteria keputusan.

## 1.4 Kategorisasi Permasalahan

Tabel 4. Kategorisasi permasalahan

| Dimensi | Kategori | Alasan |
|---|---|---|
| Struktur keputusan | Semi-terstruktur | Sebagian dapat dihitung (prediksi, nilai preferensi), sebagian tetap memerlukan penilaian guru BK dan tenaga profesional (Gorry dan Scott Morton, 1971) |
| Tingkat keputusan | Operasional | Keputusan rutin per siswa atau per kelas, berulang setiap periode skrining |
| Jenis masalah data mining | Prediksi (regresi, *supervised*) | Target skor kecemasan bernilai kontinu 0–10 |
| Jenis masalah keputusan | Multikriteria: pemeringkatan dan klasifikasi tindakan | Delapan kriteria dipertimbangkan bersamaan untuk mengurutkan siswa, lalu setiap siswa diberi satu dari lima label penanganan |
| Sifat data | Kuantitatif, *self-report*, *cross-sectional* | Kuesioner sekali isi; rawan bias jawaban |
| Risiko | Tinggi (kesehatan mental) | Perlu penjelasan, aturan pengaman, dan keputusan akhir oleh manusia |

Pola masalahnya adalah gabungan **diagnosis** dan **preskripsi**: data mining menjawab seberapa tinggi indikasi kecemasan, sedangkan SPK menjawab siapa yang ditangani lebih dulu dan penanganan apa yang sesuai.

## 1.5 Identifikasi Pengguna SPK

Tabel 5. Pengguna SPK dan keputusan yang dibuat

| Pengguna | Peran | Kebutuhan | Keputusan yang dibuat |
|---|---|---|---|
| Guru BK | Pengguna utama | Skrining cepat banyak siswa, urutan prioritas, alasan rekomendasi | Siswa mana dipanggil lebih dulu; program penanganan apa yang diberikan |
| Wali kelas / kepala sekolah | Pengguna hasil | Ringkasan kondisi kelas dan sekolah | Alokasi waktu BK dan program sekolah |
| Siswa dan orang tua | Penerima rekomendasi | Penjelasan yang mudah dipahami dan menjaga privasi | Menjalankan program penanganan |
| Psikolog / layanan kesehatan jiwa | Pihak rujukan | Daftar siswa berisiko tinggi | Menerima rujukan dari aturan pengaman |

## 1.6 Formulasi Tujuan SPK

SPK ini dikembangkan untuk membantu guru BK:

1. **Mendeteksi dini** siswa dengan indikasi kecemasan tinggi dari data kuesioner, tanpa menanyakan gejala secara langsung.
2. **Menyusun prioritas** siswa yang ditangani lebih dulu berdasarkan kedekatannya dengan profil siswa paling urgen.
3. **Merekomendasikan bentuk penanganan** dari lima label, lengkap dengan alasan dan langkah perhitungannya.

Sistem ini adalah alat bantu skrining dan pendukung keputusan, **bukan alat diagnosis klinis**. Keputusan akhir tetap pada guru BK dan tenaga profesional.

[[PAGEBREAK]]

# BAB 2. PERANCANGAN

## 2.1 Model Permasalahan

Model permasalahan menghubungkan input siswa, model data mining, model keputusan, dan keluaran (Gambar 1).

- **Variabel input:** 11 fitur profil siswa (Tabel 3) dari kuesioner, isian nilai, atau berkas CSV. Parameter keputusan: profil bobot, statistik populasi referensi (norma, min, maks, Q1, Q3, ambang persentil 80), dan ambang aturan pengaman.
- **Proses prediksi:** *Random Forest Regressor* memetakan 11 fitur ke prediksi skor kecemasan ŷ = f(x₁, …, x₁₁) pada skala 0–10.
- **Hubungan antarvariabel:** ŷ menjadi kriteria C3. Tujuh fitur lain langsung menjadi kriteria C1–C2 dan C4–C8. Tekanan ujian, tingkat stres, usia, dan gender hanya memengaruhi keputusan melalui ŷ.
- **Proses rekomendasi:** delapan kriteria diolah dengan TOPSIS menjadi nilai preferensi Cᵢ, yaitu kedekatan siswa dengan profil paling urgen. Cᵢ mengurutkan siswa (keputusan 1). Aturan label kemudian memberi satu dari lima penanganan (keputusan 2).
- **Output:** prediksi dan persentil kecemasan, Cᵢ dan peringkatnya, label penanganan beserta area lain yang perlu diperhatikan, langkah perhitungan, uji sensitivitas, dan rekomendasi akhir setelah aturan pengaman.

![Gambar 1. Diagram arsitektur alur input → model → output → rekomendasi](figures/gambar_alur.png)

## 2.2 Kandidat Model Data Mining

Target skor kecemasan bernilai kontinu, sehingga kandidat yang dibandingkan adalah algoritma regresi (Tabel 6).

Tabel 6. Kandidat algoritma data mining

| Algoritma | Prinsip | Kelebihan | Kekurangan | Alasan dipertimbangkan |
|---|---|---|---|---|
| Baseline rata-rata | Selalu menebak rata-rata data latih | Batas bawah pembanding | Tidak belajar dari fitur | Model lain harus jauh lebih baik |
| Regresi linear | Kombinasi linear fitur | Mudah ditafsirkan, cepat | Tidak menangkap hubungan non-linear | Pembanding sederhana yang kuat |
| Decision Tree | Aturan if–then bertingkat | Mudah dijelaskan | Mudah *overfitting* | Model tunggal yang mudah dibaca |
| Random Forest | Rata-rata banyak pohon dari sampel *bootstrap* (Breiman, 2001) | Tahan pencilan, non-linear, ada *feature importance*, bisa *warm start* | Kurang transparan dibanding pohon tunggal | Terbaik pada penelitian kecemasan terdahulu (Bhatnagar, Agarwal dan Sharma, 2023; Wang *et al.*, 2025) |
| Gradient Boosting | Pohon dibangun berurutan untuk memperbaiki galat (Friedman, 2001) | Akurasi tinggi | Lebih sensitif terhadap parameter, lebih lambat | Pesaing *ensemble* yang kuat |

## 2.3 Kriteria Pemilihan Model Data Mining

*Accuracy*, *precision*, *recall*, dan *F1-score* adalah metrik klasifikasi. Karena target proyek ini kontinu, dipakai metrik regresi yang setara:

- **MAE** = (1/n) Σ |y − ŷ|, rata-rata selisih dalam satuan skor. Ini metrik utama karena mudah dipahami guru BK (Chai dan Draxler, 2014).
- **RMSE** = √((1/n) Σ (y − ŷ)²), lebih menghukum kesalahan besar.
- **R²** = 1 − SS_res / SS_tot, porsi variasi skor yang dijelaskan model.
- **Interpretabilitas**, waktu latih, dan kemampuan dilatih ulang dengan data riil.

Semua algoritma dilatih pada data latih yang sama (8.000 baris) dengan validasi silang 5-*fold*, lalu diuji pada data uji yang sama (2.000 baris) dengan scikit-learn (Pedregosa *et al.*, 2011). Hasilnya pada Tabel 7.

Tabel 7. Perbandingan performa model (data Kaggle)

| Algoritma | MAE CV | RMSE CV | R² CV | MAE uji | R² uji | Waktu latih (s) | Interpretabilitas |
|---|---|---|---|---|---|---|---|
| Baseline rata-rata | 1,2238 | 1,5134 | −0,0010 | 1,2370 | −0,0024 | 0,004 | – |
| Regresi linear | **0,7684** | **0,9549** | **0,6014** | **0,7548** | **0,6245** | 0,003 | tinggi |
| Decision Tree (kedalaman 10) | 0,8814 | 1,1127 | 0,4583 | 0,8672 | 0,4955 | 0,027 | tinggi |
| Gradient Boosting | 0,7728 | 0,9616 | 0,5958 | 0,7667 | 0,6155 | 1,088 | sedang |
| **Random Forest (dipakai)** | 0,7790 | 0,9663 | 0,5918 | 0,7668 | 0,6136 | 0,282 | sedang (*feature importance*) |

Regresi linear sedikit lebih akurat pada data Kaggle (selisih MAE sekitar 0,01 poin pada skala 0–10) karena hubungan pada data tersebut hampir linear. Random Forest tetap dipilih karena (1) kinerjanya setara dan jauh lebih baik dari baseline maupun pohon tunggal; (2) data kuesioner riil berbentuk ordinal dan tidak dijamin linear; (3) strategi pelatihan ulang *warm start* membutuhkan *ensemble* pohon; dan (4) *feature importance*-nya masuk akal, yaitu tingkat stres (0,43) dan *burnout* (0,30) paling berpengaruh.

## 2.4 Alternatif Tindakan

Alternatif tindakan disusun dari hasil model dan faktor yang dapat diubah (Tabel 8). Dalam TOPSIS, alternatif yang diurutkan adalah **siswa**. Bentuk tindakan untuk setiap siswa ditentukan oleh aturan label yang diperiksa berurutan A1 → A5.

Tabel 8. Alternatif tindakan

| Kode | Tindakan | Syarat (diperiksa berurutan) | Uraian tindakan |
|---|---|---|---|
| A1 | Konseling | Cᵢ di 20% teratas populasi referensi (Cᵢ ≥ persentil 80) | Konseling individual dengan guru BK; rujukan profesional bila perlu |
| A2 | Olahraga | hari olahraga < kuartil bawah (Q1) | Program aktivitas fisik terjadwal |
| A3 | Belajar | jam belajar > Q3 atau nilai rapor < Q1 | Pelatihan manajemen waktu dan strategi belajar |
| A4 | Tidur | jam tidur < Q1 | Program perbaikan pola tidur (*sleep hygiene*) |
| A5 | Chill/Healing | tidak ada syarat di atas yang terpenuhi | Relaksasi dan *wellness* umum (prioritas rendah) |

Hasil model data mining masuk ke tindakan melalui Cᵢ: prediksi kecemasan adalah salah satu kriteria TOPSIS, sehingga siswa dengan prediksi tinggi lebih mungkin masuk kelompok Konseling.

## 2.5 Kriteria dan Parameter Pengambilan Keputusan

Delapan kriteria diturunkan dari faktor yang berkorelasi dengan kecemasan dan dari keluaran model (Tabel 9). Urutannya sama dengan notebook kelompok. **Benefit** berarti makin tinggi makin urgen, sedangkan **cost** berarti makin rendah makin urgen.

Tabel 9. Kriteria keputusan

| Kode | Kriteria | Definisi dan satuan | Jenis | Dasar penetapan |
|---|---|---|---|---|
| C1 | Jam belajar | jam per hari | benefit | korelasi +0,272 |
| C2 | Nilai rapor | rata-rata 0–100 | cost | kesulitan akademik memicu kecemasan |
| C3 | Prediksi kecemasan | keluaran Random Forest, 0–10 | benefit | inti masalah yang ditangani |
| C4 | Jam tidur | jam per malam | cost | korelasi −0,205 |
| C5 | Aktivitas fisik | hari olahraga per minggu | cost | korelasi −0,122 |
| C6 | Tekanan finansial | skala 0–10 | benefit | korelasi +0,360 |
| C7 | Ekspektasi keluarga | skala 0–10 | benefit | korelasi +0,260 |
| C8 | *Burnout* | skala 0–10 | benefit | korelasi +0,674 |

Bobot kriteria disusun dalam tiga profil (Tabel 10). **Profil A** memberi bobot sama 1/8, sesuai notebook kelompok, karena prioritas awal sebaiknya netral sebelum ada penilaian pakar. **Profil B** disusun dari pertimbangan tim: prediksi kecemasan diberi bobot terbesar karena itulah kondisi yang disaring, lalu *burnout* dan jam tidur, sedangkan nilai rapor terkecil karena nilai rendah bisa disebabkan banyak hal lain. **Profil C** dihitung secara objektif dengan metode entropi dari populasi referensi (Hwang dan Yoon, 1981): kriteria yang sebarannya paling tidak merata (di sini *burnout*) mendapat bobot terbesar. Profil A dipakai secara default; profil B dan C dipakai untuk uji sensitivitas. Parameter lain adalah ambang Konseling (persentil 80 Cᵢ populasi referensi), kuartil Q1/Q3 untuk aturan label, dan ambang aturan pengaman (persentil 90 prediksi kecemasan).

Tabel 10. Profil bobot kriteria dan ambang Konseling

[[WIDTHS 8,8,8,8,8,8,8,8,8,10,18 size=17]]
{{TAB_W}}

## 2.6 Pemilihan Metode MCDM

Lima metode MCDM dibandingkan terhadap karakteristik masalah (Tabel 11).

Tabel 11. Perbandingan metode MCDM

| Metode | Prinsip | Kebutuhan | Kecocokan dengan masalah |
|---|---|---|---|
| SAW | Jumlah bobot × nilai ternormalisasi | Bobot, matriks keputusan | Sederhana, tetapi hanya menilai jarak dari nilai terbaik dan tidak mempertimbangkan kondisi terburuk |
| SMART (Edwards dan Barron, 1994) | Utilitas min–maks × bobot langsung | Bobot, batas min–maks | Transparan, tetapi skornya penjumlahan linear sehingga kriteria yang sangat buruk dapat tertutup kriteria lain |
| AHP (Saaty, 1980) | Perbandingan berpasangan dan rasio konsistensi | Penilaian ahli 28 pasang kriteria | Butuh panel ahli dan uji konsistensi; belum tersedia |
| PROMETHEE (Brans dan Vincke, 1985) | Fungsi preferensi dan aliran *outranking* | Fungsi dan ambang preferensi tiap kriteria | Parameter sulit dijelaskan kepada guru BK |
| **TOPSIS** (Hwang dan Yoon, 1981) | Jarak ke solusi ideal positif dan negatif | Bobot, matriks keputusan | **Dipilih** |

TOPSIS dipilih karena:

1. **Sesuai dengan pertanyaan prioritas.** Cᵢ mengukur seberapa dekat seorang siswa dengan profil siswa paling urgen (A⁺) sekaligus seberapa jauh dari profil paling aman (A⁻). Ini langsung menjawab "siapa ditangani lebih dulu".
2. **Hasil mudah ditafsirkan.** Cᵢ bernilai 0–1, sehingga ambang "20% teratas" dapat ditetapkan sebagai persentil populasi.
3. **Skala kriteria yang berbeda tetap sebanding.** Normalisasi vektor membuat nilai rapor (0–100) dapat digabung dengan skor 0–10.
4. **Teruji di bidang yang dekat.** TOPSIS dipakai luas (Behzadian *et al.*, 2012), termasuk untuk prioritas layanan BK (Widhiyanti, Candiasa dan Aryanto, 2021) dan pemilihan layanan kesehatan mental mahasiswa (Xu, 2026).
5. **Kelemahannya dapat diatasi.** TOPSIS biasa rentan *rank reversal*: urutan dapat berubah ketika alternatif ditambah (García-Cascales dan Lamata, 2012). Aplikasi menyimpan norma, solusi ideal, dan ambang dari populasi referensi 10.000 siswa, sehingga satu siswa dapat dinilai sendiri dan hasilnya tidak berubah oleh siswa lain.
6. **Tidak memerlukan panel ahli pada tahap awal.** Bobot dapat disempurnakan bersama pakar psikologi dan guru BK kemudian, dan sudah diuji dengan analisis sensitivitas.

## 2.7 Rancangan Validasi

Tabel 12. Rancangan validasi model data mining dan model keputusan

| Objek | Uji | Cara | Target |
|---|---|---|---|
| Model data mining | *Holdout* | Data dibagi 80% latih dan 20% uji | MAE < baseline; R² ≥ 0,60 |
| Model data mining | Validasi silang | 5-*fold* CV untuk membandingkan algoritma | Selisih MAE antaralgoritma kecil |
| Model data mining | Data riil | 7 strategi latih ulang dibandingkan dengan CV berulang; terbaik diuji pada *holdout* kuesioner | MAE lebih rendah dari model Kaggle tanpa latih ulang |
| Model keputusan | Replikasi notebook | Uji otomatis membandingkan aplikasi dengan keluaran notebook (Cᵢ, A⁺/A⁻, jumlah label) | Identik |
| Model keputusan | Replikasi spreadsheet | Spreadsheet menghitung ulang TOPSIS dengan rumus lalu dibandingkan dengan keluaran aplikasi | Selisih < 10⁻⁹; label sama |
| Model keputusan | Sensitivitas per kriteria | Bobot satu kriteria diubah ±10% dan ±20%, lalu dinormalisasi ulang | Perubahan label kecil |
| Model keputusan | Stabilitas menyeluruh | Semua bobot diacak ±10% sebanyak 100 kali | ≥ 90% label tetap |
| Model keputusan | Aturan pengaman dan keadilan | Siswa di atas persentil 90 selalu dirujuk; MAE dan sebaran label per gender | 100% dirujuk; selisih kecil |
| Kebergunaan | Uji pengguna | Google Form 5 pertanyaan skala 1–5 untuk guru BK dan siswa | Rata-rata ≥ 4 |

[[PAGEBREAK]]

# BAB 3. BUKTI PERHITUNGAN & PEMAHAMAN MODEL SPK

## 3.1 Tautan File Spreadsheet dan README

| Berkas | Isi | Tautan |
|---|---|---|
| `Spreadsheet_UTS.xlsx` | Perhitungan TOPSIS lengkap dengan rumus Excel (14 sheet) | ⟦ISI: tautan Google Drive⟧ |
| `README.md` | Judul, identitas kelompok, metode, alasan, rumus, tahapan, arti kriteria, interpretasi | ⟦ISI: tautan Google Drive⟧ |
| Repositori kode | Aplikasi dan skrip pembuat spreadsheet (`deliverables/build/build_uts_xlsx.py`) | https://github.com/UKRIDA-Developer-Team/SPK-DM-TOPSIS-Anxiety-Value-Measurement (privat) |

## 3.2 Formulasi Matematis MCDM

Notasi: i = siswa (i = 1..m), j = kriteria (j = 1..8), x_ij = nilai siswa i pada kriteria j, w_j = bobot kriteria j (Σ w_j = 1). Norma, min, maks, Q1, dan Q3 berasal dari populasi referensi 10.000 siswa.

1. **Normalisasi vektor:** r_ij = x_ij / √(Σ_i x_ij²). Untuk siswa baru, x_ij lebih dulu dibatasi ke rentang [min_j, maks_j] referensi.
2. **Matriks ternormalisasi terbobot:** v_ij = w_j · r_ij.
3. **Solusi ideal positif** (siswa paling urgen): A⁺_j = maks_i v_ij untuk kriteria benefit dan min_i v_ij untuk kriteria cost.
4. **Solusi ideal negatif** (siswa paling tidak urgen): A⁻_j = min_i v_ij untuk benefit dan maks_i v_ij untuk cost.
5. **Jarak Euclidean:** D⁺ᵢ = √(Σ_j (v_ij − A⁺_j)²) dan D⁻ᵢ = √(Σ_j (v_ij − A⁻_j)²).
6. **Nilai preferensi:** Cᵢ = D⁻ᵢ / (D⁺ᵢ + D⁻ᵢ), dengan 0 ≤ Cᵢ ≤ 1. Siswa diurutkan dari Cᵢ terbesar.
7. **Aturan label:** jika Cᵢ ≥ P80 (persentil 80 Cᵢ populasi) maka Konseling; jika tidak, olahraga < Q1 → Olahraga; jam belajar > Q3 atau nilai < Q1 → Belajar; tidur < Q1 → Tidur; selain itu Chill/Healing.
8. **Aturan pengaman:** jika persentil prediksi kecemasan siswa ≥ 90, rekomendasi akhir = Konseling + rujukan profesional.
9. **Sensitivitas:** bobot kriteria c diubah dengan faktor (1 + d) lalu dinormalisasi ulang: w'_j = w_j (1 + d·[j = c]) / (1 + w_c d). Karena v dan A± sebanding dengan w, D⁺' = √(Σ_j w'_j² (r_ij − a⁺_j)²) dengan a⁺_j = A⁺_j / w_j.

Karena w_j dan norma bernilai positif, maks_i v_ij = w_j · maks_j / norma_j. Solusi ideal dari populasi referensi karena itu dapat ditulis langsung dari statistik referensi, dan hasilnya sama dengan notebook yang menghitung maks/min kolom v dari 10.000 siswa.

## 3.3 Implementasi Perhitungan Spreadsheet

Spreadsheet mereplikasi modul `app/spk/topsis.py` untuk 10 siswa: dua contoh profil di aplikasi (S01 risiko tinggi, S02 risiko rendah) dan delapan baris populasi notebook yang dipilih agar kelima label muncul. Lima di antaranya (S03–S07) adalah baris pertama yang dicetak notebook kelompok pada langkah 9. Nilai yang diketik hanya data siswa, prediksi Random Forest (C3) dan persentilnya, statistik populasi referensi, bobot, ambang Konseling, dan hasil aplikasi untuk pembanding. Semua langkah TOPSIS memakai rumus (Tabel 13). Teks biru menandai input, teks hitam rumus, teks hijau rumus antar-sheet, dan sel kuning pilihan yang boleh diubah.

Tabel 13. Isi sheet dan contoh rumus

| Sheet | Isi | Contoh rumus |
|---|---|---|
| Kriteria | C1–C8, jenis, norma, min, maks, Q1, Q3 referensi | `=COUNTA(A5:A12)` |
| Alternatif | Lima label penanganan dan syaratnya | – |
| Bobot | Profil A (rumus 1/8), B, C, bobot aktif, ambang Konseling | `=INDEX(C6:C8,MATCH($C$3,$A$6:$A$8,0))` |
| Data | 11 fitur, prediksi RF, persentil, skor aktual | `=SUMPRODUCT(ABS(N7:N14-P7:P14))/COUNT(P7:P14)` |
| MatriksKeputusan | x_ij siswa × kriteria | `=Data!E5` |
| Normalisasi | r_ij | `=MIN(MAX(MatriksKeputusan!B12,B$8),B$9)/B$7` |
| Terbobot | v_ij | `=B$10*Normalisasi!B12` |
| SolusiIdeal | A⁺ dan A⁻ | `=IF(B$6="benefit",B12,B11)` |
| JarakPreferensi | D⁺, D⁻, Cᵢ, peringkat, urutan | `=SQRT(SUMPRODUCT((Terbobot!$B12:$I12-SolusiIdeal!$B$14:$I$14)^2))`; `=C12/(B12+C12)` |
| Label | Syarat A1–A5, label, area lain | `=IF(C12,INDEX(Alternatif!$C$5:$C$9,1),IF(D12,…))` |
| StudiKasus | Langkah hitung satu siswa dan uji sensitivitas 32 skenario | `=SQRT(SUMPRODUCT(w'^2,(r-a+)^2))` |
| Rekomendasi | Aturan pengaman, rekomendasi akhir, interpretasi, rekap | `=IF(E6>=$C$3,"YA","tidak")` |
| Validasi | Perbandingan dengan keluaran aplikasi | `=IF(AND(MAX(D6:F6)<1E-9,G6=H6),"COCOK","BEDA")` |

## 3.4 Matriks Keputusan

Matriks keputusan X memuat nilai 10 siswa pada delapan kriteria (Tabel 14). Statistik populasi referensi untuk normalisasi dan aturan label ada pada Tabel 15.

Tabel 14. Matriks keputusan X (x_ij)

{{TAB_X}}

Tabel 15. Jenis kriteria dan statistik populasi referensi (10.000 siswa)

{{TAB_REF}}

Hasil normalisasi vektor ada pada Tabel 16. Contoh S01 pada C4 jam tidur: r = 4,5000 / 666,5773 = 0,006751. Contoh S01 pada C3 prediksi kecemasan: r = 6,6264 / 322,0824 = 0,020574.

Tabel 16. Matriks ternormalisasi R (r_ij)

[[WIDTHS 7,11.6,11.6,11.6,11.6,11.6,11.6,11.6,11.6 size=17]]
{{TAB_R}}

Dengan bobot profil A (0,125), matriks terbobot V adalah 0,125 × R (Tabel 17). Contoh S01 pada C4: v = 0,125 × 0,006751 = 0,000844.

Tabel 17. Matriks ternormalisasi terbobot V (v_ij, profil A)

[[WIDTHS 7,11.6,11.6,11.6,11.6,11.6,11.6,11.6,11.6 size=17]]
{{TAB_V}}

## 3.5 Proses Ranking Alternatif

**Solusi ideal.** Tabel 18 memuat A⁺ dan A⁻ profil A. Nilai ini sama dengan keluaran notebook kelompok pada langkah 7. Contoh C4 jam tidur (cost): A⁺ = 0,125 × 3,0000 / 666,5773 = 0,000563 dan A⁻ = 0,125 × 10,0000 / 666,5773 = 0,001875.

Tabel 18. Solusi ideal positif A⁺ dan negatif A⁻ (profil A)

[[WIDTHS 10,11.25,11.25,11.25,11.25,11.25,11.25,11.25,11.25 size=17]]
{{TAB_IDEAL}}

**Keputusan 1: prioritas siswa.** Jarak setiap siswa ke kedua solusi ideal dan nilai preferensinya ada pada Tabel 19, diurutkan dari Cᵢ terbesar.

Tabel 19. Jarak D⁺, D⁻, nilai preferensi Cᵢ, dan peringkat prioritas (profil A)

{{TAB_D}}

**Keputusan 2: label penanganan.** Tabel 20 memeriksa syarat A1–A5 untuk setiap siswa. Ambang Konseling profil A adalah 0,457786, sedangkan Q1 olahraga = 1,99 hari, Q3 jam belajar = 6,34 jam, Q1 nilai = 67,15, dan Q1 tidur = 5,48 jam.

Tabel 20. Pemeriksaan aturan label (profil A)

[[WIDTHS 7,12,10,12,15,10,15,19 size=17]]
{{TAB_LABEL}}

**Studi kasus S01 (profil risiko tinggi).** Tabel 21 menunjukkan langkah perhitungan S01 per kriteria, sama dengan tabel "Langkah perhitungan TOPSIS" di aplikasi. Gambar 2 memperlihatkan kriteria mana yang paling menentukan jaraknya.

Tabel 21. Langkah perhitungan TOPSIS siswa S01 (profil A, w = 0,125; B = benefit, C = cost)

[[WIDTHS 19,8,10,10,10,10,10,11.5,11.5 size=16]]
{{TAB_S01}}

![Gambar 2. Kuadrat jarak per kriteria siswa S01 ke A⁺ dan A⁻ (profil A)](figures/gambar_jarak_s01.png)

S01 sangat dekat dengan A⁺ (D⁺ = 0,001507) dan jauh dari A⁻ (D⁻ = 0,006373), sehingga Cᵢ = 0,808786, lebih tinggi dari ambang Konseling. Penyumbang D⁻ terbesar adalah *burnout* (8,0), prediksi kecemasan (6,63), dan olahraga yang hampir tidak pernah (0,5 hari per minggu). S01 juga memenuhi syarat Olahraga, Belajar, dan Tidur, sehingga ketiganya ditampilkan sebagai area lain yang perlu diperhatikan. Uji sensitivitas pada sheet StudiKasus menunjukkan label S01 tetap pada 32 dari 32 skenario perubahan bobot ±10% dan ±20%, sama dengan tabel sensitivitas aplikasi. Sebagai pembanding, S09 (Cᵢ = 0,447581) hanya 0,010 di bawah ambang Konseling, sehingga labelnya berubah menjadi Konseling pada 1 dari 32 skenario dan juga pada profil bobot C.

## 3.6 Interpretasi Hasil

Hasil ranking dipakai guru BK dengan tiga langkah:

1. **Urutan penanganan.** Siswa dipanggil sesuai peringkat Cᵢ (Tabel 19). S01 (Cᵢ = 0,8088) ditangani pertama, diikuti S10 (0,5079) dan S09 (0,4476). S02 (0,2002) berada di urutan terakhir.
2. **Bentuk penanganan.** Setiap siswa mendapat program sesuai labelnya (Tabel 20). S10 masuk Konseling karena Cᵢ di 20% teratas, dan juga kurang tidur. S09 mendapat program Belajar, tetapi karena Cᵢ-nya dekat ambang Konseling, guru BK sebaiknya juga mempertimbangkan konseling.
3. **Aturan pengaman.** Prediksi kecemasan S01 (6,63) lebih tinggi dari 99,7% populasi referensi, melewati persentil 90. Rekomendasi akhirnya menjadi **Konseling dan rujukan profesional**, sehingga siswa berisiko tinggi tidak hanya diberi program ringan.

Tabel 22. Rekomendasi akhir

[[WIDTHS 10,6,9,13,17,11,10,24 size=17]]
{{TAB_FINAL}}

Spreadsheet menghasilkan nilai yang sama dengan aplikasi untuk ketiga profil bobot: **10 dari 10 siswa cocok** dengan selisih maksimum 2,2 × 10⁻¹⁶ (pembulatan bilangan titik mengambang) dan label yang identik. Nilai Cᵢ S03–S07 juga sama dengan keluaran notebook kelompok (misalnya 0,319774 untuk S03 dan 0,361205 untuk S06). Dengan demikian, perhitungan TOPSIS di aplikasi dapat ditelusuri dan diulang secara manual.

[[PAGEBREAK]]

# BAB 4. LOGBOOK & JADWAL KEGIATAN

## 4.1 Logbook

Setiap aktivitas ditulis dalam satu baris (Tabel 23), disalin dari logbook kelompok (*Logbook SPK x DM Kelompok 2*).

Tabel 23. Logbook kegiatan

[[WIDTHS 8,8,12,21,7,11,10,13,10 size=15]]
| Tanggal | Anggota | Aktivitas | Detail pekerjaan | Tools/AI | Hasil | Kendala | Tindak lanjut | Bukti |
|---|---|---|---|---|---|---|---|---|
| 01/09 | ⟦ISI⟧ | Logbook, *brainstorming*, pembagian tugas, pembuatan kode SPK, *preprocessing* data latih | Membuat logbook awal, *brainstorming* rencana kerja, mencari dataset latih, membagi tugas rata antaranggota | ⟦ISI⟧ | Logbook | – | – | Logbook |
| 09/09 | ⟦ISI⟧ | PPT, mengumpulkan data riil | Membuat PPT dan memahami kebutuhan *business understanding* kelompok; memahami CRISP-DM | ⟦ISI⟧ | Pemahaman *business understanding*, PPT | – | – | PPT Minggu 2 |
| 17/09 | ⟦ISI⟧ | PPT | Mempersiapkan PPT Minggu 3: *data understanding* | ⟦ISI⟧ | Pemahaman *data understanding*, PPT | PPT belum menampilkan kode | PPT berikutnya diisi lebih dari sekadar slide | PPT Minggu 3 |
| 24/09 | ⟦ISI⟧ | PPT | Membersihkan data kuesioner siswa SMA dan mempersiapkan PPT Minggu 4 | ⟦ISI⟧ | Kode implementasi CRISP-DM, PPT berikutnya | Etika: belum ada izin | – | PPT Minggu 4, kode |
| 30/09 | ⟦ISI⟧ | PPT & logbook | Mempersiapkan PPT Minggu 5 (DM) dan merapikan logbook untuk presentasi | ⟦ISI⟧ | PPT & logbook | – | – | Tidak bermeeting |
| 07/10 | ⟦ISI⟧ | PPT & proposal PKM | Mempersiapkan PPT Minggu 6 (DM), membuat draf proposal PKM, mencari anggota dari prodi Psikologi | ⟦ISI⟧ | PPT & draf PKM | – | Melanjutkan ke psikolog dan mengirim formulir pengambilan data | Draf proposal PKM |
| 13/10 | ⟦ISI⟧ | Persiapan UTS: dokumen, *spreadsheet*, README, *cheatsheet* | Mengubah semua yang telah dikerjakan menjadi dokumen, *spreadsheet*, dan README agar mudah dipahami pembaca baru; menyusun *cheatsheet* untuk ujian tertulis SPK | ⟦ISI⟧ | Laporan UTS, *spreadsheet*, README, *cheatsheet* | – | – | Folder UTS |

## 4.2 Jadwal Kegiatan

Jadwal kegiatan dari identifikasi masalah sampai implementasi ditunjukkan dalam bentuk *bar chart* pada Gambar 3, mengikuti tanggal logbook dan minggu perkuliahan. Batang terisi adalah kegiatan yang sudah selesai. Batang bergaris adalah rencana setelah UTS: *deployment* aplikasi (Minggu 7), lalu pelatihan ulang dengan data kuesioner riil, konsultasi dengan pihak psikologi, dan uji pengguna dengan guru BK.

![Gambar 3. Jadwal kegiatan (bar chart)](figures/gambar_jadwal.png)

[[PAGEBREAK]]

# DAFTAR PUSTAKA

Behzadian, M., Khanmohammadi Otaghsara, S., Yazdani, M. dan Ignatius, J. (2012) 'A state-of the-art survey of TOPSIS applications', *Expert Systems with Applications*, 39(17), pp. 13051–13069.

Bhatnagar, S., Agarwal, J. dan Sharma, O.R. (2023) 'Detection and classification of anxiety in university students through the application of machine learning', *Procedia Computer Science*, 218, pp. 1542–1550.

Brans, J.P. dan Vincke, P. (1985) 'A preference ranking organisation method (the PROMETHEE method for multiple criteria decision-making)', *Management Science*, 31(6), pp. 647–656.

Breiman, L. (2001) 'Random forests', *Machine Learning*, 45(1), pp. 5–32.

Center for Reproductive Health, University of Queensland dan Johns Hopkins Bloomberg School of Public Health (2022) *Indonesia – National Adolescent Mental Health Survey (I-NAMHS): Laporan Penelitian*. Yogyakarta: Pusat Kesehatan Reproduksi, Universitas Gadjah Mada.

Chai, T. dan Draxler, R.R. (2014) 'Root mean square error (RMSE) or mean absolute error (MAE)? – Arguments against avoiding RMSE in the literature', *Geoscientific Model Development*, 7(3), pp. 1247–1250.

Edwards, W. dan Barron, F.H. (1994) 'SMARTS and SMARTER: improved simple methods for multiattribute utility measurement', *Organizational Behavior and Human Decision Processes*, 60(3), pp. 306–325.

Friedman, J.H. (2001) 'Greedy function approximation: a gradient boosting machine', *The Annals of Statistics*, 29(5), pp. 1189–1232.

García-Cascales, M.S. dan Lamata, M.T. (2012) 'On rank reversal and TOPSIS method', *Mathematical and Computer Modelling*, 56(5–6), pp. 123–132.

Gorry, G.A. dan Scott Morton, M.S. (1971) 'A framework for management information systems', *Sloan Management Review*, 13(1), pp. 55–70.

Hwang, C.L. dan Yoon, K. (1981) *Multiple Attribute Decision Making: Methods and Applications*. Berlin: Springer-Verlag.

Kementerian Pendidikan dan Kebudayaan (2014) *Peraturan Menteri Pendidikan dan Kebudayaan Nomor 111 Tahun 2014 tentang Bimbingan dan Konseling pada Pendidikan Dasar dan Pendidikan Menengah*. Jakarta: Kementerian Pendidikan dan Kebudayaan.

Pedregosa, F. *et al.* (2011) 'Scikit-learn: machine learning in Python', *Journal of Machine Learning Research*, 12, pp. 2825–2830.

Saaty, T.L. (1980) *The Analytic Hierarchy Process*. New York: McGraw-Hill.

sharmajicoder (t.t.) *Student Mental Health and Burnout* [dataset]. Kaggle. Tersedia di: https://www.kaggle.com/datasets/sharmajicoder/student-mental-health-and-burnout (Diakses: 13 Oktober 2026).

Simon, H.A. (1960) *The New Science of Management Decision*. New York: Harper & Row.

Spitzer, R.L., Kroenke, K., Williams, J.B.W. dan Löwe, B. (2006) 'A brief measure for assessing generalized anxiety disorder: the GAD-7', *Archives of Internal Medicine*, 166(10), pp. 1092–1097.

Turban, E., Sharda, R. dan Delen, D. (2011) *Decision Support and Business Intelligence Systems*. 9th edn. Upper Saddle River, NJ: Pearson Prentice Hall.

Wang, F., Xu, P., Huang, Y., Liu, L., Kong, L. dan Yang, F. (2025) 'Social anxiety prediction model for nursing students based on machine learning: a cross-sectional survey', *Frontiers in Psychiatry*, 16, 1721618.

Widhiyanti, A.A.S., Candiasa, I.M. dan Aryanto, K.Y.E. (2021) 'Implementasi AHP-TOPSIS dan Naïve Bayes dalam sistem pendukung keputusan pemberian bimbingan konseling siswa', *SINTECH (Science and Information Technology) Journal*, 4(2), pp. 129–138.

World Health Organization (2025) *Mental health of adolescents*. Tersedia di: https://www.who.int/news-room/fact-sheets/detail/adolescent-mental-health (Diakses: 13 Oktober 2026).

Xu, Q. (2026) 'A hybrid AHP–TOPSIS decision-support framework for evaluating mental health support alternatives in higher education', *Frontiers in Public Health*, 14, 1861300.
