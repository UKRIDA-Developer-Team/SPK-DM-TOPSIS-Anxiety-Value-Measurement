"""UI strings in Bahasa Indonesia (id) and English (en). Long page text lives in content/{id,en}/."""
from __future__ import annotations

LANGS = {"id": "Bahasa Indonesia", "en": "English"}
DEFAULT = "id"

S: dict[str, dict[str, str]] = {
    # ---- shell ----
    "app_title": {"id": "SPK TOPSIS Kecemasan Siswa", "en": "Student Anxiety TOPSIS DSS"},
    "nav_home": {"id": "Beranda", "en": "Home"},
    "nav_reco": {"id": "Rekomendasi", "en": "Recommendation"},
    "nav_analysis": {"id": "Analisis", "en": "Analysis"},
    "nav_about": {"id": "Tentang", "en": "About"},
    "lang": {"id": "Bahasa", "en": "Language"},
    "profile": {"id": "Profil bobot kriteria TOPSIS", "en": "TOPSIS criterion weights"},
    "profile_help": {
        "id": "A memberi bobot sama ke 8 kriteria (seperti notebook). B memakai penilaian tim. C dihitung dari data dengan metode entropi.",
        "en": "A gives the 8 criteria equal weight (as in the notebook). B uses the team's judgement. C is computed from the data with the entropy method."},
    "profile_A": {"id": "A - Sama rata (notebook)", "en": "A - Equal (notebook)"},
    "profile_B": {"id": "B - Berbasis domain", "en": "B - Domain-based"},
    "profile_C": {"id": "C - Entropi (objektif)", "en": "C - Entropy (objective)"},
    "profile_c_note": {
        "id": "Bobot entropi dihitung dari data referensi: kriteria yang sebarannya paling tidak merata (di sini burnout) mendapat bobot terbesar.",
        "en": "Entropy weights come from the reference data: the criterion with the most uneven spread (here burnout) gets the largest weight."},
    "disclaimer": {
        "id": "⚠️ Alat bantu skrining dan pendukung keputusan, **bukan alat diagnosis klinis**. Keputusan akhir tetap pada guru BK atau tenaga profesional.",
        "en": "⚠️ A screening and decision-support aid, **not a clinical diagnosis tool**. The final decision stays with the school counselor or a professional."},
    "privacy_note": {
        "id": "🔒 Data yang Anda masukkan atau unggah hanya diproses di memori selama sesi ini dan tidak disimpan.",
        "en": "🔒 Data you enter or upload is processed in memory for this session only and is not stored."},
    "model_badge": {"id": "Model aktif: {source} · {n} baris data{strategy}",
                    "en": "Active model: {source} · {n} data rows{strategy}"},
    "src_kaggle": {"id": "Kaggle (pralatih)", "en": "Kaggle (pretrained)"},
    "src_real": {"id": "Kaggle → data kuesioner riil", "en": "Kaggle → real questionnaire data"},
    "src_gform": {"id": "Data kuesioner riil", "en": "Real questionnaire data"},
    "missing_artifacts": {"id": "Model atau dataset tidak ditemukan. Jalankan `python scripts/train.py` terlebih dahulu.",
                          "en": "Model or dataset missing. Run `python scripts/train.py` first."},

    # ---- recommendation page ----
    "reco_title": {"id": "Rekomendasi Penanganan", "en": "Intervention Recommendation"},
    "reco_intro": {
        "id": "Isi profil siswa. Sistem memprediksi skor kecemasan (Random Forest), lalu TOPSIS menghitung nilai preferensi (Ci) terhadap solusi ideal, dan aturan label memilih satu dari lima penanganan.",
        "en": "Fill in a student profile. The system predicts an anxiety score (Random Forest), TOPSIS computes the preference value (Ci) against the ideal solutions, and the label rule picks one of five interventions."},
    "tab_single": {"id": "Satu siswa", "en": "One student"},
    "tab_batch": {"id": "Banyak siswa (unggah berkas)", "en": "Many students (upload)"},
    "mode": {"id": "Cara input", "en": "Input mode"},
    "mode_q": {"id": "Kuesioner (seperti Google Form)", "en": "Questionnaire (like the Google Form)"},
    "mode_adv": {"id": "Lanjutan (11 nilai fitur model)", "en": "Advanced (11 model feature values)"},
    "mode_help": {
        "id": "Mode kuesioner memakai pertanyaan yang sama dengan Google Form, lalu mengubah jawaban menjadi fitur model dengan rumus yang sama seperti saat pelatihan.",
        "en": "Questionnaire mode uses the Google Form questions and converts answers to model features with the same formulas used in training."},
    "examples": {"id": "Coba contoh profil:", "en": "Try an example profile:"},
    "example_high": {"id": "Risiko tinggi", "en": "High risk"},
    "example_low": {"id": "Risiko rendah", "en": "Low risk"},
    "submit": {"id": "Proses rekomendasi", "en": "Get recommendation"},
    "sec_q_identity": {"id": "Identitas (tidak disimpan)", "en": "Identity (not stored)"},
    "sec_q_study": {"id": "Kebiasaan belajar & akademik", "en": "Study habits & academics"},
    "sec_q_pressure": {"id": "Tuntutan dan tekanan", "en": "Demands and pressure"},
    "sec_q_life": {"id": "Tidur, aktivitas fisik & uang saku", "en": "Sleep, physical activity & pocket money"},
    "sec_q_burnout": {"id": "Kelelahan akibat rutinitas sekolah", "en": "Fatigue from school routine"},
    "age_q": {"id": "Usia (tahun)", "en": "Age (years)"},
    "res_pred": {"id": "Prediksi skor kecemasan", "en": "Predicted anxiety score"},
    "res_pred_help": {"id": "Skala 0-10, hasil Random Forest. Lebih tinggi dari {p:.0f}% populasi referensi.",
                      "en": "0-10 scale, Random Forest output. Higher than {p:.0f}% of the reference population."},
    "res_priority": {"id": "Nilai preferensi TOPSIS (Ci)", "en": "TOPSIS preference value (Ci)"},
    "res_priority_help": {"id": "0-1, makin dekat ke 1 makin dekat ke siswa paling urgen (A+). Lebih tinggi dari {p:.0f}% populasi referensi. Dipakai untuk mengurutkan siapa yang ditangani lebih dulu.",
                          "en": "0-1; closer to 1 means closer to the most urgent student (A+). Higher than {p:.0f}% of the reference population. Used to order who is helped first."},
    "res_best": {"id": "Rekomendasi utama", "en": "Top recommendation"},
    "res_rule": {"id": "Aturan penentuan label (diperiksa berurutan)", "en": "Label rule (checked in order)"},
    "res_rule_help": {
        "id": "Label = syarat pertama yang terpenuhi. Ambang diambil dari populasi referensi: Ci 20% teratas dan kuartil tiap kriteria.",
        "en": "Label = the first condition met. Thresholds come from the reference population: the top 20% of Ci and each criterion's quartiles."},
    "rule_col_check": {"id": "Syarat", "en": "Condition"},
    "rule_col_value": {"id": "Nilai siswa", "en": "Student value"},
    "rule_col_thr": {"id": "Ambang", "en": "Threshold"},
    "rule_col_met": {"id": "Terpenuhi", "en": "Met"},
    "rule_ci_ge": {"id": "Ci ≥ ambang 20% teratas", "en": "Ci ≥ top-20% threshold"},
    "rule_phys_lt": {"id": "Hari olahraga < kuartil bawah (Q1)", "en": "Exercise days < lower quartile (Q1)"},
    "rule_study_or_acad": {"id": "Jam belajar > kuartil atas (Q3) atau nilai rapor < kuartil bawah (Q1)",
                           "en": "Study hours > upper quartile (Q3) or report grade < lower quartile (Q1)"},
    "rule_sleep_lt": {"id": "Jam tidur < kuartil bawah (Q1)", "en": "Sleep hours < lower quartile (Q1)"},
    "rule_none": {"id": "Tidak ada syarat di atas yang terpenuhi", "en": "None of the conditions above"},
    "res_also": {"id": "Area lain yang juga perlu perhatian", "en": "Other areas that also need attention"},
    "res_why": {"id": "Mengapa hasil ini?", "en": "Why this result?"},
    "res_dist": {"id": "Posisi siswa antara A− (paling tidak urgen) dan A+ (paling urgen)", "en": "Student position between A− (least urgent) and A+ (most urgent)"},
    "res_dist_help": {
        "id": "Setiap batang = posisi siswa pada satu kriteria (0 = sama dengan A−, 1 = sama dengan A+). Angka di kanan = bobot kriteria; kriteria berbobot besar lebih memengaruhi D+ dan D−.",
        "en": "Each bar = the student's position on one criterion (0 = at A−, 1 = at A+). The number on the right is the criterion weight; heavier criteria move D+ and D− more."},
    "res_steps": {"id": "Langkah perhitungan TOPSIS (siswa ini)", "en": "TOPSIS calculation steps (this student)"},
    "res_steps_help": {
        "id": "x = nilai kriteria · r = x / √Σx² (normalisasi vektor, norma populasi referensi) · v = w·r · A+ / A− = solusi ideal positif/negatif · D+ = √Σ(v−A+)², D− = √Σ(v−A−)² · Ci = D− / (D+ + D−).",
        "en": "x = criterion value · r = x / √Σx² (vector normalization, reference norm) · v = w·r · A+ / A− = positive/negative ideal · D+ = √Σ(v−A+)², D− = √Σ(v−A−)² · Ci = D− / (D+ + D−)."},
    "res_inputs": {"id": "Fitur model lain", "en": "Other model features"},
    "res_sens": {"id": "Uji sensitivitas bobot (siswa ini)", "en": "Weight sensitivity test (this student)"},
    "res_sens_help": {
        "id": "Setiap bobot kriteria diubah ±10% dan ±20% (bobot lain dinormalisasi ulang). Ci dan ambang 20% teratas dihitung ulang terhadap populasi referensi dengan bobot yang sama. Sel = label (persentil Ci); sel berwarna = label berubah.",
        "en": "Each criterion weight is changed by ±10% and ±20% (others renormalized). Ci and the top-20% threshold are recomputed on the reference population with the same weights. Cell = label (Ci percentile); coloured cell = label changes."},
    "res_sens_stable": {"id": "Stabil: label tidak berubah pada {k} dari {n} skenario. Persentil Ci bergerak {lo:.0f}-{hi:.0f}.",
                        "en": "Stable: the label holds in {k} of {n} scenarios. The Ci percentile moves within {lo:.0f}-{hi:.0f}."},
    "res_sens_changes": {"id": "Label berubah pada {k} dari {n} skenario, terutama saat bobot {crit} diubah. Siswa ini berada dekat ambang, jadi keputusan perlu ditinjau manual.",
                         "en": "The label changes in {k} of {n} scenarios, mostly when the {crit} weight moves. This student is close to a threshold, so review the decision manually."},
    "safety_title": {"id": "Perlu perhatian segera", "en": "Needs prompt attention"},
    "safety_body": {
        "id": "Prediksi kecemasan siswa ini berada di {pct}% teratas populasi referensi. Apa pun hasil TOPSIS, **konseling** perlu disertakan dan siswa sebaiknya dirujuk ke: {contact}.",
        "en": "This student's predicted anxiety is in the top {pct}% of the reference population. Whatever TOPSIS decides, **counseling** should be included and the student should be referred to: {contact}."},
    "narr_ci": {"id": "Nilai preferensi **Ci = {ci:.3f}** (D+ = {dp:.4f}, D− = {dm:.4f}) dengan profil bobot {profile}, lebih tinggi dari {p:.0f}% siswa referensi.",
                "en": "Preference value **Ci = {ci:.3f}** (D+ = {dp:.4f}, D− = {dm:.4f}) under weight profile {profile}, higher than {p:.0f}% of reference students."},
    "narr_drivers": {"id": "Kriteria yang paling menjauhkan siswa dari A− (paling tidak urgen): {drivers}.",
                     "en": "Criteria that push the student furthest from A− (least urgent): {drivers}."},
    "narr_counsel": {"id": "Ci berada di 20% teratas (ambang {q80:.3f}), sehingga label = **Konseling**.",
                     "en": "Ci is in the top 20% (threshold {q80:.3f}), so the label is **Counseling**."},
    "narr_rule": {"id": "Ci di bawah ambang 20% teratas ({q80:.3f}); syarat pertama yang terpenuhi adalah {rule}, sehingga label = **{alt}**.",
                  "en": "Ci is below the top-20% threshold ({q80:.3f}); the first condition met is {rule}, so the label is **{alt}**."},
    "narr_relax": {"id": "Ci di bawah ambang 20% teratas ({q80:.3f}) dan tidak ada area lemah yang menonjol, sehingga label = **Chill/Healing** (wellness umum).",
                   "en": "Ci is below the top-20% threshold ({q80:.3f}) and no weak area stands out, so the label is **Chill/Healing** (general wellness)."},
    "narr_also": {"id": "Syarat lain yang juga terpenuhi: {alts}.", "en": "Other conditions also met: {alts}."},
    "narr_near": {"id": "Ci hanya {gap:.3f} di bawah ambang Konseling; pertimbangkan konseling juga.",
                  "en": "Ci is only {gap:.3f} below the Counseling threshold; consider counseling as well."},
    "rule_exercise": {"id": "aktivitas fisik rendah", "en": "low physical activity"},
    "rule_study": {"id": "ketidakseimbangan belajar (jam belajar sangat panjang atau nilai rendah)",
                   "en": "a study imbalance (very long study hours or low grades)"},
    "rule_sleep": {"id": "kurang tidur", "en": "short sleep"},
    "batch_upload": {"id": "Unggah ekspor Google Form (.csv/.xlsx) atau CSV 11 kolom fitur model",
                     "en": "Upload a Google Form export (.csv/.xlsx) or an 11-column model-feature CSV"},
    "batch_default": {"id": "Data contoh", "en": "Demo data"},
    "batch_demo_kaggle": {"id": "Sampel Kaggle (populasi notebook, 10.000 baris)", "en": "Kaggle sample (notebook population, 10,000 rows)"},
    "batch_demo_gform": {"id": "Ekspor Google Form SINTETIS (250 baris, bukan data riil)",
                         "en": "SYNTHETIC Google Form export (250 rows, not real data)"},
    "batch_detected_gform": {"id": "Terdeteksi ekspor Google Form: {n} baris, {k} kolom pribadi dibuang ({cols}).",
                             "en": "Detected a Google Form export: {n} rows, {k} personal columns dropped ({cols})."},
    "batch_detected_csv": {"id": "Terdeteksi CSV fitur model: {n} baris.", "en": "Detected a model-feature CSV: {n} rows."},
    "batch_bad": {"id": "Berkas tidak dapat diproses: {err}", "en": "The file could not be processed: {err}"},
    "batch_missing_cols": {"id": "Kolom fitur model hilang: {cols}. Unggah ekspor Google Form atau CSV dengan 11 kolom: {need}.",
                           "en": "Missing model feature columns: {cols}. Upload a Google Form export or a CSV with the 11 columns: {need}."},
    "batch_imputed": {"id": "{n} nilai kosong diisi dengan median data latih.", "en": "{n} empty values were filled with training medians."},
    "batch_bounds": {"id": "Bandingkan dengan populasi referensi (mati = batch ini menjadi populasinya sendiri, seperti notebook)",
                     "en": "Compare with the reference population (off = this batch is its own population, as in the notebook)"},
    "batch_topn": {"id": "Tampilkan N teratas", "en": "Show top N"},
    "batch_download": {"id": "Unduh peringkat lengkap (CSV, tanpa data pribadi)", "en": "Download full ranking (CSV, no personal data)"},
    "batch_eval": {"id": "Evaluasi model pada data baru", "en": "Model evaluation on new data"},
    "batch_eval_help": {
        "id": "Berkas memuat jawaban Psikologis (P01-P05), jadi skor kecemasan sebenarnya dapat dihitung dan dibandingkan dengan prediksi.",
        "en": "The file has the Psikologis answers (P01-P05), so the actual anxiety score can be computed and compared with the prediction."},
    "batch_dist": {"id": "Sebaran rekomendasi", "en": "Recommendation mix"},
    "batch_flags": {"id": "Area terpenuhi", "en": "Areas flagged"},

    # ---- analysis page ----
    "an_title": {"id": "Analisis Data, Model & Keputusan", "en": "Data, Model & Decision Analysis"},
    "an_tab_data": {"id": "Data", "en": "Data"},
    "an_tab_model": {"id": "Model (Data Mining)", "en": "Model (Data Mining)"},
    "an_tab_topsis": {"id": "TOPSIS (SPK)", "en": "TOPSIS (DSS)"},
    "an_tab_sens": {"id": "Sensitivitas", "en": "Sensitivity"},
    "an_tab_fair": {"id": "Keadilan", "en": "Fairness"},
    "an_population": {"id": "Populasi TOPSIS: sampel RF notebook ({n} baris dari 20.000), dinilai dengan model aktif.",
                      "en": "TOPSIS population: the notebook's RF sample ({n} of 20,000 rows), scored with the active model."},
    "an_real_none": {"id": "Belum ada ringkasan data riil. Jalankan `scripts/train.py --stage real` untuk menambahkannya.",
                     "en": "No real-data summary yet. Run `scripts/train.py --stage real` to add it."},
    "an_real_title": {"id": "Data kuesioner riil (agregat, tanpa baris individu)", "en": "Real questionnaire data (aggregates, no individual rows)"},
    "an_kaggle_title": {"id": "Data pralatih: Kaggle Student Mental Health & Burnout", "en": "Pretraining data: Kaggle Student Mental Health & Burnout"},
    "an_metrics": {"id": "Metrik pada data uji", "en": "Test-set metrics"},
    "an_metrics_real": {"id": "Model aktif dilatih ulang dengan strategi {s} pada {n} respons riil. Metrik: {note}.",
                        "en": "Active model retrained with strategy {s} on {n} real responses. Metrics: {note}."},
    "an_compare": {"id": "Perbandingan algoritma (alasan pemilihan)", "en": "Algorithm comparison (why this method)"},
    "an_compare_note": {
        "id": "Random Forest setara dengan regresi linear dan gradient boosting pada data Kaggle, lebih baik dari pohon keputusan tunggal, dan jauh lebih baik dari baseline rata-rata. RF dipilih karena menangkap hubungan non-linear pada data kuesioner ordinal, tahan outlier, dan memberi feature importance untuk penjelasan.",
        "en": "Random Forest is on par with linear regression and gradient boosting on the Kaggle data, better than a single decision tree, and far better than the mean baseline. RF was kept because it captures non-linear effects in ordinal questionnaire data, is robust to outliers, and gives feature importance for explanations."},
    "an_strategies": {"id": "Strategi pelatihan ulang (Kaggle → data riil)", "en": "Retraining strategies (Kaggle → real data)"},
    "an_ideals": {"id": "Kriteria, bobot, dan solusi ideal", "en": "Criteria, weights and ideal solutions"},
    "an_ideals_help": {
        "id": "A+ = siswa paling urgen (maksimum untuk benefit, minimum untuk cost), A− = paling tidak urgen. Nilai A± dalam ruang ternormalisasi terbobot (v = w·x/√Σx²).",
        "en": "A+ = the most urgent student (max for benefit, min for cost), A− = the least urgent. A± are in the weighted normalized space (v = w·x/√Σx²)."},
    "an_top_students": {"id": "10 siswa paling urgen dan 10 paling tidak urgen", "en": "10 most and 10 least urgent students"},
    "an_sens_global": {"id": "Stabilitas global: seluruh bobot diacak ±{pct}% sebanyak {n} kali",
                       "en": "Global stability: all weights jittered by ±{pct}%, {n} times"},
    "an_label_kept": {"id": "Label tetap", "en": "Label unchanged"},
    "an_counsel_kept": {"id": "Kelompok Konseling tetap", "en": "Counseling group kept"},
    "an_spearman": {"id": "Korelasi peringkat (Spearman)", "en": "Rank correlation (Spearman)"},
    "an_label_min": {"id": "Iterasi terburuk (label)", "en": "Worst iteration (label)"},
    "an_sens_note": {
        "id": "Bobot hanya menentukan siapa yang masuk 20% Ci teratas (Konseling). Label lain memakai kuartil kriteria, jadi hanya siswa yang keluar/masuk kelompok Konseling yang berpindah label.",
        "en": "Weights only decide who is in the top 20% of Ci (Counseling). The other labels use criterion quartiles, so only students who leave or enter the Counseling group change label."},
    "an_fair_intro": {
        "id": "Memeriksa apakah kesalahan prediksi dan sebaran rekomendasi berbeda antar gender. Gender adalah fitur model (importance kecil); selisih besar menandakan bias.",
        "en": "Checks whether prediction error and the recommendation mix differ by gender. Gender is a model feature (small importance); a large gap signals bias."},
    "an_base_test": {"id": "Grafik aktual vs prediksi memakai model dasar Kaggle pada data uji Kaggle (2.000 baris).",
                     "en": "Actual-vs-predicted uses the Kaggle base model on the Kaggle test set (2,000 rows)."},
    "an_profiles": {"id": "Perbandingan profil bobot", "en": "Weight profile comparison"},
    "an_profiles_note": {
        "id": "Konseling selalu 20% populasi karena ditentukan oleh persentil Ci. Yang berubah antar profil adalah siapa yang masuk 20% teratas; lihat korelasi peringkat di bawah.",
        "en": "Counseling is always 20% of the population because it is set by the Ci percentile. What changes between profiles is who is in the top 20%; see the rank correlation below."},
    "an_profile_corr": {"id": "Korelasi peringkat antar profil (Spearman) dan irisan kelompok Konseling",
                        "en": "Rank correlation between profiles (Spearman) and Counseling-group overlap"},

    # ---- common words ----
    "alternative": {"id": "Alternatif", "en": "Alternative"},
    "score": {"id": "Skor", "en": "Score"},
    "rank": {"id": "Peringkat", "en": "Rank"},
    "criterion": {"id": "Kriteria", "en": "Criterion"},
    "value": {"id": "Nilai", "en": "Value"},
    "weight": {"id": "Bobot", "en": "Weight"},
    "position": {"id": "Posisi (0 = A−, 1 = A+)", "en": "Position (0 = A−, 1 = A+)"},
    "type": {"id": "Jenis", "en": "Type"},
    "benefit": {"id": "benefit (makin tinggi makin urgen)", "en": "benefit (higher = more urgent)"},
    "cost": {"id": "cost (makin rendah makin urgen)", "en": "cost (lower = more urgent)"},
    "count": {"id": "Jumlah", "en": "Count"},
    "students": {"id": "Siswa", "en": "Students"},
    "yes": {"id": "Ya", "en": "Yes"},
    "no": {"id": "Tidak", "en": "No"},
}

