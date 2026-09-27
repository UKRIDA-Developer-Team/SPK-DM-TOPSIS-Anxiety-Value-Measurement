### Keterbatasan

- Data Kaggle berasal dari mahasiswa (usia 17-29), sedangkan pengguna sasaran adalah siswa SMA; karena itu model dilatih ulang dengan data kuesioner riil.
- Beberapa fitur kuesioner adalah **proksi** (mis. tingkat stres dan tekanan finansial) sehingga maknanya tidak identik dengan fitur Kaggle.
- Data *self-report* dan *cross-sectional*: rawan bias sosial dan tidak menunjukkan sebab-akibat.
- Pada data Kaggle, regresi linear sedikit lebih akurat daripada Random Forest (MAE CV 0,768 vs 0,779); RF dipertahankan karena hasil notebook, ketahanan terhadap hubungan non-linear, dan *feature importance*.
- Bobot profil B ditetapkan berdasarkan pertimbangan tim, belum divalidasi pakar; profil C (entropi) murni mengikuti sebaran data sehingga memberi bobot besar pada burnout.
- Label selain Konseling ditentukan aturan kuartil dari notebook, bukan dari skor TOPSIS; TOPSIS menentukan urutan prioritas dan kelompok Konseling (20% Ci teratas).
- Seperti semua metode TOPSIS, Ci bersifat relatif terhadap populasi. Aplikasi memakai populasi referensi tetap agar hasil satu siswa tidak bergantung pada siapa yang ikut diunggah.

### Etika, keadilan, dan privasi

- **Bukan alat diagnosis.** Hasil adalah indikasi untuk membantu guru BK, bukan label klinis.
- **Aturan pengaman.** Siswa dengan prediksi kecemasan di 10% teratas selalu mendapat rekomendasi konseling dan rujukan, apa pun hasil TOPSIS.
- **Privasi.** Tidak ada data yang disimpan; unggahan diproses di memori; kolom pribadi dibuang; hasil unduhan tanpa identitas; repositori privat dan data mentah tidak di-commit; sel agregat dengan kurang dari 5 orang disembunyikan.
- **Keadilan.** Kesalahan prediksi dan sebaran rekomendasi dibandingkan antar gender pada halaman Analisis.
