// Text of the PKM-KC proposal (Bahasa Indonesia). Layout lives in build_pkm.js.
// Numbers come from the app and notebook: PPT-Doc_CRISP-DM/fase4-modeling.md and fase5-evaluation.md.
// Markup: **bold**, *italic*, _{sub}, ^{sup}, ⟦to fill in⟧.

const JUDUL = 'APLIKASI WEB SKRINING DINI KECEMASAN SISWA BERBASIS RANDOM FOREST DAN TOPSIS UNTUK PENENTUAN PRIORITAS DAN REKOMENDASI PENANGANAN';

const toc = [
  { title: 'BAB 1. PENDAHULUAN', level: 1 },
  { title: '1.1 Latar Belakang', level: 2 },
  { title: '1.2 Rumusan Masalah dan Sumber Inspirasi', level: 2 },
  { title: '1.3 Keterbaruan dan Fase Final', level: 2 },
  { title: '1.4 Luaran dan Manfaat', level: 2 },
  { title: 'BAB 2. TINJAUAN PUSTAKA', level: 1 },
  { title: '2.1 Kecemasan pada Siswa dan Skrining', level: 2 },
  { title: '2.2 Random Forest untuk Prediksi Kecemasan', level: 2 },
  { title: '2.3 Metode TOPSIS', level: 2 },
  { title: '2.4 Proses Data Mining CRISP-DM', level: 2 },
  { title: '2.5 Posisi Karya terhadap Penelitian dan Produk yang Ada', level: 2 },
  { title: 'BAB 3. TAHAP PELAKSANAAN', level: 1 },
  { title: '3.1 Tahap 1: Pengumpulan Data', level: 2 },
  { title: '3.2 Tahap 2: Persiapan Data', level: 2 },
  { title: '3.3 Tahap 3: Pemodelan Random Forest', level: 2 },
  { title: '3.4 Tahap 4: Pengolahan Algoritma Keputusan TOPSIS', level: 2 },
  { title: '3.5 Tahap 5: Konstruksi Aplikasi', level: 2 },
  { title: '3.6 Tahap 6: Pengujian Keandalan dan Penerimaan', level: 2 },
  { title: '3.7 Analisis Hasil dan Etika', level: 2 },
  { title: 'BAB 4. BIAYA DAN JADWAL KEGIATAN', level: 1 },
  { title: '4.1 Anggaran Biaya', level: 2 },
  { title: '4.2 Jadwal Kegiatan', level: 2 },
  { title: 'DAFTAR PUSTAKA', level: 1 },
  { title: 'LAMPIRAN', level: 1 },
];

const figures = [
  'Gambar 1. Tahapan pelaksanaan PKM-KC',
  'Gambar 2. Arsitektur sistem',
  'Gambar 3. Tampilan hasil rekomendasi TOPSIS pada prototipe',
  'Gambar 4. Langkah perhitungan TOPSIS untuk satu siswa yang ditampilkan aplikasi',
];
const tables = [
  'Tabel 1. Kriteria, jenis, dan profil bobot TOPSIS',
  'Tabel 2. Rekapitulasi rencana anggaran biaya',
  'Tabel 3. Jadwal kegiatan',
];
const lampiran = [
  'Lampiran 1. Biodata Ketua, Anggota, dan Dosen Pendamping',
  'Lampiran 2. Justifikasi Anggaran Kegiatan',
  'Lampiran 3. Susunan Tim Pengusul dan Pembagian Tugas',
  'Lampiran 4. Surat Pernyataan Ketua Tim Pengusul',
  'Lampiran 5. Gambaran Teknologi yang Akan Dikembangkan',
  'Lampiran 6. Hasil Uji Periksa Similaritas Proposal',
];

const REFERENCES = [
  'Behzadian, M., Khanmohammadi Otaghsara, S., Yazdani, M. dan Ignatius, J. (2012) \'A state-of the-art survey of TOPSIS applications\', *Expert Systems with Applications*, 39(17), pp. 13051–13069.',
  'Bhatnagar, S., Agarwal, J. dan Sharma, O.R. (2023) \'Detection and classification of anxiety in university students through the application of machine learning\', *Procedia Computer Science*, 218, pp. 1542–1550.',
  'Breiman, L. (2001) \'Random forests\', *Machine Learning*, 45(1), pp. 5–32.',
  'Center for Reproductive Health, University of Queensland dan Johns Hopkins Bloomberg School of Public Health (2022) *Indonesia – National Adolescent Mental Health Survey (I-NAMHS): Laporan Penelitian*. Yogyakarta: Pusat Kesehatan Reproduksi, Universitas Gadjah Mada.',
  'Cohen, J. (1960) \'A coefficient of agreement for nominal scales\', *Educational and Psychological Measurement*, 20(1), pp. 37–46.',
  'García-Cascales, M.S. dan Lamata, M.T. (2012) \'On rank reversal and TOPSIS method\', *Mathematical and Computer Modelling*, 56(5–6), pp. 123–132.',
  'Hwang, C.L. dan Yoon, K. (1981) *Multiple Attribute Decision Making: Methods and Applications*. Berlin: Springer-Verlag.',
  'Kementerian Pendidikan dan Kebudayaan (2014) *Peraturan Menteri Pendidikan dan Kebudayaan Nomor 111 Tahun 2014 tentang Bimbingan dan Konseling pada Pendidikan Dasar dan Pendidikan Menengah*. Jakarta: Kementerian Pendidikan dan Kebudayaan.',
  'Pedregosa, F. et al. (2011) \'Scikit-learn: machine learning in Python\', *Journal of Machine Learning Research*, 12, pp. 2825–2830.',
  'sharmajicoder (t.t.) *Student Mental Health and Burnout* [dataset]. Kaggle. Tersedia di: https://www.kaggle.com/datasets/sharmajicoder/student-mental-health-and-burnout (Diakses: 1 Oktober 2026).',
  'Spitzer, R.L., Kroenke, K., Williams, J.B.W. dan Löwe, B. (2006) \'A brief measure for assessing generalized anxiety disorder: the GAD-7\', *Archives of Internal Medicine*, 166(10), pp. 1092–1097.',
  'Wang, F., Xu, P., Huang, Y., Liu, L., Kong, L. dan Yang, F. (2025) \'Social anxiety prediction model for nursing students based on machine learning: a cross-sectional survey\', *Frontiers in Psychiatry*, 16, 1721618.',
  'Widhiyanti, A.A.S., Candiasa, I.M. dan Aryanto, K.Y.E. (2021) \'Implementasi AHP-TOPSIS dan Naïve Bayes dalam sistem pendukung keputusan pemberian bimbingan konseling siswa\', *SINTECH (Science and Information Technology) Journal*, 4(2), pp. 129–138.',
  'Wirth, R. dan Hipp, J. (2000) \'CRISP-DM: towards a standard process model for data mining\', dalam *Proceedings of the 4th International Conference on the Practical Applications of Knowledge Discovery and Data Mining*. Manchester, pp. 29–39.',
  'World Health Organization (2025) *Mental health of adolescents*. Tersedia di: https://www.who.int/news-room/fact-sheets/detail/adolescent-mental-health (Diakses: 1 Oktober 2026).',
  'Xu, Q. (2026) \'A hybrid AHP–TOPSIS decision-support framework for evaluating mental health support alternatives in higher education\', *Frontiers in Public Health*, 14, 1861300.',
];