FEATURES = {
    "age": {"id": "Usia", "en": "Age"},
    "gender": {"id": "Jenis kelamin", "en": "Gender"},
    "study_hours_per_day": {"id": "Jam belajar per hari", "en": "Study hours per day"},
    "academic_performance": {"id": "Nilai rata-rata rapor", "en": "Academic performance"},
    "exam_pressure": {"id": "Tekanan ujian", "en": "Exam pressure"},
    "stress_level": {"id": "Tingkat stres akademik", "en": "Academic stress level"},
    "sleep_hours": {"id": "Jam tidur", "en": "Sleep hours"},
    "physical_activity": {"id": "Hari olahraga per minggu", "en": "Exercise days per week"},
    "financial_stress": {"id": "Tekanan finansial", "en": "Financial stress"},
    "family_expectation": {"id": "Ekspektasi keluarga", "en": "Family expectation"},
    "burnout_score": {"id": "Skor kelelahan (burnout)", "en": "Burnout score"},
    "rf_anxiety_score": {"id": "Prediksi kecemasan (RF)", "en": "Predicted anxiety (RF)"},
    "anxiety_score": {"id": "Skor kecemasan", "en": "Anxiety score"},
    "preference": {"id": "Nilai preferensi (Ci)", "en": "Preference value (Ci)"},
    "d_plus": {"id": "Jarak ke A+ (D+)", "en": "Distance to A+ (D+)"},
    "d_minus": {"id": "Jarak ke A− (D−)", "en": "Distance to A− (D−)"},
}

