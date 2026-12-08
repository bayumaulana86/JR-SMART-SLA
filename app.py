"""JR SMART SLA - titik masuk dashboard (Streamlit). DATA DUMMY.

Dua halaman: Deskriptif (kondisi riil seluruh berkas) dan Prediktif (model, prioritas, tindak lanjut).
Dashboard hanya MEMUAT model yang sudah dilatih (joblib); tidak ada pelatihan ulang.
"""
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent

st.set_page_config(page_title="JR SMART SLA", layout="wide", initial_sidebar_state="expanded")

from jr_common import CSS, render_filter  # noqa: E402  (setelah set_page_config)

st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    """
<div class="jr-banner">
  <div class="jr-kicker">PREDICTIVE CLAIM MONITORING</div>
  <div class="jr-title">JR SMART SLA</div>
  <div class="jr-sub">Predictive Monitoring of Claim Settlement Delays</div>
  <span class="jr-chip">MACHINE LEARNING</span><span class="jr-chip">SLA 30 HARI KERJA</span><span class="jr-chip">SYNTHETIC DATA</span>
</div>
<div class="jr-warn"><b>CATATAN AKADEMIK</b> &nbsp;Seluruh data pada dashboard ini adalah data dummy (sintetis). Skor risiko membantu menentukan
prioritas pemantauan, bukan keputusan otomatis, dan tidak mewakili kinerja operasional yang sebenarnya.</div>
""",
    unsafe_allow_html=True,
)

p1 = st.Page("views/deskriptif.py", title="Kondisi Berkas", icon=":material/monitoring:", default=True, url_path="kondisi")
p2 = st.Page("views/prediktif.py", title="Prediksi dan Tindak Lanjut", icon=":material/psychology:", url_path="prediksi")
halaman = st.navigation([p1, p2], position="hidden")

LOGO = ROOT / "assets" / "logo.png"   # opsional: letakkan file logo sendiri di sini
with st.sidebar:
    if LOGO.exists():
        st.image(str(LOGO), width=190)
    st.markdown('<div style="font-weight:700;font-size:15px;color:#0B3C8C;margin-bottom:6px">HALAMAN</div>', unsafe_allow_html=True)
    st.page_link(p1, label="1  Kondisi Berkas", icon=":material/monitoring:")
    st.page_link(p2, label="2  Prediksi dan Tindak Lanjut", icon=":material/psychology:")
    st.markdown('<hr style="margin:14px 0 12px 0;border:none;border-top:1px solid #DDE4F0">', unsafe_allow_html=True)

render_filter()

# tandai tombol halaman aktif lewat CSS (Streamlit tidak memberi penanda pada page_link)
aktif_href = "prediksi" if halaman.title == p2.title else ""
st.markdown(f"""<style>
a[data-testid="stPageLink-NavLink"][href="{aktif_href}"] {{ background:linear-gradient(100deg,#0B3C8C,#1E6FD9) !important; border-color:#0B3C8C !important;
  box-shadow:0 4px 12px rgba(30,111,217,.35); font-weight:600; }}
a[data-testid="stPageLink-NavLink"][href="{aktif_href}"] * {{ color:#fff !important; }}
</style>""", unsafe_allow_html=True)

halaman.run()

st.markdown('<div class="jr-foot">JR SMART SLA | Projek Akhir Sistem Kecerdasan Buatan, Magister Sistem Informasi, '
            'Telkom University | Data dummy (sintetis)</div>', unsafe_allow_html=True)