// Budget (Rp). Shares are checked against the panduan limits in the text below.
const BUDGET = {
  bahan: [
    ['ATK (pulpen, map, buku catatan)', '1 paket', 250000],
    ['Kertas A4 80 gram', '2 rim', 60000],
    ['Cetak lembar informasi dan persetujuan orang tua', '400 lembar', 1000],
    ['Cetak kuesioner cadangan untuk siswa tanpa gawai', '300 lembar', 1000],
    ['Cetak poster A3 sosialisasi skrining di sekolah mitra', '12 lembar', 35000],
    ['Cetak buku panduan pengguna untuk guru BK', '10 eksemplar', 80000],
    ['Cetak kartu panduan singkat untuk siswa', '400 lembar', 1000],
    ['Stiker kode QR tautan aplikasi', '150 lembar', 3000],
    ['Roll-up banner untuk sesi uji coba', '1 buah', 350000],
  ],
  sewa: [['Sewa server cloud (VPS) untuk aplikasi dan basis data evaluasi', '4 bulan', 250000]],
  transport: [['Perjalanan ke 3 sekolah mitra (perizinan, pengambilan data, uji coba, evaluasi), 2 orang per kunjungan', '12 kunjungan × 2 orang', 80000]],
  lain: [
    ['Iklan berbayar media sosial (3 unggahan wajib)', '3 unggahan', 150000],
    ['Akses artikel ilmiah berbayar', '1 paket', 250000],
    ['Biaya komunikasi (kuota internet tim)', '4 bulan', 100000],
  ],
  PT_BAHAN: 1000000,   // dana pendamping perguruan tinggi, dipakai untuk bahan habis pakai
};
const qty = v => { const n = v.match(/\d+/g).map(Number); return n.reduce((a, b) => a * b, 1); };
const sum = items => items.reduce((a, [, v, p]) => a + qty(v) * p, 0);
const rp = n => n.toLocaleString('id-ID');
const pct = (a, b) => (100 * a / b).toFixed(1).replace('.', ',');