FEATURE_HELP = {
    "study_hours_per_day": {"id": "Jam belajar mandiri di luar sekolah (0-14).", "en": "Self-study hours outside school (0-14)."},
    "academic_performance": {"id": "Nilai rata-rata rapor terakhir (0-100).", "en": "Latest report-card average (0-100)."},
    "exam_pressure": {"id": "1 = tidak pernah tertekan, 10 = sangat sering.", "en": "1 = never pressured, 10 = very often."},
    "stress_level": {"id": "0-10, gabungan beban tugas, tugas terlambat, belajar larut malam.", "en": "0-10, combines task load, late tasks, late-night study."},
    "sleep_hours": {"id": "Rata-rata jam tidur malam.", "en": "Average hours of sleep per night."},
    "physical_activity": {"id": "Hari berolahraga ≥20-30 menit dalam seminggu (0-7).", "en": "Days with ≥20-30 min exercise per week (0-7)."},
    "financial_stress": {"id": "0 = uang saku selalu cukup, 10 = tidak pernah cukup.", "en": "0 = pocket money always enough, 10 = never enough."},
    "family_expectation": {"id": "0-10, takut mengecewakan orang tua & tuntutan nilai.", "en": "0-10, fear of disappointing parents & grade demands."},
    "burnout_score": {"id": "0-10, sulit membagi waktu, kelelahan, kehilangan minat.", "en": "0-10, time-splitting trouble, exhaustion, lost interest."},
}

