# SPK TOPSIS Kecemasan Siswa

**Sistem Pendukung Keputusan Prioritas dan Rekomendasi Penanganan Kecemasan Siswa SMA Berbasis Random Forest dan Metode TOPSIS**

Keluaran UTS mata kuliah Sistem Pendukung Keputusan, UKRIDA 2026. Folder ini berisi tiga berkas:

| Berkas | Isi |
|---|---|
| `Laporan_UTS.docx` | Laporan UTS (Bab 1 Intelligence, Bab 2 Perancangan, Bab 3 Bukti Perhitungan, Bab 4 Logbook dan Jadwal, Daftar Pustaka) |
| `Spreadsheet_UTS.xlsx` | Perhitungan TOPSIS lengkap dengan rumus Excel yang dapat ditelusuri (14 sheet) |
| `README.md` | Berkas ini |

## Identitas Kelompok (Kelompok 2)

| Nama | NIM | Peran |
|---|---|---|
| Michael Tandeas | 412024021 | Ketua |
| Yedija Teofilus | 412024011 | Anggota |
| Juanito Dante | 412024001 | Anggota |
| Kevin Stevanus | 412025010 | Anggota |

## Metode yang Dipilih

**TOPSIS (*Technique for Order of Preference by Similarity to Ideal Solution*)**, digabung dengan model data mining **Random Forest Regressor**.

- Random Forest memprediksi skor kecemasan siswa (0–10) dari 11 faktor gaya hidup dan akademik. Prediksi ini menjadi kriteria C3.
- TOPSIS mengukur seberapa dekat setiap siswa dengan profil siswa paling urgen (solusi ideal positif A⁺) dan seberapa jauh dari profil paling aman (solusi ideal negatif A⁻). Hasilnya dipakai untuk dua keputusan:
  1. **Siapa ditangani lebih dulu:** urutan siswa dari nilai preferensi Cᵢ terbesar.
  2. **Penanganan apa yang sesuai:** satu dari lima label (Konseling, Olahraga, Belajar, Tidur, Chill/Healing) dari aturan yang diperiksa berurutan.

## Alasan Pemilihan Metode

1. **Sesuai dengan pertanyaan prioritas.** Cᵢ menggabungkan kedekatan dengan kondisi terburuk dan jarak dari kondisi terbaik, sehingga langsung menjawab "siapa yang paling perlu ditangani".
2. **Mudah ditafsirkan.** Cᵢ bernilai 0–1, sehingga ambang Konseling dapat ditetapkan sebagai "20% teratas populasi" (persentil 80).
3. **Skala berbeda tetap sebanding.** Normalisasi vektor membuat nilai rapor (0–100) dapat digabung dengan skor 0–10.
4. **Bebas *rank reversal*.** Norma, solusi ideal, dan ambang diambil dari populasi referensi 10.000 siswa, sehingga satu siswa dapat dinilai sendiri dan hasilnya tidak berubah ketika siswa lain ditambahkan.
5. **Tidak membutuhkan panel ahli** untuk perbandingan berpasangan seperti AHP. Bobot sama rata 1/8 untuk setiap kriteria (sesuai notebook kelompok), lalu diuji dengan analisis sensitivitas.
6. **Stabil.** Pada 10.000 siswa populasi referensi, perubahan acak ±10% pada semua bobot mempertahankan 99,1% label (korelasi Spearman peringkat 0,999).

## Rumus Utama

Notasi: i = siswa, j = kriteria (1..8), x_ij = nilai siswa i pada kriteria j, w_j = bobot (Σ w_j = 1). Norma, min, maks, Q1, dan Q3 berasal dari populasi referensi 10.000 siswa.

| Langkah | Rumus |
|---|---|
| Normalisasi vektor | r_ij = x_ij / √(Σ_i x_ij²); untuk siswa baru x_ij dibatasi ke [min_j, maks_j] referensi |
| Matriks terbobot | v_ij = w_j · r_ij |
| Solusi ideal positif | A⁺_j = maks v_j (benefit) atau min v_j (cost) |
| Solusi ideal negatif | A⁻_j = min v_j (benefit) atau maks v_j (cost) |
| Jarak ke solusi ideal | D⁺ᵢ = √Σ_j (v_ij − A⁺_j)²; D⁻ᵢ = √Σ_j (v_ij − A⁻_j)² |
| Nilai preferensi | Cᵢ = D⁻ᵢ / (D⁺ᵢ + D⁻ᵢ), 0 ≤ Cᵢ ≤ 1 |
| Label penanganan | Cᵢ ≥ P80 → Konseling; olahraga < Q1 → Olahraga; jam belajar > Q3 atau nilai < Q1 → Belajar; tidur < Q1 → Tidur; selain itu Chill/Healing |
| Aturan pengaman | jika persentil prediksi kecemasan ≥ 90, rekomendasi akhir = Konseling + rujukan profesional |
| Sensitivitas bobot | w'_j = w_j (1 + d·[j = c]) / (1 + w_c · d), untuk perubahan bobot kriteria c sebesar d |

