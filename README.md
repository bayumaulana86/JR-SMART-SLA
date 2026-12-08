# JR SMART SLA

Predictive monitoring of claim settlement delays (SLA 30 hari kerja). Projek Akhir Sistem Kecerdasan Buatan, Magister Sistem Informasi, Telkom University (use case UC-05).

**Seluruh data adalah data dummy (sintetis).** Tidak ada data operasional yang sebenarnya. Metrik hanya menunjukkan kemampuan model menemukan pola yang ditanam di generator, bukan kinerja di lapangan.

## Menjalankan dari nol

Butuh Python 3.13.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Dashboard terbuka di http://localhost:8501. Model dimuat dari `models/*.joblib`, tidak ada pelatihan ulang.

Catatan: `scikit-learn` harus 1.6.1 karena model dilatih di Colab dengan versi itu.

## Isi repo

| Folder/file | Isi |
|---|---|
| `app.py` | Titik masuk dashboard Streamlit (banner, filter bersama, navigasi 2 halaman) |
| `views/deskriptif.py` | Halaman 1: kondisi riil seluruh berkas (peta, aging, tren, segmen waktu, nilai tertahan, heatmap, Pareto) |
| `views/prediktif.py` | Halaman 2: prediksi risiko, matriks kuadran, daftar berkas + popup detail + unduh CSV, performa model, simulasi |
| `jr_common.py` | Tema, ikon, pemuat data, aturan tindak lanjut, filter |
| `jr_features.py` | Feature engineering (dipakai pipeline di dalam model) |
| `models/` | 4 model joblib (klasifikasi dan regresi, Titik 1 dan 2) + `Model_Config.json` (threshold, seed) |
| `data/` | Hasil skor, data bersih, metrik, pentingnya fitur, log cleaning, aturan tindak lanjut |
| `notebooks/` | 01 generator data, 02 cleaning dan EDA, 03 pipeline dan baseline, 04 Gradient Boosting dan regresi, 05 evaluasi, SHAP, skor |

## Ringkasan model

- Klasifikasi `langgar_sla` (total proses lebih dari 30 HK): Gradient Boosting vs Logistic Regression (baseline).
- Regresi `durasi_total`: Gradient Boosting vs Ridge (baseline).
- Dua titik prediksi: Titik 1 (tagihan baru diterima), Titik 2 (verifikasi selesai).
- Satu pipeline (preprocessing + model), stratified split 80/20, seed 20261208, cross-validation dan tuning, threshold dari prediksi out-of-fold.
- Tindak lanjut disarankan berasal dari aturan yang dapat diubah di `data/JR_SMART_SLA_Aturan_Tindak_Lanjut.csv` dan `data/aturan_parameter.json` (asumsi kelompok, belum divalidasi).

## Ringkasan data dan hasil (data sintetis)

- Dataset dummy: 47.049 baris, seed tetap, 31 kolom; sinyal yang ditanam dan data kotor didokumentasikan di notebook 01. Setelah cleaning tersisa 40.246 berkas (33.305 selesai dibayar, 6.941 outstanding).
- Kelas positif `langgar_sla`: 14,5% dari berkas selesai (rentang tugas 5-15%).
- Klasifikasi pada data uji (PR-AUC, tanpa model 0,145): Titik 1 Gradient Boosting 0,803 vs Logistic Regression 0,802; Titik 2 0,816 vs 0,811.
- Kategori risiko per titik: Tinggi = probabilitas ≥ threshold F2; Sedang = probabilitas ≥ batas dengan recall out-of-fold 90%; Rendah = di bawahnya. Keduanya dihitung di notebook 04 dari prediksi out-of-fold data latih dan disimpan di `models/JR_SMART_SLA_Model_Config.json`; dashboard hanya membaca. Probabilitas dibulatkan 2 desimal sebelum dikategorikan.
- Regresi `durasi_total_hk` (MAE, tebak median 7,2 HK): Titik 1 3,95 HK; Titik 2 3,76 HK (Gradient Boosting).
- Angka ini hanya menunjukkan model menemukan pola yang ditanam generator, terutama lama penagihan RS, dan bukan kinerja operasional.

## Keterbatasan

Data sintetis; parameter SLA adalah asumsi kelompok; berkas yang belum ditagih RS tidak diberi skor (lebih dari separuh berkas outstanding); ada bias berkas belum selesai (right-censoring), berkas yang sangat macet tidak pernah punya label; selisih Gradient Boosting dan baseline kecil; skor adalah alat bantu prioritas, bukan keputusan otomatis.