ALTERNATIVES = {
    "Counseling": {"id": "Konseling", "en": "Counseling"},
    "Exercise": {"id": "Olahraga", "en": "Exercise"},
    "Study": {"id": "Belajar", "en": "Study"},
    "Sleep": {"id": "Tidur", "en": "Sleep"},
    "Relaxation": {"id": "Chill/Healing", "en": "Chill/Healing"},
}

# Meaning of each label, from the notebook's step-10 table.
ALT_DESC = {
    "Counseling": {"id": "Ci tertinggi (20% teratas): butuh konseling segera dengan guru BK; rujukan profesional bila perlu.",
                   "en": "Highest Ci (top 20%): needs counseling soon with the school counselor; professional referral if needed."},
    "Exercise": {"id": "Aktivitas fisik adalah masalah utama: program olahraga terjadwal untuk menurunkan ketegangan.",
                 "en": "Physical activity is the main problem: scheduled exercise to lower tension."},
    "Study": {"id": "Ketidakseimbangan belajar terdeteksi: pelatihan manajemen waktu dan strategi belajar.",
              "en": "A study imbalance is detected: time-management and study-strategy coaching."},
    "Sleep": {"id": "Kurang tidur adalah masalah utama: program perbaikan pola tidur (sleep hygiene).",
              "en": "Short sleep is the main problem: a sleep-hygiene program."},
    "Relaxation": {"id": "Prioritas rendah: wellness umum, relaksasi, dan manajemen stres ringan.",
                   "en": "Low priority: general wellness, relaxation and light stress management."},
}

