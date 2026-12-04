# JR SMART SLA — Local Dashboard

## Isi folder
- `app.py` — aplikasi dashboard Streamlit.
- `requirements.txt` — daftar package Python.
- `JALANKAN_DASHBOARD.bat` — menjalankan dashboard secara lokal di Windows.

## Dataset yang wajib berada satu folder dengan app.py
Salin lima file CSV dari folder `03_MODELING` ke folder tempat `app.py` disimpan:

1. `JR_SMART_SLA_Kategori_Risiko_Per_Klaim.csv`
2. `JR_SMART_SLA_Prediksi_Seluruh_Snapshot.csv`
3. `JR_SMART_SLA_Daftar_Prioritas_Penanganan.csv`
4. `JR_SMART_SLA_Dashboard_Model_Evaluation.csv`
5. `JR_SMART_SLA_Dashboard_Model_Limitations.csv`

Nama file harus sama persis.

## Instalasi pertama kali
Buka Command Prompt di folder ini, lalu jalankan:

```bat
py -m pip install -r requirements.txt
```

## Menjalankan dashboard
Klik dua kali `JALANKAN_DASHBOARD.bat`.

Atau buka terminal di folder ini dan jalankan melalui Streamlit CLI:

```bat
py -m streamlit run app.py
```

Dashboard akan terbuka pada:
`http://localhost:8501`

Aplikasi ini tidak menggunakan Cloudflare Tunnel dan tidak membuat URL publik.
Untuk menghentikan server, kembali ke jendela Command Prompt lalu tekan `CTRL+C`.

## Catatan
- Koneksi internet hanya dibutuhkan saat instalasi package dan untuk memuat font Google (jika tersedia).
- Dataset bersifat sintetis untuk keperluan akademik.
- Jangan memasukkan data operasional atau data pribadi ke dalam paket tugas.