function body(H, MEMBERS) {
  const { para, list, h1, h2, eq, caption, tableCaption, figure, table, pageBreak, AlignmentType } = H;
  const R = AlignmentType.RIGHT, Cn = AlignmentType.CENTER;
  const tot = { bahan: sum(BUDGET.bahan), sewa: sum(BUDGET.sewa), transport: sum(BUDGET.transport), lain: sum(BUDGET.lain) };
  const total = tot.bahan + tot.sewa + tot.transport + tot.lain;
  const belmawa = total - BUDGET.PT_BAHAN;
  const out = [];
  const P = (t, o) => out.push(para(t, o));

  // ═══════════════ BAB 1 ═══════════════
  out.push(h1('BAB 1. PENDAHULUAN'), h2('1.1 Latar Belakang'));
  P('Masa remaja adalah periode yang rentan terhadap masalah kesehatan mental. Organisasi Kesehatan Dunia mencatat bahwa satu dari tujuh remaja berusia 10–19 tahun mengalami gangguan mental, dan kecemasan termasuk penyebab utama kesakitan serta disabilitas pada kelompok usia ini (World Health Organization, 2025). Di Indonesia, survei I-NAMHS menemukan bahwa sekitar satu dari tiga remaja berusia 10–17 tahun mengalami masalah kesehatan mental dalam 12 bulan terakhir. Gangguan kecemasan merupakan jenis yang paling banyak ditemukan, tetapi hanya 2,6% remaja dengan masalah tersebut yang pernah mengakses layanan kesehatan mental atau konseling (Center for Reproductive Health, University of Queensland dan Johns Hopkins Bloomberg School of Public Health, 2022).');
  P('Bagi sebagian besar siswa, sekolah adalah tempat pertama masalah ini dapat terlihat, dan guru Bimbingan dan Konseling (BK) adalah pihak yang paling dekat untuk menanganinya. Peraturan Menteri Pendidikan dan Kebudayaan Nomor 111 Tahun 2014 menetapkan rasio satu guru BK untuk 150 siswa (Kementerian Pendidikan dan Kebudayaan, 2014). Dengan rasio tersebut, guru BK sulit mengenali kondisi setiap siswa secara rutin. Penjaringan masih bergantung pada pengamatan dan laporan sukarela, sehingga penanganan cenderung dimulai setelah gejala tampak atau nilai menurun. Keputusan tentang siswa mana yang didahulukan dan bentuk bantuan apa yang diberikan juga jarang didasarkan pada kriteria tertulis yang dapat diperiksa ulang.');
  P('Faktor yang berkaitan dengan kecemasan, seperti jam belajar, tekanan ujian, jam tidur, aktivitas fisik, tekanan finansial, ekspektasi keluarga, dan kelelahan, dapat dihimpun melalui kuesioner singkat. Random Forest terbukti mampu mengenali kecemasan dari data semacam ini, dengan akurasi 78,9% pada mahasiswa di India (Bhatnagar, Agarwal dan Sharma, 2023) dan AUC tertinggi (0,71) dari tujuh algoritma pada mahasiswa keperawatan (Wang *et al.*, 2025). Di sisi lain, AHP–TOPSIS telah dipakai untuk mengurutkan siswa penerima layanan BK berdasarkan nilai, kehadiran, dan pelanggaran tata tertib (Widhiyanti, Candiasa dan Aryanto, 2021) serta untuk memilih model layanan kesehatan mental di perguruan tinggi (Xu, 2026). Penelitian prediksi berhenti pada angka risiko, sedangkan penelitian SPK tidak memperkirakan tingkat kecemasan siswa. Belum ada alat bagi guru BK yang menggabungkan perkiraan tingkat kecemasan, urutan prioritas, dan rekomendasi penanganan yang dapat dijelaskan.');

  out.push(h2('1.2 Rumusan Masalah dan Sumber Inspirasi'));
  P('Karya ini terinspirasi dari praktik penjaringan kecemasan di sekolah yang masih manual serta dari penelitian prediksi Random Forest dan prioritas layanan BK dengan TOPSIS yang dirangkum di atas. Karya ini sejalan dengan tema PKM 2026 Kesehatan dan Gizi Masyarakat serta Penguatan Pendidikan, Sains, dan Teknologi. Rumusan masalahnya adalah bagaimana membangun aplikasi yang:');
  out.push(...list([
    'memperkirakan tingkat kecemasan siswa dari faktor gaya hidup dan akademik tanpa menanyakan gejala secara langsung;',
    'mengurutkan siswa menurut urgensi penanganan dengan metode yang terukur dan dapat ditelusuri; dan',
    'merekomendasikan bentuk penanganan yang sesuai beserta alasan yang dapat dipahami guru BK, siswa, dan orang tua.',
  ]));

  out.push(h2('1.3 Keterbaruan dan Fase Final'));
  P('Keterbaruan karya terletak pada penggabungan prediksi *data mining* dan keputusan multikriteria dalam satu aplikasi web yang menilai setiap siswa secara individual:');
  out.push(...list([
    '**Prediksi menjadi kriteria keputusan.** Skor kecemasan 0–10 hasil Random Forest (Breiman, 2001) menjadi salah satu dari delapan kriteria TOPSIS (Hwang dan Yoon, 1981), bersama tujuh faktor pemicu.',
    '**Populasi acuan tetap.** Norma, solusi ideal, dan ambang disimpan dari populasi acuan, sehingga seorang siswa dapat dinilai sendiri tanpa *rank reversal* (García-Cascales dan Lamata, 2012).',
    '**Rekomendasi yang dapat ditelusuri.** Nilai preferensi menentukan prioritas dan kelompok konseling, lalu aturan kuartil memilih satu dari lima penanganan, lengkap dengan langkah perhitungan dan uji sensitivitas bobot.',
    '**Aman dan menjaga privasi.** Siswa dengan prediksi kecemasan tertinggi selalu dirujuk ke konseling, data tidak disimpan, dan hasil bukan diagnosis.',
  ], 'bullet'));
  P('Prototipe fungsional telah dibangun dan diuji dengan data sekunder; hasilnya identik dengan perhitungan manual tim dan dijaga oleh 47 uji otomatis. Fase final PKM-KC adalah aplikasi yang dilatih ulang dengan data riil siswa SMA, divalidasi guru BK di sekolah mitra, dan dapat diakses daring tanpa biaya.');

  out.push(h2('1.4 Luaran dan Manfaat'));
  P('Luaran wajib kegiatan ini adalah laporan kemajuan, laporan akhir, prototipe berupa aplikasi web SPK kecemasan siswa, dan akun media sosial kegiatan. Luaran tambahan yang ditargetkan adalah model terlatih pada data riil beserta laporan kinerjanya, buku panduan pengguna untuk guru BK, pendaftaran hak cipta program komputer, dan draf artikel ilmiah untuk jurnal nasional terakreditasi. Bagi sekolah, aplikasi menyediakan skrining dini yang cepat dan terdokumentasi; bagi guru BK, dasar keputusan yang transparan; dan bagi siswa, peluang memperoleh bantuan sebelum kecemasan mengganggu belajar.');

  // ═══════════════ BAB 2 ═══════════════
  out.push(h1('BAB 2. TINJAUAN PUSTAKA'), h2('2.1 Kecemasan pada Siswa dan Skrining'));
  P('Kecemasan umum ditandai kekhawatiran berlebih yang sulit dikendalikan, rasa gelisah, dan kesulitan berkonsentrasi. GAD-7 adalah contoh instrumen singkat yang valid untuk menjaring gejala tersebut (Spitzer *et al.*, 2006). Kuesioner karya ini memakai lima butir psikologis dengan pendekatan serupa, tetapi butir tersebut hanya membentuk label untuk melatih dan menguji model. Saat digunakan, aplikasi memperkirakan skor dari faktor pemicu, sehingga siswa tidak perlu ditanya tentang gejalanya secara langsung.');
  out.push(h2('2.2 Random Forest untuk Prediksi Kecemasan'));
  P('Random Forest adalah kumpulan pohon keputusan yang masing-masing dilatih pada sampel *bootstrap* dan memilih sebagian fitur secara acak di setiap percabangan; prediksi akhirnya adalah rata-rata seluruh pohon (Breiman, 2001). Metode ini menangkap hubungan non-linear, relatif tahan terhadap pencilan, dan menyediakan ukuran kepentingan fitur untuk menjelaskan hasil. Pada data kuesioner kesehatan mental, Random Forest unggul dibanding Naïve Bayes, pohon keputusan, dan SVM (Bhatnagar, Agarwal dan Sharma, 2023). Implementasi karya ini memakai scikit-learn (Pedregosa *et al.*, 2011).');
  out.push(h2('2.3 Metode TOPSIS'));
  P('TOPSIS (*Technique for Order Preference by Similarity to Ideal Solution*) berpijak pada gagasan bahwa alternatif terbaik adalah alternatif yang paling dekat dengan solusi ideal positif sekaligus paling jauh dari solusi ideal negatif (Hwang dan Yoon, 1981). Jarak Euclidean setiap alternatif ke kedua solusi ideal digabung menjadi nilai preferensi antara 0 dan 1. Survei terhadap 266 artikel menunjukkan TOPSIS dipakai luas, termasuk di bidang kesehatan dan keselamatan, karena konsepnya sederhana, mempertimbangkan seluruh kriteria sekaligus, dan hasilnya mudah ditafsirkan (Behzadian *et al.*, 2012).');
  P('Kelemahan yang perlu diantisipasi adalah *rank reversal*, yaitu urutan dua alternatif dapat berubah ketika alternatif lain ditambahkan atau dihapus, karena solusi ideal dihitung dari kumpulan alternatif yang sedang dinilai (García-Cascales dan Lamata, 2012). Hasil TOPSIS juga bergantung pada bobot kriteria. Bobot dapat ditentukan secara subjektif oleh pakar atau secara objektif dari data, misalnya dengan metode entropi yang memberi bobot lebih besar pada kriteria yang sebarannya paling beragam (Hwang dan Yoon, 1981). Karena itu, karya ini memakai populasi acuan tetap dan menguji beberapa skema bobot.');
  out.push(h2('2.4 Proses Data Mining CRISP-DM'));
  P('Pengembangan model mengikuti enam fase CRISP-DM: pemahaman bisnis, pemahaman data, persiapan data, pemodelan, evaluasi, dan penerapan (Wirth dan Hipp, 2000), sehingga setiap keputusan teknis terdokumentasi dan dapat diulang.');
  out.push(h2('2.5 Posisi Karya terhadap Penelitian dan Produk yang Ada'));
  P('Bhatnagar, Agarwal dan Sharma (2023) serta Wang *et al.* (2025) menghasilkan model prediksi bagi mahasiswa pada tingkat penelitian, tanpa aplikasi, urutan prioritas, maupun rekomendasi penanganan. Widhiyanti, Candiasa dan Aryanto (2021) membangun SPK yang mengurutkan siswa untuk layanan BK dengan AHP–TOPSIS dan menentukan jenis layanan dengan Naïve Bayes, tetapi kriterianya berupa data akademik dan kedisiplinan, bukan perkiraan tingkat kecemasan. Xu (2026) memakai AHP–TOPSIS beserta analisis sensitivitas untuk memilih model layanan kesehatan mental, bukan untuk menilai siswa secara individual. Karya ini menyempurnakan pendekatan tersebut dengan (1) sasaran siswa SMA dan data riil; (2) prediksi kecemasan Random Forest sebagai kriteria TOPSIS; (3) nilai preferensi terhadap populasi acuan tetap; (4) penjelasan, uji sensitivitas, dan uji keadilan yang langsung terlihat oleh pengguna; serta (5) perlindungan privasi dan aturan rujukan sejak tahap rancangan.');

  // ═══════════════ BAB 3 ═══════════════
  out.push(h1('BAB 3. TAHAP PELAKSANAAN'));
  P('Kegiatan dilaksanakan dalam enam tahap yang mengikuti CRISP-DM (Gambar 1). Hasil pengujian pada tahap 6 menjadi umpan balik untuk memperbaiki data, model, dan antarmuka.');
  out.push(figure('gambar1_tahapan.png', 11), caption(figures[0]));

  out.push(h2('3.1 Tahap 1: Pengumpulan Data'));
  P('**Data sekunder.** Dataset publik *Student Mental Health and Burnout* (sharmajicoder, t.t.) berisi 1.000.000 baris dan 20 kolom. Sampel acak 2% (20.000 baris, *random_state* = 42) dipakai untuk pralatih model, dan separuhnya (10.000 baris) menjadi populasi acuan TOPSIS. Empat kolom hasil (indeks kesehatan mental, skor depresi, tingkat risiko, dan risiko putus studi) dibuang untuk mencegah kebocoran label.');
  P('**Data primer.** Kuesioner Google Form disebarkan kepada siswa SMA di sekolah mitra setelah memperoleh izin sekolah dan persetujuan orang tua. Kuesioner memuat sekitar 50 butir (kebiasaan belajar, tidur, media sosial, tekanan akademik dan keluarga, aktivitas fisik, kelelahan, pertemanan, dan pola makan) ditambah lima butir psikologis pembentuk label, dalam bentuk rentang waktu, skala Likert 5 titik, dan isian angka. Target minimal 200 respons valid; jumlah respons yang telah terkumpul: ⟦ISI⟧.');

  out.push(h2('3.2 Tahap 2: Persiapan Data'));
  out.push(...list([
    '**Anonimisasi.** Waktu pengisian, tanggal lahir, nama sekolah, dan nama teman dibuang segera setelah usia dihitung. Setiap baris hanya diberi ID anonim, dan data mentah tidak disimpan di repositori.',
    '**Pembersihan.** Respons ganda dibuang, nilai di luar rentang wajar dikosongkan, pola jawaban seragam (*straight-lining*) ditandai, dan nilai kosong diisi median data latih.',
    '**Konstruksi fitur.** Jawaban diubah menjadi 11 fitur dengan skala yang sama seperti data Kaggle. Misalnya, "1 jam 30 menit" menjadi 1,5 jam; tekanan ujian berskala Likert 1–5 diubah ke 1–10; dan tingkat stres adalah 10 × rata-rata ternormalisasi butir tugas bersamaan, waktu belajar kurang, tugas terlambat, dan belajar larut malam.',
    '**Label.** Skor kecemasan = Σ(butir psikologis − 1) dengan butir konsentrasi dibalik, lalu dibagi 2 sehingga berskala 0–10. Butir pembentuk label tidak pernah menjadi fitur.',
    '**Pembagian data.** Data Kaggle dibagi 80% latih (8.000 baris) dan 20% uji (2.000 baris). Data riil dibagi 80% pengembangan dan 20% *holdout*, dan pada data pengembangan dijalankan validasi silang 5-*fold* × 2 ulangan.',
  ]));

  out.push(h2('3.3 Tahap 3: Pemodelan Random Forest'));
  P('Random Forest dikonfigurasi dengan 200 pohon, kedalaman maksimum 10, *min_samples_leaf* = 2, dan *max_features* = √n. Pada data uji Kaggle, model mencapai MAE 0,767, RMSE 0,955, dan R^{2} 0,614. Hasil ini jauh lebih baik daripada *baseline* rata-rata (MAE 1,237) dan setara dengan regresi linear serta *gradient boosting* (selisih MAE ≤ 0,012). Faktor paling berpengaruh adalah tingkat stres (0,43) dan kelelahan (0,30).');
  P('Agar sesuai dengan siswa SMA, model dilatih ulang dengan data primer. Tujuh strategi dibandingkan dengan validasi silang: model Kaggle tanpa latih ulang; model dari data riil saja; gabungan data Kaggle dan riil dengan bobot data riil 1, 10, atau 50; serta *warm start* yang menambah 200 atau 600 pohon dari data riil. Strategi dengan MAE validasi terendah dipakai aplikasi, lalu diuji sekali pada *holdout*. Hasil pada data riil: ⟦ISI: strategi terpilih, MAE dan R² holdout⟧.');

  out.push(h2('3.4 Tahap 4: Pengolahan Algoritma Keputusan TOPSIS'));
  P('Alternatif dalam TOPSIS adalah siswa. Matriks keputusan X berukuran m × 8 berisi delapan kriteria pada Tabel 1. Kriteria *benefit* berarti makin tinggi makin urgen, sedangkan kriteria *cost* berarti makin rendah makin urgen. Dengan demikian, solusi ideal positif (A^{+}) adalah profil siswa yang paling membutuhkan penanganan.', { keepNext: true });
  out.push(tableCaption(tables[0]));
  out.push(table([
    ['No', 'Kriteria', 'Jenis', 'Bobot A', 'Bobot B', 'Bobot C'],
    ['1', 'Jam belajar per hari', 'benefit', '0,125', '0,08', '0,089'],
    ['2', 'Nilai rata-rata rapor', 'cost', '0,125', '0,05', '0,003'],
    ['3', 'Prediksi kecemasan (Random Forest)', 'benefit', '0,125', '0,25', '0,082'],
    ['4', 'Jam tidur', 'cost', '0,125', '0,15', '0,028'],
    ['5', 'Hari olahraga per minggu', 'cost', '0,125', '0,07', '0,141'],
    ['6', 'Tekanan finansial', 'benefit', '0,125', '0,10', '0,093'],
    ['7', 'Ekspektasi keluarga', 'benefit', '0,125', '0,10', '0,058'],
    ['8', 'Skor kelelahan (*burnout*)', 'benefit', '0,125', '0,20', '0,506'],
  ], [500, 3237, 1100, 1033, 1033, 1034], { align: [Cn, undefined, Cn, Cn, Cn, Cn] }));
  P('Profil A (bobot sama) menjadi bawaan, profil B disusun dari pertimbangan domain, dan profil C dihitung dengan metode entropi; ketiganya dipakai dalam uji sensitivitas. Langkah perhitungannya sebagai berikut.', { before: 120 });
  const STEPS = 900;   // one numbered list for the five steps, interleaved with equations
  out.push(...list(['**Normalisasi vektor dan pembobotan**, dengan w_{j} bobot kriteria ke-j:'], 'number', STEPS));
  out.push(eq('r_{ij} = x_{ij} / √(Σ_{i} x_{ij}^{2}),     v_{ij} = w_{j} · r_{ij}', 1));
  out.push(...list(['**Solusi ideal.** A^{+}_{j} adalah nilai v_{ij} terbesar untuk kriteria *benefit* dan terkecil untuk kriteria *cost*; A^{−}_{j} sebaliknya.',
    '**Jarak ke solusi ideal:**'], 'number', STEPS));
  out.push(eq('D^{+}_{i} = √(Σ_{j} (v_{ij} − A^{+}_{j})^{2}),     D^{−}_{i} = √(Σ_{j} (v_{ij} − A^{−}_{j})^{2})', 2));
  out.push(...list(['**Nilai preferensi.** Makin besar C_{i}, makin dekat siswa ke profil paling urgen dan makin tinggi prioritasnya:'], 'number', STEPS));
  out.push(eq('C_{i} = D^{−}_{i} / (D^{+}_{i} + D^{−}_{i}),     0 ≤ C_{i} ≤ 1', 3));
  out.push(...list(['**Bobot entropi (profil C)**, dengan m jumlah siswa acuan:'], 'number', STEPS));
  out.push(eq('p_{ij} = x_{ij} / Σ_{i} x_{ij},   E_{j} = −(1/ln m) Σ_{i} p_{ij} ln p_{ij},   w_{j} = (1 − E_{j}) / Σ_{k} (1 − E_{k})', 4));
  P('**Populasi acuan.** Norma vektor, A^{+}, A^{−}, kuartil, dan persentil C_{i} dihitung sekali dari 10.000 siswa acuan (diganti data riil bila respons mencapai 50) dan disimpan bersama model. Nilai siswa baru dinormalisasi dengan norma acuan dan dibatasi pada rentang acuan, sehingga hasil seorang siswa tidak berubah karena siswa lain yang ikut dinilai.', { before: 60 });
  P('**Aturan label.** Label penanganan diperiksa berurutan, dan label siswa adalah syarat pertama yang terpenuhi:');
  out.push(...list([
    'C_{i} ≥ persentil 80 populasi acuan → **Konseling** dengan guru BK;',
    'hari olahraga < kuartil bawah (Q1) → **Olahraga** terjadwal;',
    'jam belajar > Q3 atau nilai rapor < Q1 → **Belajar** (manajemen waktu dan strategi belajar);',
    'jam tidur < Q1 → **Tidur** (perbaikan pola tidur);',
    'tidak ada syarat terpenuhi → **Chill/Healing** (relaksasi dan *wellness* umum).',
  ], 'letter'));
  P('Syarat lain yang juga terpenuhi ditampilkan sebagai area yang perlu diperhatikan. Siswa dengan prediksi kecemasan di 10% teratas populasi acuan selalu mendapat rujukan konseling, apa pun labelnya.');
  P('**Contoh.** Siswa STU01115 memiliki jam belajar 4,07 jam, nilai rapor 73,5, prediksi kecemasan 3,32, jam tidur 5,24 jam, dan olahraga 3,27 hari per minggu. Untuk jam belajar, r = 4,07/540,43 = 0,0075 dan v = 0,125 × 0,0075 = 0,00094. Seluruh kriteria menghasilkan D^{+} = 0,00528, D^{−} = 0,00298, dan C_{i} = 0,361 (persentil 48), identik dengan perhitungan manual tim. Karena C_{i} di bawah ambang konseling 0,458, olahraga dan jam belajar wajar, tetapi jam tidur di bawah Q1 (5,48 jam), label siswa ini adalah **Tidur**.');

  out.push(h2('3.5 Tahap 5: Konstruksi Aplikasi'));
  P('Aplikasi dibangun dengan Python dan Streamlit, berjalan di Streamlit Community Cloud, dan tersedia dalam Bahasa Indonesia dan Inggris (arsitektur pada Lampiran 5). Halaman **Rekomendasi** menerima kuesioner satu siswa atau unggahan ekspor Google Form satu kelas, **Analisis** menampilkan kinerja model, hasil TOPSIS, sensitivitas, dan keadilan, sedangkan **Beranda** dan **Tentang** menjelaskan alur kerja, metode, keterbatasan, serta etika. Pelatihan dijalankan terpisah, sehingga aplikasi hanya melakukan inferensi dengan praproses yang sama persis seperti saat pelatihan.');

  out.push(h2('3.6 Tahap 6: Pengujian Keandalan dan Penerimaan'));
  P('**Uji teknis.** MAE, RMSE, dan R^{2} dihitung pada *holdout* dan respons baru. Sebanyak 47 uji otomatis memastikan hasil sama dengan perhitungan manual, termasuk kasus uji tangan: siswa yang sama dengan A^{+}, sama dengan A^{−}, dan tepat di tengah harus memperoleh C_{i} = 1, 0, dan 0,5.');
  P('**Uji sensitivitas.** Bobot setiap kriteria diubah ±10% dan ±20%, seluruh bobot diacak 100 kali, dan ketiga profil bobot dibandingkan. Hasil sementara pada populasi acuan: saat seluruh bobot diacak ±10%, 99,1% label tidak berubah dan korelasi peringkat Spearman 0,999; perubahan satu bobot ±10% mengubah paling banyak 0,9% label; dan ketiga profil menghasilkan urutan prioritas yang mirip (Spearman ≥ 0,94).');
  P('**Uji keadilan.** MAE dan sebaran label dibandingkan antargender. Pada data acuan, selisih MAE di bawah 0,02 poin dan porsi label Konseling berkisar 18,3–20,7% untuk setiap gender.');
  P('**Uji penerimaan.** Guru BK dan siswa di sekolah mitra mencoba aplikasi dan menilai lima aspek pada skala 1–5: pemahaman fitur, kesesuaian hasil, manfaat dan efisiensi, stabilitas sistem, serta kenyamanan tampilan. Guru BK juga menyusun urutan prioritas dan label secara mandiri untuk 20 kasus uji.');

  out.push(h2('3.7 Analisis Hasil dan Etika'));
  P('Kesesuaian urutan prioritas aplikasi dengan penilaian guru BK diukur dengan korelasi peringkat Spearman, sedangkan kesesuaian label diukur dengan persentase kesepakatan dan koefisien kappa Cohen (Cohen, 1960). Karya dinilai berhasil bila (1) MAE model terlatih ulang pada *holdout* lebih rendah daripada model tanpa latih ulang; (2) minimal 90% label tetap saat bobot diacak ±10%; (3) kesepakatan label dengan guru BK minimal 80% dengan κ ≥ 0,6; dan (4) skor rata-rata penerimaan minimal 4. Dari sisi etika, aplikasi tidak menyimpan data yang dimasukkan, membuang identitas pada unggahan, menampilkan penafian bahwa hasil bukan diagnosis klinis, dan hanya menampilkan statistik agregat untuk kelompok berisi minimal lima orang.');

  // ═══════════════ BAB 4 ═══════════════
  out.push(h1('BAB 4. BIAYA DAN JADWAL KEGIATAN'), h2('4.1 Anggaran Biaya'), tableCaption(tables[1]));
  out.push(table([
    ['No', 'Jenis Pengeluaran', 'Sumber Dana', 'Besaran Dana (Rp)'],
    ['1', 'Bahan habis pakai (ATK, kertas, cetak lembar persetujuan dan kuesioner cadangan, poster, buku panduan, kartu panduan, stiker QR, *roll-up banner*)', 'Belmawa', rp(tot.bahan - BUDGET.PT_BAHAN)],
    ['', '', 'Perguruan Tinggi', rp(BUDGET.PT_BAHAN)],
    ['2', 'Sewa dan jasa (sewa server *cloud* 4 bulan)', 'Belmawa', rp(tot.sewa)],
    ['3', 'Transportasi lokal ke sekolah mitra', 'Belmawa', rp(tot.transport)],
    ['4', 'Lain-lain (iklan media sosial, akses artikel berbayar, komunikasi)', 'Belmawa', rp(tot.lain)],
    ['**Jumlah**', '', '', `**${rp(total)}**`],
    ['**Rekap sumber dana**', '', 'Belmawa', rp(belmawa)],
    ['', '', 'Perguruan Tinggi', rp(BUDGET.PT_BAHAN)],
    ['', '', 'Instansi Lain', '0'],
    ['', '', '**Jumlah**', `**${rp(total)}**`],
  ], [600, 4137, 1600, 1600], { align: [Cn, undefined, undefined, R] }));
  P(`Proporsi terhadap jumlah dana: bahan habis pakai ${pct(tot.bahan, total)}% (maksimum 60%), sewa dan jasa ${pct(tot.sewa, total)}% (maksimum 15%), transportasi lokal ${pct(tot.transport, total)}% (maksimum 30%), dan lain-lain ${pct(tot.lain, total)}% (maksimum 15%). Rincian ada di Lampiran 2.`, { before: 120 });

  out.push(h2('4.2 Jadwal Kegiatan'), tableCaption(tables[2]));
  const [m1, m2, m3, m4] = MEMBERS.map(m => m[0]);
  const X = '■';
  out.push(table([
    ['No', 'Kegiatan', 'Bulan 1', 'Bulan 2', 'Bulan 3', 'Bulan 4', 'Penanggung Jawab'],
    ['1', 'Koordinasi dan perizinan sekolah mitra', X, '', '', '', m4],
    ['2', 'Pengumpulan data kuesioner siswa', X, X, '', '', m1],
    ['3', 'Persiapan data dan anonimisasi', '', X, '', '', m1],
    ['4', 'Pelatihan ulang model dan populasi acuan TOPSIS', '', X, X, '', m2],
    ['5', 'Penyempurnaan dan *deployment* aplikasi', '', X, X, '', m2],
    ['6', 'Uji keandalan (teknis, sensitivitas, keadilan)', '', '', X, '', m3],
    ['7', 'Uji coba dan evaluasi pengguna di sekolah mitra', '', '', X, X, m3],
    ['8', 'Perbaikan berdasarkan umpan balik', '', '', '', X, m2],
    ['9', 'Publikasi media sosial, laporan kemajuan, dan laporan akhir', X, X, X, X, m4],
  ], [420, 3517, 560, 560, 560, 560, 1760], { align: [Cn, undefined, Cn, Cn, Cn, Cn, undefined] }));

  // ═══════════════ DAFTAR PUSTAKA ═══════════════
  out.push(h1('DAFTAR PUSTAKA'));
  for (const r of REFERENCES) out.push(para(r, { indent: { left: 567, hanging: 567 }, after: 40 }));

  // ═══════════════ LAMPIRAN ═══════════════
  out.push(pageBreak(), h1('LAMPIRAN'), h2(lampiran[0]));
  const ISI = '⟦ISI⟧';
  MEMBERS.forEach(([name, nim], k) => {
    if (k > 0) out.push(pageBreak());
    out.push(para(`**Biodata ⟦Ketua/Anggota⟧: ${name}**`, { keepNext: true }));
    out.push(para('**A. Identitas Diri**', { keepNext: true }));
    out.push(table([
      ['1', 'Nama Lengkap (sesuai PDDikti)', `${name} ⟦cek nama lengkap⟧`],
      ['2', 'Jenis Kelamin', 'Laki-laki / Perempuan ⟦ISI⟧'],
      ['3', 'Program Studi', ISI],
      ['4', 'NIM', nim],
      ['5', 'Tempat dan Tanggal Lahir', ISI],
      ['6', 'Alamat E-mail', ISI],
      ['7', 'Nomor Telepon/HP', ISI],
    ], [500, 3200, 4237], { header: false, align: [Cn] }));
    out.push(para('**B. Kegiatan Kemahasiswaan yang Sedang/Pernah Diikuti**', { before: 120, keepNext: true }));
    out.push(table([['No', 'Jenis Kegiatan', 'Status dalam Kegiatan', 'Waktu dan Tempat'], ['1', ISI, ISI, ISI], ['2', '', '', '']],
      [500, 3000, 2200, 2237], { align: [Cn] }));
    out.push(para('**C. Penghargaan yang Pernah Diterima**', { before: 120, keepNext: true }));
    out.push(table([['No', 'Jenis Penghargaan', 'Pihak Pemberi Penghargaan', 'Tahun'], ['1', ISI, ISI, ISI], ['2', '', '', '']],
      [500, 3400, 2837, 1200], { align: [Cn] }));
    P('Semua data yang saya isikan dan tercantum dalam biodata ini adalah benar dan dapat dipertanggungjawabkan secara hukum. Apabila di kemudian hari ternyata dijumpai ketidaksesuaian dengan kenyataan, saya sanggup menerima sanksi. Demikian biodata ini saya buat dengan sebenarnya untuk memenuhi salah satu persyaratan dalam pengajuan PKM-KC.', { before: 120 });
    out.push(para('⟦Kota⟧, ⟦tanggal-bulan-tahun⟧', { align: R, before: 120 }), para('Ketua/Anggota Tim', { align: R }),
      para('⟦tanda tangan basah⟧', { align: R, before: 480 }), para(`(${name})`, { align: R }), para(`NIM ${nim}`, { align: R }));
  });
  out.push(pageBreak(), para('**Biodata Dosen Pendamping**', { keepNext: true }), para('**A. Identitas Diri**', { keepNext: true }));
  out.push(table([
    ['1', 'Nama Lengkap (dengan gelar)', ISI], ['2', 'Jenis Kelamin', 'Laki-laki / Perempuan ⟦ISI⟧'], ['3', 'Program Studi', ISI],
    ['4', 'NIP/NUPTK', ISI], ['5', 'Tempat dan Tanggal Lahir', ISI], ['6', 'Alamat E-mail', ISI], ['7', 'Nomor Telepon/HP', ISI],
  ], [500, 3200, 4237], { header: false, align: [Cn], size: 20 }));
  out.push(para('**B. Riwayat Pendidikan**', { before: 120, keepNext: true }));
  out.push(table([['No', 'Jenjang', 'Bidang Ilmu', 'Institusi', 'Tahun Lulus'], ['1', 'Sarjana (S1)', ISI, ISI, ISI], ['2', 'Magister (S2)', ISI, ISI, ISI], ['3', 'Doktor (S3)', ISI, ISI, ISI]],
    [500, 1700, 2100, 2337, 1300], { align: [Cn], size: 20 }));
  out.push(para('**C. Rekam Jejak Tri Dharma PT**', { before: 120, keepNext: true }));
  out.push(para('*Pendidikan/Pengajaran*', { keepNext: true }));
  out.push(table([['No', 'Nama Mata Kuliah', 'Wajib/Pilihan', 'SKS'], ['1', ISI, ISI, ISI]], [500, 4637, 1800, 1000], { align: [Cn], size: 20 }));
  out.push(para('*Penelitian*', { before: 80, keepNext: true }));
  out.push(table([['No', 'Judul Penelitian', 'Penyandang Dana', 'Tahun'], ['1', ISI, ISI, ISI]], [500, 4637, 1800, 1000], { align: [Cn], size: 20 }));
  out.push(para('*Pengabdian kepada Masyarakat*', { before: 80, keepNext: true }));
  out.push(table([['No', 'Judul Pengabdian kepada Masyarakat', 'Penyandang Dana', 'Tahun'], ['1', ISI, ISI, ISI]], [500, 4637, 1800, 1000], { align: [Cn], size: 20 }));
  P('Semua data yang saya isikan dan tercantum dalam biodata ini adalah benar dan dapat dipertanggungjawabkan secara hukum. Apabila di kemudian hari ternyata dijumpai ketidaksesuaian dengan kenyataan, saya sanggup menerima sanksi. Demikian biodata ini saya buat dengan sebenarnya untuk memenuhi salah satu persyaratan dalam pengajuan PKM-KC.', { before: 80 });
  out.push(para('⟦Kota⟧, ⟦tanggal-bulan-tahun⟧', { align: R, before: 60, keepNext: true }), para('Dosen Pendamping', { align: R, keepNext: true }),
    para('⟦tanda tangan basah⟧', { align: R, before: 240, keepNext: true }), para('(⟦Nama Lengkap dan Gelar⟧) · NIP/NUPTK ⟦ISI⟧', { align: R }));

  out.push(pageBreak(), h2(lampiran[1]));
  const rows = [['No', 'Jenis Pengeluaran', 'Volume', 'Harga Satuan (Rp)', 'Total (Rp)']];
  const group = (no, title, items, note) => {
    rows.push([String(no), `**${title}**`, '', '', '']);
    for (const [name, vol, price] of items) rows.push(['', name, vol, rp(price), rp(qty(vol) * price)]);
    rows.push(['', `*Subtotal* ${note}`, '', '', `**${rp(sum(items))}**`]);
  };
  group(1, 'Bahan habis pakai', BUDGET.bahan, `(Belmawa ${rp(tot.bahan - BUDGET.PT_BAHAN)}; Perguruan Tinggi ${rp(BUDGET.PT_BAHAN)})`);
  group(2, 'Sewa dan jasa', BUDGET.sewa, '(Belmawa)');
  group(3, 'Transportasi lokal', BUDGET.transport, '(Belmawa)');
  group(4, 'Lain-lain', BUDGET.lain, '(Belmawa)');
  rows.push(['', `**Jumlah** (Belmawa ${rp(belmawa)}; Perguruan Tinggi ${rp(BUDGET.PT_BAHAN)})`, '', '', `**${rp(total)}**`]);
  out.push(table(rows, [450, 3637, 1450, 1200, 1200], { align: [Cn, undefined, undefined, R, R], keepTogether: false }));

  out.push(h2(lampiran[2]));
  const tasks = [
    'Penyusunan instrumen kuesioner, pengumpulan dan persiapan data, anonimisasi',
    'Pemodelan Random Forest dan TOPSIS, pengembangan dan *deployment* aplikasi',
    'Uji keandalan, sensitivitas, dan keadilan; uji coba dan evaluasi pengguna',
    'Kajian pustaka, penyusunan proposal dan laporan, koordinasi sekolah mitra, publikasi media sosial',
  ];
  out.push(table([
    ['No', 'Nama / NIM', 'Program Studi', 'Bidang Ilmu', 'Alokasi Waktu (jam/minggu)', 'Uraian Tugas'],
    ...MEMBERS.map(([n, nim], i) => [String(i + 1), `${n} / ${nim}`, ISI, ISI, '10', tasks[i]]),
  ], [400, 1700, 1100, 1100, 1100, 2537], { align: [Cn, undefined, undefined, undefined, Cn] }));
  P('Ketua tim: ⟦ISI: nama ketua⟧. Seluruh anggota terlibat di setiap tahap; pembagian di atas menunjukkan penanggung jawab utama.', { before: 120 });

  out.push(pageBreak(), h2(lampiran[3]));
  P('Yang bertanda tangan di bawah ini:');
  out.push(...list(['Nama: ⟦ISI⟧', 'NIM: ⟦ISI⟧', 'Program Studi: ⟦ISI⟧', 'Fakultas: ⟦ISI⟧'], 'bullet'));
  P(`Dengan ini menyatakan bahwa proposal PKM-KC saya dengan judul "${JUDUL}" yang diusulkan untuk tahun anggaran 2026 adalah asli karya kami dan belum pernah dibiayai oleh lembaga atau sumber dana lain.`);
  P('Bilamana di kemudian hari ditemukan ketidaksesuaian dengan pernyataan ini, maka saya bersedia dituntut dan diproses sesuai dengan ketentuan yang berlaku dan mengembalikan seluruh biaya yang sudah diterima ke kas negara.');
  P('Demikian pernyataan ini dibuat dengan sesungguhnya dan dengan sebenar-benarnya.');
  out.push(para('⟦Kota⟧, ⟦tanggal-bulan-tahun⟧', { align: R, before: 200 }), para('Yang menyatakan,', { align: R }),
    para('⟦meterai Rp10.000 dan tanda tangan⟧', { align: R, before: 480 }), para('(⟦Nama Lengkap⟧)', { align: R }), para('NIM ⟦ISI⟧', { align: R }));

  out.push(pageBreak(), h2(lampiran[4]));
  P('Produk berupa aplikasi web yang memisahkan pelatihan model (luring) dari aplikasi yang dipakai guru BK (daring), seperti pada Gambar 2. Pelatihan menghasilkan satu berkas model beserta metadata: daftar fitur, median imputasi, dan populasi acuan TOPSIS (norma vektor, solusi ideal, kuartil, serta sebaran C_{i} untuk setiap profil bobot). Aplikasi memakai berkas tersebut untuk memproses jawaban kuesioner dengan praproses yang sama persis.');
  out.push(figure('gambar2_arsitektur.png', 13.5), caption(figures[1]));
  P('Alur penggunaan: guru BK mengisi kuesioner untuk satu siswa atau mengunggah ekspor Google Form satu kelas. Sistem (1) mengubah jawaban menjadi 11 fitur, (2) memprediksi skor kecemasan dengan Random Forest, (3) menghitung C_{i}, peringkat, dan label dengan TOPSIS serta aturan label, lalu (4) menampilkan jejak aturan label, posisi siswa di antara A^{−} dan A^{+} pada setiap kriteria, langkah perhitungan, kalimat alasan, dan tabel uji sensitivitas (Gambar 3 dan Gambar 4). Siswa dengan prediksi kecemasan tertinggi ditandai "Perlu perhatian segera" disertai rujukan konseling.');
  out.push(figure('gambar3_hasil.png', 14), caption(figures[2]));
  out.push(figure('gambar4_langkah.png', 14), caption(figures[3]));
  out.push(table([
    ['Komponen', 'Teknologi', 'Fungsi'],
    ['Antarmuka', 'Streamlit (Python), dua bahasa', 'Formulir kuesioner, unggah berkas, tampilan hasil dan analisis'],
    ['Pemetaan data', 'pandas, pemetaan kolom Google Form', 'Jawaban teks → 11 fitur; membuang data pribadi'],
    ['Model prediksi', 'scikit-learn Random Forest', 'Skor kecemasan 0–10'],
    ['Keputusan', 'TOPSIS (implementasi sendiri)', 'Nilai preferensi C_{i}, peringkat, aturan label, uji sensitivitas'],
    ['Pengujian', 'pytest (47 uji otomatis)', 'Menjamin hasil tetap sama dengan perhitungan manual setelah setiap perubahan'],
    ['Hosting', 'Streamlit Community Cloud / VPS', 'Akses daring tanpa instalasi'],
  ], [1700, 2737, 3500]));

  out.push(pageBreak(), h2(lampiran[5]));
  P('⟦Lampirkan hasil uji similaritas bagian inti (Bab 1 sampai Daftar Pustaka) dari Turnitin, iThenticate, atau sejenisnya. Indeks similaritas maksimum 25%.⟧');
  return out;
}

module.exports = { JUDUL, toc, figures, tables, lampiran, body };