# How a criterion close to A+ reads in a sentence ({v} = the raw value).
DRIVERS = {
    "rf_anxiety_score": {"id": "prediksi kecemasan tinggi ({v:.1f}/10)", "en": "high predicted anxiety ({v:.1f}/10)"},
    "study_hours_per_day": {"id": "jam belajar panjang ({v:.1f} jam/hari)", "en": "long study hours ({v:.1f} h/day)"},
    "academic_performance": {"id": "nilai rapor rendah ({v:.0f})", "en": "low report grades ({v:.0f})"},
    "sleep_hours": {"id": "jam tidur sedikit ({v:.1f} jam)", "en": "short sleep ({v:.1f} h)"},
    "physical_activity": {"id": "jarang olahraga ({v:.1f} hari/minggu)", "en": "little exercise ({v:.1f} days/week)"},
    "financial_stress": {"id": "tekanan finansial tinggi ({v:.1f}/10)", "en": "high financial stress ({v:.1f}/10)"},
    "family_expectation": {"id": "ekspektasi keluarga tinggi ({v:.1f}/10)", "en": "high family expectation ({v:.1f}/10)"},
    "burnout_score": {"id": "kelelahan tinggi ({v:.1f}/10)", "en": "high burnout ({v:.1f}/10)"},
}