## Tahapan Algoritma

1. **Input profil siswa:** 11 fitur (usia, gender, jam belajar, nilai rapor, tekanan ujian, tingkat stres, jam tidur, hari olahraga, tekanan finansial, ekspektasi keluarga, *burnout*).
2. **Prediksi:** Random Forest menghasilkan skor kecemasan 0–10 (kriteria C3).
3. **Matriks keputusan:** susun x_ij untuk C1–C8 (C3 dari prediksi, sisanya langsung dari input).
4. **Normalisasi vektor:** r_ij = x_ij / norma_j referensi.
5. **Pembobotan:** v_ij = w_j · r_ij dengan bobot sama rata w_j = 1/8 = 0,125.
6. **Solusi ideal:** A⁺ dan A⁻ dari populasi referensi, sesuai jenis benefit atau cost.
7. **Jarak dan preferensi:** hitung D⁺, D⁻, lalu Cᵢ; urutkan siswa dari Cᵢ terbesar (keputusan 1).
8. **Label:** periksa aturan A1 → A5 dan tampilkan syarat lain yang juga terpenuhi sebagai area lain (keputusan 2).
9. **Aturan pengaman:** siswa dengan persentil prediksi ≥ 90 selalu mendapat Konseling + rujukan profesional.
10. **Penjelasan dan validasi:** tampilkan langkah hitung per kriteria dan uji sensitivitas ±10%/±20% (32 skenario).

## Arti Setiap Kriteria

**Benefit** berarti nilai tinggi menandakan siswa lebih urgen. **Cost** berarti nilai rendah yang menandakan siswa lebih urgen.

| Kode | Kriteria | Jenis | Arti | Min–maks referensi |
|---|---|---|---|---|
| C1 | Jam belajar per hari | benefit | Beban belajar panjang menambah tekanan | 0–13,227 |
| C2 | Nilai rata-rata rapor | cost | Nilai rendah menandakan kesulitan akademik | 48,372–92,894 |
| C3 | Prediksi skor kecemasan (Random Forest) | benefit | Makin tinggi prediksi kecemasan, makin perlu ditangani | 0,367–7,091 |
| C4 | Jam tidur per malam | cost | Tidur pendek memperburuk kondisi | 3–10 |
| C5 | Hari olahraga per minggu | cost | Jarang olahraga berarti kurang penyaluran stres | 0–7 |
| C6 | Tekanan finansial (0–10) | benefit | Tekanan ekonomi menambah beban | 0–10 |
| C7 | Ekspektasi keluarga (0–10) | benefit | Tuntutan keluarga tinggi menambah tekanan | 0–10 |
| C8 | Skor *burnout* (0–10) | benefit | Kelelahan tinggi butuh pemulihan | 0–9,855 |

Bobot kriteria sama rata, sesuai notebook kelompok, karena belum ada penilaian pakar tentang kriteria mana yang lebih penting:

| C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | Jumlah | Ambang Konseling (P80) |
|---|---|---|---|---|---|---|---|---|---|
| 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 0,125 | 1,00 | 0,457786 |

Label penanganan:

| Kode | Label | Syarat (diperiksa berurutan) | Tindakan |
|---|---|---|---|
| A1 | Konseling | Cᵢ ≥ persentil 80 populasi | Konseling individual dengan guru BK |
| A2 | Olahraga | hari olahraga < Q1 (1,99) | Program aktivitas fisik terjadwal |
| A3 | Belajar | jam belajar > Q3 (6,34) atau nilai < Q1 (67,15) | Manajemen waktu dan strategi belajar |
| A4 | Tidur | jam tidur < Q1 (5,48) | Perbaikan pola tidur |
| A5 | Chill/Healing | tidak ada syarat di atas | Relaksasi dan *wellness* umum |

## Interpretasi Hasil SPK

Spreadsheet menghitung 10 siswa: S01–S02 adalah contoh profil di aplikasi, S03–S10 adalah baris populasi notebook (S03–S07 sama dengan baris yang dicetak notebook kelompok). Hasil dengan bobot sama rata:

| Prioritas | Siswa | Cᵢ | Label TOPSIS | Rekomendasi akhir |
|---|---|---|---|---|
| 1 | S01 | 0,8088 | Konseling | **Konseling + rujukan profesional** (persentil prediksi 99,7 ≥ 90) |
| 2 | S10 | 0,5079 | Konseling | Konseling (area lain: Tidur) |
| 3 | S09 | 0,4476 | Belajar | Belajar |
| 4 | S07 | 0,3858 | Olahraga | Olahraga |
| 5 | S06 | 0,3612 | Tidur | Tidur |
| 6 | S03 | 0,3198 | Chill/Healing | Chill/Healing |
| 7 | S08 | 0,3027 | Belajar | Belajar |
| 8 | S04 | 0,2988 | Chill/Healing | Chill/Healing |
| 9 | S05 | 0,2525 | Tidur | Tidur |
| 10 | S02 | 0,2002 | Chill/Healing | Chill/Healing |

Cara membaca:

- **Cᵢ** (0–1) menentukan urutan pemanggilan siswa oleh guru BK. Makin tinggi, makin dekat siswa dengan profil paling urgen.
- **Label** menentukan program penanganan. Konseling diberikan pada 20% teratas Cᵢ populasi (Cᵢ ≥ 0,457786). Siswa lain diarahkan ke faktor yang paling bermasalah.
- **Area lain** adalah syarat lain yang juga terpenuhi. Contoh: S01 juga jarang olahraga (0,5 hari per minggu), belajar 9 jam sehari, dan tidur 4,5 jam, sehingga ketiga program itu ikut disarankan.
- **Aturan pengaman** mengganti rekomendasi menjadi Konseling + rujukan bila prediksi kecemasan berada di 10% teratas populasi.
- Siswa dengan Cᵢ dekat ambang perlu diperhatikan. Contoh: S09 (Cᵢ = 0,4476) hanya 0,010 di bawah ambang Konseling; labelnya berubah menjadi Konseling pada 1 dari 32 skenario uji sensitivitas.
- Sistem ini adalah alat bantu skrining, **bukan diagnosis klinis**. Keputusan akhir tetap pada guru BK dan tenaga profesional.

## Konsistensi dengan Aplikasi

Sheet **Validasi** membandingkan D⁺, D⁻, dan Cᵢ spreadsheet dengan keluaran fungsi `spk.recommend.assess()` di aplikasi. Hasilnya **10 dari 10 siswa cocok**, dengan selisih maksimum 2,2E−16 (pembulatan bilangan titik mengambang) dan label yang identik. Uji sensitivitas di sheet StudiKasus juga sama dengan tabel di aplikasi (S01: 32 dari 32 skenario label tetap; S09: 31 dari 32).

## Cara Memakai Spreadsheet

| Sheet | Isi |
|---|---|
| Petunjuk | Legenda warna, rumus, alur sheet |
| Kriteria, Alternatif | C1–C8 (jenis, norma, min, maks, Q1, Q3 referensi) dan lima label |
| Bobot | Bobot kriteria (1/8) dan ambang Konseling |
| Data | 11 fitur siswa, prediksi RF, persentil, skor aktual |
| MatriksKeputusan, Normalisasi, Terbobot | x_ij, r_ij, v_ij |
| SolusiIdeal | A⁺ dan A⁻ |
| JarakPreferensi | D⁺, D⁻, Cᵢ, peringkat siswa |
| Label | Syarat A1–A5, label, area lain |
| StudiKasus | Langkah hitung satu siswa dan uji sensitivitas 32 skenario |
| Rekomendasi | Aturan pengaman, rekomendasi akhir, interpretasi, rekap |
| Validasi | Perbandingan dengan keluaran aplikasi |

- Teks biru = input, hitam = rumus, hijau = rumus antar-sheet. Sel kuning boleh diubah: **StudiKasus!C3** (ID siswa) dan **Rekomendasi!C3** (ambang pengaman).
- Prediksi Random Forest (Data!N) disalin dari aplikasi, karena model tidak dapat dijalankan di Excel. Semua langkah TOPSIS lainnya memakai rumus.
- Buka dengan Microsoft Excel, Google Sheets, atau ONLYOFFICE. Rumus dihitung saat berkas dibuka.

## Membuat Ulang Berkas

```bash
cd app && .venv/bin/python ../deliverables/build/uts_data.py         # data siswa + keluaran aplikasi -> uts_data.json
.venv/bin/python ../deliverables/build/build_uts_xlsx.py               # spreadsheet
.venv/bin/python ../deliverables/build/uts_figures.py                  # gambar laporan
cd ../deliverables/build && node build_uts.js                         # laporan .docx
```

Repositori: https://github.com/UKRIDA-Developer-Team/SPK-DM-TOPSIS-Anxiety-Value-Measurement (privat).
