from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components

# ============================================================
# JR SMART SLA — LOCAL EXECUTIVE DASHBOARD
# Jalankan dari laptop; tidak menggunakan Cloudflare Tunnel.
# ============================================================

st.set_page_config(
    page_title="JR SMART SLA | Executive Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent

FILES = {
    "kategori": APP_DIR / "JR_SMART_SLA_Kategori_Risiko_Per_Klaim.csv",
    "snapshot": APP_DIR / "JR_SMART_SLA_Prediksi_Seluruh_Snapshot.csv",
    "prioritas": APP_DIR / "JR_SMART_SLA_Daftar_Prioritas_Penanganan.csv",
    "evaluasi": APP_DIR / "JR_SMART_SLA_Dashboard_Model_Evaluation.csv",
    "keterbatasan": APP_DIR / "JR_SMART_SLA_Dashboard_Model_Limitations.csv",
}

STAGE_ORDER = [
    "PENGAJUAN_AWAL",
    "DOKUMEN_LENGKAP",
    "VERIFIKASI_JRCARE_SELESAI",
    "REVIEW_PELAYANAN",
    "PERSETUJUAN_PEJABAT",
    "OTORISASI_KANWIL_KACAB",
    "PROSES_KEUANGAN",
]

RISK_ORDER = ["RISIKO TINGGI", "RISIKO SEDANG", "RISIKO RENDAH"]
RISK_COLORS = {
    "RISIKO TINGGI": "#E45C65",
    "RISIKO SEDANG": "#F2B84B",
    "RISIKO RENDAH": "#16A394",
}
CHART_PALETTE = [
    "#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F",
    "#EDC948", "#B07AA1", "#2D8CBE", "#E76F51", "#8F63B8",
]
REGION_PALETTE = px.colors.qualitative.Dark24 + px.colors.qualitative.Vivid
STAGE_COLORS = {
    stage.replace("_", " ").title(): CHART_PALETTE[index % len(CHART_PALETTE)]
    for index, stage in enumerate(STAGE_ORDER)
}

# -------------------- DESIGN SYSTEM --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root {
  --navy:#102A43; --navy2:#173F5F; --teal:#13A89E; --blue:#4D9DE0;
  --amber:#F4B942; --red:#E85D5D; --ink:#243B53; --muted:#829AB1;
  --line:#E5EDF4; --canvas:#F4F7FB;
}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:var(--canvas); color:var(--ink);}
.block-container {max-width:1540px; padding:1.05rem 2rem 2.4rem;}
header[data-testid="stHeader"] {background:transparent;}
footer, #MainMenu {visibility:hidden;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#102A43 0%,#173F5F 100%);}
[data-testid="stSidebar"] * {color:#EAF4FA;}
/* Teks pilihan dropdown sidebar dibuat hitam agar jelas di atas latar putih. */
[data-testid="stSidebar"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] {
  color:#000000 !important;
  -webkit-text-fill-color:#000000 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg {fill:#486581 !important;}
[data-baseweb="popover"] [role="option"],
[data-baseweb="popover"] [role="option"] * {color:#000000 !important;}
/* Streamlit 1.61 uses React Aria rather than BaseWeb for selectbox widgets. */
[data-testid="stSidebar"] [data-testid="stSelectbox"] input[role="combobox"] {
  color:#000000 !important;
  -webkit-text-fill-color:#000000 !important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="option"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"] * {
  color:#000000 !important;
  -webkit-text-fill-color:#000000 !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
  font-family:Manrope,sans-serif;font-size:1.2rem;font-weight:800;
}
[data-testid="stSidebar"] hr {border-color:#31536D;}
[data-testid="stSidebar"] label {font-size:.82rem;font-weight:600;}
.stSelectbox [data-baseweb="select"] {border-radius:10px;}
.section-head {display:flex;align-items:center;gap:10px;margin:1.25rem 0 .72rem;}
.section-head .dot {width:8px;height:8px;border-radius:50%;background:var(--teal);
  box-shadow:0 0 0 5px #13A89E20;}
.section-head span {font:800 1rem Manrope,sans-serif;color:var(--navy);letter-spacing:-.2px;}
.section-sub {color:var(--muted);font-size:.76rem;margin:-.4rem 0 .8rem 18px;}
.panel-title {font:700 .9rem Manrope,sans-serif;color:var(--navy);margin:0 0 2px;}
.panel-note {font-size:.72rem;color:var(--muted);margin-bottom:8px;}
div[data-testid="stPlotlyChart"] {background:#fff;border:1px solid var(--line);
  border-radius:16px;padding:7px 7px 0;box-shadow:0 5px 20px #102A4308;}
div[data-testid="stDataFrame"] {background:#fff;border:2px solid #AFC1D3;
  border-radius:14px;overflow:hidden;box-shadow:0 4px 14px #102A430D;}
div[data-testid="stExpander"] {background:#fff;border:1px solid var(--line);border-radius:12px;}
.stCaption {color:var(--muted);}
hr {border-color:var(--line);}
@media(max-width:900px){.block-container{padding:1rem .8rem 2rem;}}
</style>
""", unsafe_allow_html=True)


# -------------------- DATA LOADING --------------------
@st.cache_data(show_spinner="Memuat dataset JR SMART SLA...")
def load_csv(path_string: str) -> pd.DataFrame:
    return pd.read_csv(path_string, low_memory=False)

missing_files = [path.name for path in FILES.values() if not path.is_file()]
if missing_files:
    st.error("Dataset belum lengkap. File berikut belum ditemukan:")
    for filename in missing_files:
        st.write(f"• `{filename}`")
    st.info(
        "Pastikan kelima file CSV berada satu folder dengan `app.py` "
        "(folder 03_MODELING). Nama file harus sama persis."
    )
    st.stop()

try:
    kategori_df = load_csv(str(FILES["kategori"]))
    snapshot_df = load_csv(str(FILES["snapshot"]))
    prioritas_df = load_csv(str(FILES["prioritas"]))
    evaluasi_df = load_csv(str(FILES["evaluasi"]))
    keterbatasan_df = load_csv(str(FILES["keterbatasan"]))
except Exception as exc:
    st.error(f"Gagal membaca dataset: {exc}")
    st.stop()

required_kategori = {
    "CLAIM_ID", "CURRENT_STAGE", "NAMA_WILAYAH", "PROBABILITAS_BREACH",
    "KATEGORI_RISIKO", "PRIORITAS_PENANGANAN", "SNAPSHOT_NUMBER",
}
missing_cols = sorted(required_kategori - set(kategori_df.columns))
if missing_cols:
    st.error("Kolom dataset kategori risiko belum lengkap: " + ", ".join(missing_cols))
    st.stop()

required_snapshot = {"CURRENT_STAGE", "PROBABILITAS_BREACH"}
missing_snapshot = sorted(required_snapshot - set(snapshot_df.columns))
if missing_snapshot:
    st.error("Kolom dataset snapshot belum lengkap: " + ", ".join(missing_snapshot))
    st.stop()

kategori_df = kategori_df.copy()
snapshot_df = snapshot_df.copy()
kategori_df["SNAPSHOT_NUMBER"] = pd.to_numeric(
    kategori_df["SNAPSHOT_NUMBER"], errors="coerce"
)
kategori_df["PROBABILITAS_BREACH"] = pd.to_numeric(
    kategori_df["PROBABILITAS_BREACH"], errors="coerce"
)
snapshot_df["PROBABILITAS_BREACH"] = pd.to_numeric(
    snapshot_df["PROBABILITAS_BREACH"], errors="coerce"
)

# Snapshot terkini per klaim digunakan untuk ringkasan seluruh tahapan.
latest_df = (
    kategori_df.sort_values(["CLAIM_ID", "SNAPSHOT_NUMBER"])
    .drop_duplicates("CLAIM_ID", keep="last")
    .copy()
)

# -------------------- SIDEBAR FILTER --------------------
st.sidebar.markdown("## JR SMART SLA")
st.sidebar.caption("PREDICTIVE CLAIM MONITORING")
st.sidebar.markdown("---")
st.sidebar.markdown("### FILTER MONITORING")

wilayah_source = latest_df if "NAMA_WILAYAH" in latest_df.columns else kategori_df
wilayah_options = ["Seluruh Wilayah"] + sorted(
    wilayah_source["NAMA_WILAYAH"].dropna().astype(str).unique().tolist()
)

available_stages = snapshot_df["CURRENT_STAGE"].dropna().astype(str).unique().tolist()
ordered_stages = [stage for stage in STAGE_ORDER if stage in available_stages]
ordered_stages += sorted(stage for stage in available_stages if stage not in STAGE_ORDER)
stage_options = ["Seluruh Tahapan"] + ordered_stages

selected_wilayah = st.sidebar.selectbox(
    "Wilayah", wilayah_options, key="filter_wilayah"
)
selected_stage = st.sidebar.selectbox(
    "Tahapan Proses", stage_options, key="filter_tahapan_proses"
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "<div style='font-size:.72rem;color:#B8CFDF;line-height:1.7'>"
    "Academic project<br>100% Synthetic Data<br>"
    "Decision Support — Not Automated Decision<br>"
    "Local application"
    "</div>",
    unsafe_allow_html=True,
)

# -------------------- FILTER APPLICATION --------------------
# Dataset kategori risiko berisi satu baris ringkasan per klaim,
# sedangkan dataset snapshot berisi seluruh tahapan proses.
# Karena itu, pilihan tahapan harus mengambil baris dari snapshot_df,
# bukan dari latest_df/kategori_df yang hanya merepresentasikan snapshot terakhir.

# Tambahkan atribut kategori risiko dan prioritas per klaim ke setiap snapshot.
# Kolom yang sudah tersedia di snapshot_df tetap dipertahankan.
claim_attributes = ["CLAIM_ID"]
for col in ["KATEGORI_RISIKO", "PRIORITAS_PENANGANAN"]:
    if col in kategori_df.columns and col not in snapshot_df.columns:
        claim_attributes.append(col)
if "NAMA_WILAYAH" in kategori_df.columns and "NAMA_WILAYAH" not in snapshot_df.columns:
    claim_attributes.append("NAMA_WILAYAH")

snapshot_enriched_df = snapshot_df.copy()
if len(claim_attributes) > 1:
    claim_lookup = kategori_df[claim_attributes].drop_duplicates("CLAIM_ID")
    snapshot_enriched_df = snapshot_enriched_df.merge(
        claim_lookup, on="CLAIM_ID", how="left", validate="many_to_one"
    )

# Semua tahapan = satu snapshot terkini per klaim.
# Tahapan tertentu = snapshot klaim pada tahapan yang dipilih.
if selected_stage == "Seluruh Tahapan":
    filtered_df = latest_df.copy()
else:
    filtered_df = snapshot_enriched_df[
        snapshot_enriched_df["CURRENT_STAGE"].astype(str) == selected_stage
    ].copy()

if selected_wilayah != "Seluruh Wilayah" and "NAMA_WILAYAH" in filtered_df.columns:
    filtered_df = filtered_df[
        filtered_df["NAMA_WILAYAH"].astype(str) == selected_wilayah
    ]

# Terapkan kedua filter ke grafik probabilitas tahapan agar hasil ikut berubah.
stage_df = snapshot_enriched_df.copy()
if selected_wilayah != "Seluruh Wilayah" and "NAMA_WILAYAH" in stage_df.columns:
    stage_df = stage_df[
        stage_df["NAMA_WILAYAH"].astype(str) == selected_wilayah
    ]
if selected_stage != "Seluruh Tahapan":
    stage_df = stage_df[
        stage_df["CURRENT_STAGE"].astype(str) == selected_stage
    ]

# Pastikan kolom yang dipakai KPI dan tabel tersedia setelah penggabungan.
missing_dashboard_cols = [
    col for col in ["CLAIM_ID", "PROBABILITAS_BREACH", "KATEGORI_RISIKO"]
    if col not in filtered_df.columns
]
if missing_dashboard_cols:
    st.error(
        "Kolom dashboard belum tersedia setelah penggabungan data: "
        + ", ".join(missing_dashboard_cols)
    )
    st.stop()

# -------------------- HERO --------------------
components.html("""
<div style="font-family:'DM Sans',Arial,sans-serif;position:relative;overflow:hidden;
background:linear-gradient(112deg,#102A43 0%,#174D68 58%,#0B817D 100%);
border-radius:19px;padding:23px 28px;color:white;min-height:145px;box-sizing:border-box;">
  <div style="position:absolute;width:260px;height:260px;border:1px solid #ffffff18;
  border-radius:50%;right:70px;top:-150px;box-shadow:0 0 0 28px #ffffff08,0 0 0 58px #ffffff05;"></div>
  <div style="position:absolute;width:170px;height:170px;background:#6EE7D733;
  filter:blur(45px);right:8%;bottom:-110px;border-radius:50%;"></div>
  <div style="position:relative;z-index:1;">
    <div style="font-size:10px;letter-spacing:2.2px;font-weight:700;color:#A7F3E8;">
      CLAIM SETTLEMENT INTELLIGENCE
    </div>
    <div style="font:800 31px 'Manrope',Arial,sans-serif;letter-spacing:-1px;margin:6px 0 1px;">
      JR SMART SLA
    </div>
    <div style="font-size:14px;color:#E1F3F6;">
      Predictive Monitoring of Claim Settlement Delays
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:15px;">
      <span style="font-size:10px;background:#ffffff18;border:1px solid #ffffff25;
      border-radius:20px;padding:5px 10px;">MACHINE LEARNING</span>
      <span style="font-size:10px;background:#ffffff18;border:1px solid #ffffff25;
      border-radius:20px;padding:5px 10px;">SLA 14 HARI KERJA</span>
      <span style="font-size:10px;background:#ffffff18;border:1px solid #ffffff25;
      border-radius:20px;padding:5px 10px;">SYNTHETIC DATA</span>
    </div>
  </div>
</div>
""", height=160, scrolling=False)

st.markdown("""
<div style="background:#FFF9E9;border:1px solid #F3D68A;border-radius:10px;
padding:10px 14px;margin:10px 0 15px;font-size:12px;color:#795B19;">
<b>CATATAN AKADEMIK</b> &nbsp; Seluruh data pada dashboard ini merupakan data sintetis.
Hasil prediksi merupakan indikasi risiko untuk membantu prioritas monitoring, bukan keputusan
otomatis dan belum mewakili kinerja pada data operasional sebenarnya.
</div>
""", unsafe_allow_html=True)

# -------------------- KPI --------------------
total_claim = int(filtered_df["CLAIM_ID"].nunique())
high_risk = int((filtered_df["KATEGORI_RISIKO"] == "RISIKO TINGGI").sum())
medium_risk = int((filtered_df["KATEGORI_RISIKO"] == "RISIKO SEDANG").sum())
mean_prob = (
    float(filtered_df["PROBABILITAS_BREACH"].mean() * 100)
    if total_claim else 0.0
)

st.markdown(
    '<div class="section-head"><i class="dot"></i><span>Ringkasan Monitoring</span></div>',
    unsafe_allow_html=True,
)

kpi_html = """
<div id="kpi-wrap" style="font-family:'DM Sans',Arial,sans-serif;display:grid;
grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;">
  <div class="kpi"><div class="kpi-top"><span>Total Klaim</span><b class="blue">01</b></div>
    <div class="kpi-value" data-value="__TOTAL__" data-format="int">0</div>
    <div class="kpi-foot"><i class="blue-dot"></i>Klaim sesuai filter</div></div>
  <div class="kpi"><div class="kpi-top"><span>Risiko Tinggi</span><b class="red">02</b></div>
    <div class="kpi-value" data-value="__HIGH__" data-format="int">0</div>
    <div class="kpi-foot"><i class="red-dot"></i>Prioritas intervensi</div></div>
  <div class="kpi"><div class="kpi-top"><span>Risiko Sedang</span><b class="amber">03</b></div>
    <div class="kpi-value" data-value="__MEDIUM__" data-format="int">0</div>
    <div class="kpi-foot"><i class="amber-dot"></i>Perlu pemantauan</div></div>
  <div class="kpi"><div class="kpi-top"><span>Rata-rata Probabilitas Breach</span><b class="teal">04</b></div>
    <div class="kpi-value" data-value="__PROB__" data-format="pct">0%</div>
    <div class="kpi-foot"><i class="teal-dot"></i>Peluang breach SLA 14 hari</div></div>
</div>
<style>
.kpi{border:1px solid;border-radius:15px;padding:14px 16px 13px;
box-shadow:0 5px 20px #102A4308;transition:transform .2s ease,box-shadow .2s ease;min-width:0;}
.kpi:hover{transform:translateY(-3px);box-shadow:0 12px 26px #102A4315;}
#kpi-wrap .kpi:nth-child(1){background:#EAF4FF;border-color:#B7D7F2;}
#kpi-wrap .kpi:nth-child(2){background:#FFF0F2;border-color:#F4BCC4;}
#kpi-wrap .kpi:nth-child(3){background:#FFF3E8;border-color:#F2C6A0;}
#kpi-wrap .kpi:nth-child(4){background:#FFF9DC;border-color:#EBD477;}
.kpi-top{display:flex;justify-content:space-between;align-items:center;color:#627D98;
font-size:11px;font-weight:700;}
.kpi-top b{font-size:10px;border-radius:7px;padding:5px 7px;}
.kpi-top .blue{background:#EAF3FF;color:#3478C8}.kpi-top .red{background:#FFF0EF;color:#D94B4B}
.kpi-top .amber{background:#FFF6E5;color:#B77A13}.kpi-top .teal{background:#E7F8F4;color:#0B887D}
.kpi-value{font:800 27px 'Manrope',Arial,sans-serif;color:#102A43;letter-spacing:-.8px;margin:9px 0 5px;}
.kpi-foot{display:flex;align-items:center;gap:6px;font-size:10px;color:#829AB1;}
.kpi-foot i{width:6px;height:6px;border-radius:50%;display:inline-block}
.blue-dot{background:#4D9DE0}.red-dot{background:#E85D5D}
.amber-dot{background:#F4B942}.teal-dot{background:#13A89E}
@media(max-width:760px){#kpi-wrap{grid-template-columns:repeat(2,minmax(0,1fr)) !important;}}
</style>
<script>
(function(){
 const nodes=document.querySelectorAll('#kpi-wrap .kpi-value');
 nodes.forEach(el=>{
   const target=Number(el.dataset.value||0), pct=el.dataset.format==='pct';
   const start=performance.now(), duration=750;
   function tick(now){
     const p=Math.min((now-start)/duration,1), eased=1-Math.pow(1-p,3);
     const value=target*eased;
     el.textContent=pct?value.toFixed(2)+'%':Math.round(value).toLocaleString('en-US');
     if(p<1) requestAnimationFrame(tick);
   }
   requestAnimationFrame(tick);
 });
})();
</script>
"""
kpi_html = (
    kpi_html.replace("__TOTAL__", str(total_claim))
    .replace("__HIGH__", str(high_risk))
    .replace("__MEDIUM__", str(medium_risk))
    .replace("__PROB__", f"{mean_prob:.2f}")
)
components.html(kpi_html, height=128, scrolling=False)
probability_scope = (
    "snapshot terbaru per klaim"
    if selected_stage == "Seluruh Tahapan"
    else f"snapshot tahap {selected_stage.replace('_', ' ').title()}"
)
st.caption(
    "Probabilitas breach adalah estimasi model bahwa total penyelesaian klaim "
    f"akan melebihi SLA 14 hari kerja, dirata-ratakan pada {probability_scope}. "
    "Ini bukan persentase breach aktual atau kepastian untuk satu klaim."
)
if selected_stage != "Seluruh Tahapan":
    st.caption(
        "Setiap klaim memiliki snapshot pada semua tahapan, sehingga total klaim "
        "tetap sama. Kategori risiko menunjukkan klasifikasi akhir; probabilitas "
        "mengikuti snapshot tahapan yang dipilih."
    )

# -------------------- CHARTS --------------------
st.markdown(
    '<div class="section-head"><i class="dot"></i><span>Analisis Risiko dan Proses</span></div>',
    unsafe_allow_html=True,
)

risk_df = (
    filtered_df["KATEGORI_RISIKO"].value_counts()
    .reindex(RISK_ORDER, fill_value=0)
    .rename_axis("Kategori Risiko")
    .reset_index(name="Jumlah Klaim")
)

stage_summary = (
    stage_df.groupby("CURRENT_STAGE")["PROBABILITAS_BREACH"]
    .mean().mul(100).reindex(ordered_stages).dropna()
    .rename("Probabilitas (%)").reset_index()
)
stage_summary["Tahapan"] = (
    stage_summary["CURRENT_STAGE"].astype(str).str.replace("_", " ").str.title()
)
stage_summary = stage_summary.sort_values("Probabilitas (%)", ascending=False)

region_col = "NAMA_WILAYAH"
if region_col in latest_df.columns:
    regional_df = latest_df.copy()
    if selected_stage != "Seluruh Tahapan":
        regional_df = snapshot_enriched_df[
            snapshot_enriched_df["CURRENT_STAGE"].astype(str) == selected_stage
        ].copy()

    region_summary = (
        regional_df.groupby(region_col)
        .agg(
            Total=("CLAIM_ID", "nunique"),
            Risiko_Tinggi=("KATEGORI_RISIKO", lambda s: (s == "RISIKO TINGGI").sum()),
            Risiko_Sedang=("KATEGORI_RISIKO", lambda s: (s == "RISIKO SEDANG").sum()),
            Probabilitas_Rata_Rata=("PROBABILITAS_BREACH", "mean"),
        )
        .reset_index()
        .sort_values("Risiko_Tinggi", ascending=False)
    )
    region_summary["Probabilitas_Rata_Rata"] *= 100
else:
    region_summary = pd.DataFrame(columns=[
        region_col, "Total", "Risiko_Tinggi", "Risiko_Sedang",
        "Probabilitas_Rata_Rata",
    ])

col1, col2 = st.columns([0.86, 1.4], gap="medium")
with col1:
    st.markdown(
        '<div class="panel-title">Komposisi Kategori Risiko</div>'
        '<div class="panel-note">Proporsi risiko pada klaim terfilter</div>',
        unsafe_allow_html=True,
    )
    fig = go.Figure(go.Pie(
        labels=risk_df["Kategori Risiko"],
        values=risk_df["Jumlah Klaim"],
        hole=0.72,
        sort=False,
        direction="clockwise",
        marker=dict(
            colors=[RISK_COLORS[x] for x in risk_df["Kategori Risiko"]],
            line=dict(color="white", width=4),
        ),
        textinfo="percent",
        textfont=dict(size=11, color="white"),
        hovertemplate="<b>%{label}</b><br>%{value:,} klaim<br>%{percent}<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{total_claim:,}</b><br><span style='font-size:10px;color:#829AB1'>KLAIM</span>",
        x=0.5, y=0.5, showarrow=False, font=dict(size=19, color="#102A43"),
    )
    fig.update_layout(
        height=300, margin=dict(l=4, r=4, t=8, b=5), showlegend=True,
        legend=dict(orientation="h", y=-0.06, x=0.5, xanchor="center", font=dict(size=9)),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#486581"),
    )
    st.plotly_chart(
        fig, use_container_width=True,
        config={"displayModeBar": True, "displaylogo": False, "scrollZoom": False},
    )

with col2:
    st.markdown(
        '<div class="panel-title">Probabilitas Breach per Tahapan</div>'
            '<div class="panel-note">Rata-rata probabilitas pada tahapan terpilih'
            ' dan wilayah terpilih</div>',
        unsafe_allow_html=True,
    )
    fig2 = px.bar(
        stage_summary, x="Probabilitas (%)", y="Tahapan", orientation="h",
        text="Probabilitas (%)", color="Tahapan",
        color_discrete_map=STAGE_COLORS,
    )
    fig2.update_traces(
        texttemplate="%{text:.1f}%", textposition="outside",
        marker_line_width=0, cliponaxis=False,
        hovertemplate="%{y}<br>Probabilitas: %{x:.2f}%<extra></extra>",
    )
    fig2.update_layout(
        height=300, margin=dict(l=5, r=48, t=8, b=8), coloraxis_showscale=False,
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="", ticksuffix="%", gridcolor="#EDF2F7", zeroline=False),
        yaxis=dict(title="", tickfont=dict(size=10)),
        font=dict(family="DM Sans", size=10, color="#486581"),
    )
    st.plotly_chart(
        fig2, use_container_width=True,
        config={"displayModeBar": True, "displaylogo": False},
    )

if not region_summary.empty:
    region_col_chart, quadrant_col = st.columns([1.1, 1], gap="medium")
    region_plot = region_summary.nlargest(10, "Risiko_Tinggi").sort_values(
        "Risiko_Tinggi", ascending=False
    )
    region_color_map = {
        region: REGION_PALETTE[index % len(REGION_PALETTE)]
        for index, region in enumerate(sorted(region_summary[region_col].astype(str).unique()))
    }
    fig3 = px.bar(
        region_plot, x="Risiko_Tinggi", y=region_col, orientation="h",
        text="Risiko_Tinggi", color=region_col,
        color_discrete_map=region_color_map,
        hover_data={"Total": True, "Risiko_Tinggi": True},
    )
    fig3.update_traces(
        textposition="outside", cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Risiko tinggi: %{x:,}"
                      "<br>Total klaim: %{customdata[0]:,}<extra></extra>",
    )
    fig3.update_layout(
        height=380,
        margin=dict(l=5, r=35, t=5, b=5), coloraxis_showscale=False,
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Jumlah klaim risiko tinggi", gridcolor="#EDF2F7"),
        yaxis=dict(title="", tickfont=dict(size=9)),
        font=dict(family="DM Sans", size=10, color="#486581"),
    )

    portfolio_mean_probability = float(regional_df["PROBABILITAS_BREACH"].mean() * 100)
    median_region_volume = float(region_summary["Total"].median())

    def assign_quadrant(row: pd.Series) -> str:
        high_probability = row["Probabilitas_Rata_Rata"] >= portfolio_mean_probability
        high_volume = row["Total"] >= median_region_volume
        if high_probability and high_volume:
            return "Prioritas utama"
        if high_probability:
            return "Risiko tinggi, volume rendah"
        if high_volume:
            return "Volume tinggi, risiko relatif rendah"
        return "Risiko dan volume relatif rendah"

    region_summary["Kuadran"] = region_summary.apply(assign_quadrant, axis=1)
    quadrant_colors = {
        "Prioritas utama": "#E15759",
        "Risiko tinggi, volume rendah": "#F28E2B",
        "Volume tinggi, risiko relatif rendah": "#4E79A7",
        "Risiko dan volume relatif rendah": "#59A14F",
    }
    fig4 = px.scatter(
        region_summary,
        x="Probabilitas_Rata_Rata",
        y="Total",
        color="Kuadran",
        text=region_col,
        custom_data=["Risiko_Tinggi", "Risiko_Sedang"],
        color_discrete_map=quadrant_colors,
    )
    fig4.update_traces(
        mode="markers+text",
        marker=dict(size=10, line=dict(color="white", width=1)),
        textposition="top center",
        textfont=dict(size=8),
        hovertemplate=(
            "<b>%{text}</b><br>Rata-rata peluang breach: %{x:.2f}%"
            "<br>Jumlah klaim: %{y:,}"
            "<br>Risiko tinggi: %{customdata[0]:,}"
            "<br>Risiko sedang: %{customdata[1]:,}<extra></extra>"
        ),
    )
    fig4.add_vline(
        x=portfolio_mean_probability, line_dash="dash", line_color="#52677D",
    )
    fig4.add_hline(
        y=median_region_volume, line_dash="dash", line_color="#52677D",
    )
    if selected_wilayah != "Seluruh Wilayah":
        selected_region = region_summary[region_summary[region_col] == selected_wilayah]
        if not selected_region.empty:
            fig4.add_trace(go.Scatter(
                x=selected_region["Probabilitas_Rata_Rata"],
                y=selected_region["Total"],
                mode="markers",
                marker=dict(
                    symbol="circle-open", size=19,
                    line=dict(color="#102A43", width=2),
                ),
                name="Wilayah terpilih",
                hoverinfo="skip",
                showlegend=False,
            ))
    fig4.update_layout(
        height=570, margin=dict(l=8, r=12, t=10, b=48),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            title="", orientation="h", y=-0.2, x=0.5,
            xanchor="center", font=dict(size=8),
        ),
        xaxis=dict(
            title="Rata-rata probabilitas breach >14 hari kerja",
            ticksuffix="%", gridcolor="#EDF2F7", rangemode="tozero",
        ),
        yaxis=dict(title="Jumlah klaim unik", gridcolor="#EDF2F7"),
        font=dict(family="DM Sans", size=9, color="#486581"),
    )

    with region_col_chart.container(border=True):
        st.markdown(
            '<div class="panel-title">Wilayah dengan Risiko Tinggi Terbanyak</div>'
            '<div class="panel-note">Top 10 wilayah berdasarkan jumlah klaim risiko tinggi.</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            fig3, width="stretch",
            config={"displayModeBar": True, "displaylogo": False},
        )

    with quadrant_col.container(border=True):
        st.markdown(
            '<div class="panel-title">Matriks Volume dan Risiko SLA 14 Hari</div>'
            '<div class="panel-note">X: rata-rata peluang breach; Y: jumlah klaim unik. '
            'Garis putus-putus = rerata portofolio dan median volume, bukan target resmi.</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            fig4, width="stretch",
            config={"displayModeBar": True, "displaylogo": False},
        )
        st.caption(
            "Prioritas utama = volume dan peluang breach di atas benchmark. "
            "Filter wilayah menyorot titik terpilih; perbandingan tetap menampilkan semua wilayah."
        )

# -------------------- PRIORITY TABLE --------------------
st.markdown(
    '<div class="section-head"><i class="dot"></i><span>Daftar Prioritas Penanganan</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="section-sub">10 klaim dengan probabilitas breach tertinggi sesuai filter monitoring.</div>',
    unsafe_allow_html=True,
)

top = filtered_df.sort_values("PROBABILITAS_BREACH", ascending=False).head(10).copy()
show_cols = [
    "CLAIM_ID", "CURRENT_STAGE", "NAMA_WILAYAH", "PROBABILITAS_BREACH",
    "KATEGORI_RISIKO", "PRIORITAS_PENANGANAN",
]
top = top[[col for col in show_cols if col in top.columns]]
if "PROBABILITAS_BREACH" in top.columns:
    top["PROBABILITAS_BREACH"] = top["PROBABILITAS_BREACH"].map(
        lambda value: f"{value * 100:.1f}%" if pd.notna(value) else "-"
    )
if "CURRENT_STAGE" in top.columns:
    top["CURRENT_STAGE"] = (
        top["CURRENT_STAGE"].astype(str).str.replace("_", " ").str.title()
    )
top = top.rename(columns={
    "CLAIM_ID": "ID Klaim",
    "CURRENT_STAGE": "Tahapan Proses",
    "NAMA_WILAYAH": "Wilayah",
    "PROBABILITAS_BREACH": "Probabilitas Breach",
    "KATEGORI_RISIKO": "Kategori Risiko",
    "PRIORITAS_PENANGANAN": "Prioritas",
})
st.dataframe(top, hide_index=True, use_container_width=True, height=370)

latest_risk_df = latest_df.copy()
if selected_wilayah != "Seluruh Wilayah" and "NAMA_WILAYAH" in latest_risk_df.columns:
    latest_risk_df = latest_risk_df[
        latest_risk_df["NAMA_WILAYAH"].astype(str) == selected_wilayah
    ]
all_priority_risks = latest_risk_df[
    latest_risk_df["KATEGORI_RISIKO"].isin(["RISIKO TINGGI", "RISIKO SEDANG"])
].sort_values("PROBABILITAS_BREACH", ascending=False).copy()
high_risk_count = int((all_priority_risks["KATEGORI_RISIKO"] == "RISIKO TINGGI").sum())
medium_risk_count = int((all_priority_risks["KATEGORI_RISIKO"] == "RISIKO SEDANG").sum())

with st.expander(
    f"Lihat seluruh klaim risiko tinggi dan sedang ({len(all_priority_risks):,})"
):
    st.caption(
        f"Snapshot terbaru per klaim: {high_risk_count:,} risiko tinggi dan "
        f"{medium_risk_count:,} risiko sedang. Daftar ini mengikuti filter wilayah, "
        "namun tidak berubah saat filter tahapan diubah."
    )
    detail_cols = [
        "CLAIM_ID", "CURRENT_STAGE", "NAMA_WILAYAH", "PROBABILITAS_BREACH",
        "ELAPSED_END_TO_END_HARI_KERJA", "JUMLAH_DOKUMEN_BELUM_LENGKAP",
        "KATEGORI_RISIKO", "PRIORITAS_PENANGANAN",
    ]
    available_detail_cols = [
        col for col in detail_cols if col in all_priority_risks.columns
    ]
    risk_detail_view = all_priority_risks[available_detail_cols].copy().rename(
        columns={
            "CLAIM_ID": "ID Klaim",
            "CURRENT_STAGE": "Tahapan Proses",
            "NAMA_WILAYAH": "Wilayah",
            "PROBABILITAS_BREACH": "Probabilitas Breach",
            "ELAPSED_END_TO_END_HARI_KERJA": "Hari Kerja Berjalan",
            "JUMLAH_DOKUMEN_BELUM_LENGKAP": "Dokumen Belum Lengkap",
            "KATEGORI_RISIKO": "Kategori Risiko",
            "PRIORITAS_PENANGANAN": "Prioritas",
        }
    )
    if "Tahapan Proses" in risk_detail_view.columns:
        risk_detail_view["Tahapan Proses"] = (
            risk_detail_view["Tahapan Proses"].astype(str).str.replace("_", " ").str.title()
        )
    if "Probabilitas Breach" in risk_detail_view.columns:
        risk_detail_view["Probabilitas Breach"] = risk_detail_view[
            "Probabilitas Breach"
        ].map(lambda value: f"{value * 100:.1f}%" if pd.notna(value) else "-")
    st.download_button(
        "Unduh daftar lengkap (CSV)",
        data=risk_detail_view.to_csv(index=False).encode("utf-8-sig"),
        file_name="JR_SMART_SLA_Seluruh_Risiko_Tinggi_Sedang.csv",
        mime="text/csv",
    )
    st.dataframe(
        risk_detail_view, hide_index=True, width="stretch", height=500,
    )

# -------------------- MODEL EVALUATION --------------------
st.markdown(
    '<div class="section-head"><i class="dot"></i><span>Evaluasi Kinerja Model</span></div>',
    unsafe_allow_html=True,
)
if "MODEL" in evaluasi_df.columns:
    metric_cols = [
        "MODEL", "ACCURACY_MEAN", "PRECISION_BREACH_MEAN",
        "RECALL_BREACH_MEAN", "F1_BREACH_MEAN", "ROC_AUC_MEAN", "PR_AUC_MEAN",
    ]
    available = [col for col in metric_cols if col in evaluasi_df.columns]
    model_show = evaluasi_df[available].copy().rename(columns={
        "MODEL": "Model",
        "ACCURACY_MEAN": "Accuracy",
        "PRECISION_BREACH_MEAN": "Precision",
        "RECALL_BREACH_MEAN": "Recall",
        "F1_BREACH_MEAN": "F1-Score",
        "ROC_AUC_MEAN": "ROC-AUC",
        "PR_AUC_MEAN": "PR-AUC",
    })
    numeric_cols = [col for col in model_show.columns if col != "Model"]
    st.dataframe(
        model_show.style.format({col: "{:.3f}" for col in numeric_cols}),
        hide_index=True, use_container_width=True,
    )
    required_insight_cols = {
        "MODEL", "PRECISION_BREACH_MEAN", "RECALL_BREACH_MEAN",
        "F1_BREACH_MEAN", "PR_AUC_MEAN", "ACCURACY_MEAN",
    }
    if required_insight_cols.issubset(evaluasi_df.columns):
        model_candidates = evaluasi_df[
            evaluasi_df["MODEL"] != "Baseline_Dummy"
        ]
        if not model_candidates.empty:
            best_model = model_candidates.loc[
                model_candidates["PR_AUC_MEAN"].idxmax()
            ]
            baseline_rows = evaluasi_df[
                evaluasi_df["MODEL"] == "Baseline_Dummy"
            ]
            baseline_message = ""
            if not baseline_rows.empty:
                baseline = baseline_rows.iloc[0]
                baseline_message = (
                    f" Baseline Dummy memiliki accuracy {baseline['ACCURACY_MEAN']:.1%}, "
                    f"tetapi recall breach {baseline['RECALL_BREACH_MEAN']:.1%}; "
                    "accuracy saja dapat menyamarkan kegagalan mendeteksi kelas breach."
                )
            st.info(
                f"**Insight validasi:** {best_model['MODEL'].replace('_', ' ')} "
                f"memiliki PR-AUC tertinggi ({best_model['PR_AUC_MEAN']:.3f}) "
                f"dan recall breach {best_model['RECALL_BREACH_MEAN']:.1%}. "
                f"Artinya model menangkap sekitar {best_model['RECALL_BREACH_MEAN']:.0%} "
                "kasus breach pada validasi. Precision "
                f"{best_model['PRECISION_BREACH_MEAN']:.1%} berarti dari 100 klaim "
                "yang ditandai berisiko, sekitar "
                f"{best_model['PRECISION_BREACH_MEAN'] * 100:.0f} benar-benar breach "
                "di data validasi; sisanya perlu ditinjau sebagai potensi false alert."
                f"{baseline_message} Semua angka berasal dari data sintetis dan "
                "5-fold cross-validation, bukan jaminan hasil operasional."
            )
else:
    st.dataframe(evaluasi_df, hide_index=True, use_container_width=True)

st.caption(
    "Validasi menggunakan 5-fold cross-validation dengan pemisahan berdasarkan CLAIM_ID. "
    "Metrik pada data sintetis tidak menjamin performa serupa pada data operasional."
)

with st.expander("Keterbatasan dan Catatan Penggunaan Model"):
    if {"ASPEK", "KETERBATASAN"}.issubset(keterbatasan_df.columns):
        for _, row in keterbatasan_df.iterrows():
            st.markdown(f"**{row['ASPEK']}**")
            st.write(row["KETERBATASAN"])
    else:
        st.dataframe(keterbatasan_df, hide_index=True, use_container_width=True)

# -------------------- FOOTER --------------------
st.markdown("""
<div style="margin-top:25px;padding:15px 0 0;border-top:1px solid #E2EAF2;
text-align:center;color:#829AB1;font-size:10px;letter-spacing:.3px;">
JR SMART SLA &nbsp;·&nbsp; PREDICTIVE MONITORING OF CLAIM SETTLEMENT DELAYS
&nbsp;·&nbsp; ACADEMIC PROJECT / SYNTHETIC DATA
</div>
""", unsafe_allow_html=True)