# English labels for the questionnaire's answer options (Indonesian = the option text itself).
OPTIONS_EN = {
    "freq5": ["Never", "Rarely", "Sometimes", "Often", "Very often"],
    "agree5": ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"],
    "jajan5": ["Never", "Once in a while", "Neutral", "Often", "Very often"],
    "late_night4": ["Never", "Once", "2-3 times", "4-5 times"],
    "insufficient4": ["Never", "Rarely", "Sometimes", "Often"],
    "late_tasks4": ["None", "1", "2-3", "4-5"],
    "gender": ["Male", "Female"],
    "exercise_days": ["0 days", "1-2 days", "3-4 days", "5-6 days", "7 days"],
}

# Questionnaire items shown in the app (field -> question), same wording as the Google Form.
QUESTIONS = {
    "gender": {"id": "Jenis kelamin", "en": "Gender"},
    "study_hours": {"id": "Rata-rata jam belajar mandiri per hari di luar jam sekolah",
                    "en": "Average self-study hours per day outside school"},
    "late_night": {"id": "Dalam seminggu terakhir, berapa kali Anda belajar sampai larut malam karena tugas/ujian?",
                   "en": "In the last week, how many times did you study late at night for tasks/exams?"},
    "time_insufficient": {"id": "Seberapa sering waktu belajar Anda tidak cukup untuk menyelesaikan seluruh tugas?",
                          "en": "How often is your study time not enough to finish all tasks?"},
    "late_tasks": {"id": "Dalam sebulan terakhir, berapa tugas yang terlambat dikumpulkan?",
                   "en": "In the last month, how many tasks were handed in late?"},
    "report_grade": {"id": "Nilai rata-rata rapor terakhir (0-100)", "en": "Latest report-card average (0-100)"},
    "many_tasks": {"id": "Seberapa sering Anda merasa memiliki terlalu banyak tugas pada waktu yang bersamaan?",
                   "en": "How often do you have too many school tasks at the same time?"},
    "exam_stress": {"id": "Seberapa sering Anda merasa tertekan karena ujian, nilai, atau tuntutan akademik?",
                    "en": "How often do you feel pressured by exams, grades, or academic demands?"},
    "fear_parents": {"id": "Saya takut mengecewakan orang tua jika prestasi saya tidak sesuai harapan mereka",
                     "en": "I am afraid of disappointing my parents if my results miss their expectations"},
    "family_demand": {"id": "Keluarga saya menuntut nilai akademik yang sangat tinggi",
                      "en": "My family demands very high grades"},
    "sleep_duration": {"id": "Rata-rata durasi tidur malam", "en": "Average night sleep duration"},
    "exercise_days": {"id": "Dalam seminggu terakhir, berapa hari Anda berolahraga minimal 20-30 menit?",
                      "en": "In the last week, on how many days did you exercise for at least 20-30 minutes?"},
    "pocket_money": {"id": "Saya memiliki uang saku yang cukup untuk kebutuhan harian di sekolah",
                     "en": "I have enough pocket money for my daily needs at school"},
    "time_split": {"id": "Saya kesulitan membagi waktu antara kegiatan sekolah dan belajar",
                   "en": "I struggle to split my time between school activities and study"},
    "exhausted": {"id": "Saya merasa kelelahan karena banyaknya kegiatan sekolah",
                  "en": "I feel exhausted by the number of school activities"},
    "lost_interest": {"id": "Saya kehilangan minat dan motivasi terhadap belajar maupun sekolah",
                      "en": "I have lost interest and motivation for study and school"},
}


