**Masalah.** Kecemasan pada siswa sering tidak disadari oleh siswa, guru, maupun orang tua. Penjaringan masih bergantung pada observasi guru BK yang jumlahnya terbatas, sifatnya reaktif, dan keputusan penanganannya sering subjektif.

**Solusi.** Aplikasi ini menggabungkan **Data Mining** dan **Sistem Pendukung Keputusan (SPK)**:

1. Model **Random Forest** memprediksi skor kecemasan (0-10) dari 11 faktor gaya hidup dan akademik, tanpa menanyakan gejala kecemasan secara langsung.
2. Metode **TOPSIS** mengukur jarak setiap siswa ke profil paling urgen (A+) dan paling tidak urgen (A−), lalu menghasilkan **nilai preferensi Ci** (siapa ditangani lebih dulu). **Aturan label** kemudian memilih satu dari lima penanganan: Konseling, Olahraga, Belajar, Tidur, atau Chill/Healing.
3. Setiap hasil disertai **langkah perhitungan**, **alasan**, **uji sensitivitas bobot**, dan **aturan pengaman** untuk kasus berat.

**Pengguna.** Guru BK dan wali kelas untuk skrining dini dan perencanaan program; siswa untuk refleksi diri dengan pendampingan.