def _pick(table: dict, key: str, lang: str) -> str:
    entry = table.get(key)
    if entry is None:
        return key
    return entry.get(lang) or entry.get(DEFAULT) or key


def t(key: str, lang: str = DEFAULT, **fmt) -> str:
    text = _pick(S, key, lang)
    return text.format(**fmt) if fmt else text


def feature(name: str, lang: str = DEFAULT) -> str:
    return _pick(FEATURES, name, lang)


def feature_help(name: str, lang: str = DEFAULT) -> str | None:
    return FEATURE_HELP.get(name, {}).get(lang)


def alt(name: str, lang: str = DEFAULT) -> str:
    return _pick(ALTERNATIVES, name, lang)


def alt_desc(name: str, lang: str = DEFAULT) -> str:
    return _pick(ALT_DESC, name, lang)


def driver(criterion: str, value: float, lang: str = DEFAULT) -> str:
    return _pick(DRIVERS, criterion, lang).format(v=value)


def question(field: str, lang: str = DEFAULT) -> str:
    return _pick(QUESTIONS, field, lang)


def option_label(scale: str, index: int, option: str, lang: str = DEFAULT) -> str:
    if lang == "en" and scale in OPTIONS_EN and index < len(OPTIONS_EN[scale]):
        return OPTIONS_EN[scale][index]
    return option


def hours_label(hours: float, lang: str = DEFAULT) -> str:
    if hours < 0.5:
        return "Dibawah 30 menit" if lang == "id" else "Under 30 min"
    whole, half = int(hours), (hours - int(hours)) >= 0.5
    if lang == "en":
        return f"{whole} h 30 min" if (whole and half) else (f"{whole} h" if whole else "30 min")
    if whole == 0:
        return "30 menit"
    return f"{whole} jam 30 menit" if half else f"{whole} jam"
