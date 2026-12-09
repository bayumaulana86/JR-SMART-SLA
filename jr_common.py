"""Modul bersama JR SMART SLA: tema, ikon, data, aturan tindak lanjut, filter. (DATA DUMMY)"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from jr_features import hk_between

ROOT = Path(__file__).parent
DATA, MODELS = ROOT / "data", ROOT / "models"
PRE = "JR_SMART_SLA_"


def kategori_dari_skor(prob, titik, cfg):
    """Kategori risiko dari probabilitas model. Probabilitas dibulatkan 2 desimal (persen) lalu dibandingkan dengan batas
    Tinggi (F2) dan batas Sedang (recall out-of-fold 90%) per titik, keduanya dihitung di notebook 04 dan disimpan di Model_Config.json."""
    tinggi = {int(k): round(v * 100, 2) for k, v in cfg["threshold"].items()}
    sedang = {int(k): round(v * 100, 2) for k, v in cfg["threshold_sedang"].items()}
    p = np.round(np.asarray(prob, dtype=float) * 100, 2)
    t = pd.Series(titik).map(tinggi).to_numpy(dtype=float)
    s = pd.Series(titik).map(sedang).to_numpy(dtype=float)
    kat = np.select([p >= t, p >= s], ["Tinggi", "Sedang"], "Rendah")
    return np.where(np.isnan(p) | np.isnan(t), "Belum dinilai", kat)

# ------------------------------------------------------------------ palet (biru korporat + status)
BIRU = "#1E6FD9"; BIRU_TUA = "#0B3C8C"; BIRU_MUDA = "#E8F1FD"; NAVY = "#1B2A4A"; ABU = "#8A94A6"
MERAH = "#D64545"; ORANYE = "#F29F05"; HIJAU = "#2FA66A"; UNGU = "#7A5AF8"
WARNA_RISIKO = {"Tinggi": MERAH, "Sedang": ORANYE, "Rendah": HIJAU, "Belum dinilai": "#AAB4C5"}
URUT_TAHAP = ["Menunggu tagihan RS", "Verifikasi JRCare", "Persetujuan setelah verifikasi",
              "Invoice/pengajuan ke Keuangan", "Menunggu pembayaran Keuangan"]
TAHAP_WARNA = {"Menunggu tagihan RS": "#1E6FD9", "Verifikasi JRCare": "#12A8A0", "Persetujuan setelah verifikasi": "#7A5AF8",
                "Invoice/pengajuan ke Keuangan": "#F29F05", "Menunggu pembayaran Keuangan": "#D6408A"}
FONT = "Poppins, 'Segoe UI', Arial, sans-serif"

# titik pusat provinsi (perkiraan) untuk peta bubble
KOORD = {
    "ACEH": (4.7, 96.7), "SUMATERA UTARA": (2.1, 99.5), "SUMATERA BARAT": (-0.9, 100.4), "RIAU": (0.5, 101.5),
    "KEP RIAU": (3.9, 108.1), "JAMBI": (-1.6, 103.0), "SUMATERA SELATAN": (-3.1, 104.0), "KEP BANGKA BELITUNG": (-2.7, 106.5),
    "BENGKULU": (-3.8, 102.3), "LAMPUNG": (-4.9, 105.0), "BANTEN": (-6.4, 106.1), "DKI JAKARTA": (-6.2, 106.85),
    "JAWA BARAT": (-6.9, 107.6), "JAWA TENGAH": (-7.2, 110.2), "D.I. YOGYAKARTA": (-7.9, 110.4), "JAWA TIMUR": (-7.7, 112.8),
    "BALI": (-8.4, 115.2), "NUSA TENGGARA BARAT": (-8.6, 117.4), "NUSA TENGGARA TIMUR": (-9.9, 122.0),
    "KALIMANTAN BARAT": (-0.3, 111.0), "KALIMANTAN TENGAH": (-1.7, 113.4), "KALIMANTAN SELATAN": (-3.0, 115.3),
    "KALIMANTAN TIMUR": (0.9, 116.5), "SULAWESI UTARA": (1.0, 124.5), "SULAWESI TENGAH": (-1.4, 121.4),
    "SULAWESI SELATAN": (-3.7, 120.0), "SULAWESI TENGGARA": (-4.1, 122.2), "MALUKU": (-3.3, 129.0), "PAPUA": (-4.2, 138.0),
}

# ------------------------------------------------------------------ ikon SVG (garis sederhana)
_IC = {
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
    "alert": '<path d="M12 3 2 20h20z"/><path d="M12 10v4M12 17v.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "wallet": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18"/><circle cx="16" cy="15" r="1"/>',
    "pin": '<path d="M12 21s7-6.2 7-11a7 7 0 0 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "shield": '<path d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6z"/><path d="m9 12 2 2 4-4"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "hospital": '<rect x="4" y="4" width="16" height="17" rx="2"/><path d="M12 8v6M9 11h6"/>',
    "download": '<path d="M12 4v11"/><path d="m7 11 5 5 5-5"/><path d="M5 20h14"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
}


def icon(nama, size=22, warna=BIRU):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{warna}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{_IC[nama]}</svg>')


TONE = {"biru": BIRU, "hijau": HIJAU, "oranye": ORANYE, "merah": MERAH, "ungu": UNGU}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family: {FONT}; color:{NAVY}; }}
.stApp {{ background:#EEF1F8; }}
.block-container {{ padding: 2.6rem 1.6rem 1rem 1.6rem; max-width: 1700px; }}
[data-testid="stVerticalBlock"] {{ gap: 0.6rem; }}
[data-testid="stHorizontalBlock"] {{ gap: 0.7rem; }}
[data-testid="stSidebar"] {{ background:#FFFFFF; border-right:1px solid #DDE4F0; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background:#fff; border-radius:16px; border:1px solid #E3E9F4;
   box-shadow:0 2px 10px rgba(30,111,217,.07); }}
div[data-testid="stVerticalBlockBorderWrapper"] > div {{ padding: 0.1rem 0.15rem; }}
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p {{ margin-bottom: 0.2rem; }}
.jr-banner {{ background:linear-gradient(100deg,{BIRU_TUA} 0%,{BIRU} 55%,#3B93F2 100%); border-radius:14px; padding:9px 20px; display:flex; align-items:center; gap:14px; min-height:52px;
   color:#fff; position:relative; overflow:hidden; margin-bottom:10px; }}
.jr-banner:before {{ content:""; position:absolute; right:-60px; top:-90px; width:300px; height:300px; border-radius:50%;
   border:34px solid rgba(255,255,255,.08); }}
.jr-banner:after {{ content:""; position:absolute; right:120px; top:-40px; width:200px; height:200px; border-radius:50%;
   border:22px solid rgba(255,255,255,.07); }}
.jr-kicker {{ font-size:11px; letter-spacing:2px; font-weight:600; color:#BFE0FF; }}
.jr-title {{ font-size:22px; white-space:nowrap; font-weight:700; line-height:1.15; }}
.jr-sub {{ font-size:12.5px; color:#E3F0FF; flex:1; }}
.jr-chip {{ display:inline-block; font-size:11px; font-weight:500; border:1px solid rgba(255,255,255,.55); border-radius:999px;
   padding:2px 10px; margin:0 0 0 6px; white-space:nowrap; position:relative; z-index:1; }}
.jr-warn {{ background:#FFF6DD; border:1px solid #F1D98A; border-radius:12px; padding:4px 12px; font-size:11.5px; color:#6B4E00; margin-bottom:4px; }}
.jr-kpi {{ background:#fff; border-radius:14px; padding:9px 14px 8px 16px; position:relative; border:1px solid #E3E9F4;
   box-shadow:0 2px 10px rgba(30,111,217,.07); overflow:hidden; min-height:92px; margin-bottom:12px; }}
.jr-kpi:before {{ content:""; position:absolute; left:0; top:0; bottom:0; width:6px; background:var(--c); }}
.jr-kpi .ic {{ position:absolute; right:12px; top:10px; width:32px; height:32px; border-radius:10px; background:var(--bg);
   display:flex; align-items:center; justify-content:center; }}
.jr-kpi .lb {{ font-size:12px; color:#5B6784; font-weight:500; padding-right:40px; }}
.jr-kpi .vl {{ font-size:24px; font-weight:700; color:{NAVY}; line-height:1.2; }}
.jr-kpi .sb {{ font-size:11px; color:#6B7794; line-height:1.3; }}
.jr-sec {{ display:flex; align-items:center; gap:10px; margin:6px 0 8px 0; }}
.jr-sec .dot {{ width:28px; height:28px; border-radius:9px; background:{BIRU_MUDA}; display:flex; align-items:center; justify-content:center; }}
.jr-sec .t {{ font-size:15px; font-weight:600; color:{NAVY}; line-height:1.2; }}
.jr-sec .s {{ font-size:11px; color:#6B7794; }}
.jr-insight {{ background:{BIRU_MUDA}; border:1px solid #C9DEF8; border-radius:12px; padding:9px 14px; font-size:12.5px; color:{NAVY}; margin-bottom:10px; }}
.jr-rec {{ background:#fff; border:1px solid #E3E9F4; border-left:6px solid var(--c); border-radius:12px; padding:8px 12px; margin-bottom:6px;
   box-shadow:0 2px 10px rgba(30,111,217,.06); }}
.jr-rec .n {{ font-size:19px; font-weight:700; color:var(--c); line-height:1.1; }}
.jr-rec .a {{ font-size:12px; color:{NAVY}; margin-top:1px; }}
.jr-rec .p {{ font-size:11px; color:#6B7794; margin-top:3px; }}
.jr-badge {{ display:inline-block; font-size:11.5px; font-weight:600; padding:3px 10px; border-radius:999px; color:#fff; margin-right:6px; }}
.jr-step {{ display:flex; align-items:flex-start; margin:8px 0 2px 0; }}
.jr-step .s {{ flex:1; text-align:center; position:relative; font-size:10.5px; color:#6B7794; padding:0 2px; }}
.jr-step .s:before {{ content:""; position:absolute; top:11px; left:-50%; width:100%; height:3px; background:var(--l,#D5DDEB); z-index:0; }}
.jr-step .s:first-child:before {{ display:none; }}
.jr-step .c {{ width:24px; height:24px; border-radius:50%; margin:0 auto 4px auto; background:var(--b,#D5DDEB); color:#fff; font-size:12px;
   display:flex; align-items:center; justify-content:center; position:relative; z-index:1; font-weight:600; }}
.jr-card-note {{ font-size:11.5px; color:#6B7794; }}
a[data-testid="stPageLink-NavLink"] {{ border-radius:999px; padding:9px 16px; background:#F1F5FC; border:1px solid #D5E2F6; margin-bottom:6px;
   transition:all .15s ease; color:{NAVY}; font-weight:500; }}
a[data-testid="stPageLink-NavLink"]:hover {{ background:{BIRU_MUDA}; border-color:{BIRU}; transform:translateX(2px); }}
a[data-testid="stPageLink-NavLink"].jr-aktif {{ background:linear-gradient(100deg,{BIRU_TUA},{BIRU}); border-color:{BIRU_TUA}; color:#fff;
   box-shadow:0 4px 12px rgba(30,111,217,.35); font-weight:600; }}
a[data-testid="stPageLink-NavLink"].jr-aktif * {{ color:#fff !important; }}
.jr-foot {{ text-align:center; font-size:11.5px; color:#7C88A4; margin:10px 0 2px 0; }}
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"] {{ display:none !important; }}
</style>
"""


def kpi(ic, label, value, sub="", tone="biru"):
    c = TONE[tone]
    return (f'<div class="jr-kpi" style="--c:{c};--bg:{c}1A"><div class="ic">{icon(ic, 21, c)}</div>'
            f'<div class="lb">{label}</div><div class="vl">{value}</div><div class="sb">{sub}</div></div>')


def section(ic, judul, sub=""):
    st.markdown(f'<div class="jr-sec"><div class="dot">{icon(ic, 19)}</div><div><div class="t">{judul}</div>'
                f'<div class="s">{sub}</div></div></div>', unsafe_allow_html=True)


def rupiah(x):
    if pd.isna(x): return "-"
    if x >= 1e12: return f"Rp {x/1e12:.2f} T".replace(".", ",")
    if x >= 1e9: return f"Rp {x/1e9:.2f} M".replace(".", ",")
    return f"Rp {x/1e6:.0f} jt"


def angka(n):
    return f"{int(round(n)):,}".replace(",", ".")


def persen(x, d=1):
    return f"{x:.{d}f}%".replace(".", ",")


def gaya_plot(fig, h=340, legend=False):
    fig.update_layout(separators=",.", height=h, margin=dict(l=8, r=12, t=36, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family=FONT, size=12, color=NAVY), showlegend=legend,
                      legend=dict(orientation="h", y=-0.18, font=dict(size=11)),
                      hoverlabel=dict(bgcolor="white", font=dict(family=FONT, size=12, color=NAVY), bordercolor="#C9DEF8"))
    fig.update_xaxes(gridcolor="#EAEFF7", zeroline=False)
    fig.update_yaxes(gridcolor="#EAEFF7", zeroline=False)
    return fig


# ------------------------------------------------------------------ data
@st.cache_data
def muat_dasar():
    par = json.load(open(DATA / "aturan_parameter.json", encoding="utf-8"))
    aturan = pd.read_csv(DATA / f"{PRE}Aturan_Tindak_Lanjut.csv").set_index("kode")
    skor = pd.read_csv(DATA / f"{PRE}Skor_Outstanding.csv", parse_dates=["tgl_rawat_akhir", "tgl_penerimaan", "tgl_verif"])
    ext = pd.read_csv(DATA / f"{PRE}Clean_Outstanding.csv", parse_dates=["tgl_surat_jaminan", "tgl_pengajuan", "invoice_date"],
                      usecols=["no_berkas", "kategori_cidera", "jumlah_tindak_lanjut", "total_absah", "tgl_surat_jaminan",
                               "tgl_pengajuan", "invoice_date"])
    out = skor.merge(ext, on="no_berkas", how="left")
    cfg_ = json.load(open(MODELS / f"{PRE}Model_Config.json"))
    out["kategori_risiko"] = kategori_dari_skor(out.prob_langgar.values, out.titik.values, cfg_)   # satu sumber: probabilitas + batas dari notebook 04
    out["rs_nama"] = out.rs_nama.fillna("(nama RS tidak tercatat)")
    out["wilayah"] = out.bayar_wilayah.str.replace("KANTOR WILAYAH ", "", regex=False)
    snap = np.datetime64(par["tanggal_data"])
    out["gl_ke_pulang_hk"] = hk_between(out.tgl_surat_jaminan.fillna(out.tgl_rawat_akhir), out.tgl_rawat_akhir)
    tt = out.invoice_date.fillna(out.tgl_pengajuan)
    out["tunggu_keuangan_hk"] = np.where(tt.notna(), hk_between(tt.fillna(out.tgl_rawat_akhir), np.full(len(out), snap)), 0)
    out["umur_hk"] = out.umur_hk.clip(lower=0)
    out["sisa_hk_sla"] = par["sla_total_hk"] - out.umur_hk
    out["lewat_sla"] = out.umur_hk > par["sla_total_hk"]
    out["bln_gl"] = out.tgl_surat_jaminan.dt.to_period("M").dt.to_timestamp()

    s = pd.read_csv(DATA / f"{PRE}Clean_Selesai.csv", parse_dates=["tgl_surat_jaminan", "tgl_rawat_akhir", "tgl_penerimaan", "tgl_verif", "tgl_bayar"])
    s["rs_nama"] = s.rs_nama.fillna("(nama RS tidak tercatat)")
    s["wilayah"] = s.bayar_wilayah.str.replace("KANTOR WILAYAH ", "", regex=False)
    ok = s.tgl_verif.notna() & s.tgl_penerimaan.notna() & s.tgl_bayar.notna()
    s["seg_A"] = np.where(ok, hk_between(s.tgl_rawat_akhir.fillna(s.tgl_penerimaan), s.tgl_penerimaan.fillna(s.tgl_rawat_akhir)), np.nan)
    s["seg_B"] = np.where(ok, hk_between(s.tgl_penerimaan.fillna(s.tgl_verif), s.tgl_verif.fillna(s.tgl_penerimaan)), np.nan)
    s["seg_C"] = np.where(ok, hk_between(s.tgl_verif.fillna(s.tgl_bayar), s.tgl_bayar.fillna(s.tgl_verif)), np.nan)
    s["bln_gl"] = s.tgl_surat_jaminan.dt.to_period("M").dt.to_timestamp()
    s["bln_bayar"] = s.tgl_bayar.dt.to_period("M").dt.to_timestamp()
    s["tepat_sla"] = (s.langgar_sla == 0)
    s["nilai"] = s.total_absah.fillna(s.total_pengajuan)
    return par, aturan, out, s


@st.cache_resource
def muat_model():
    cfg = json.load(open(MODELS / f"{PRE}Model_Config.json"))
    clf = {t: joblib.load(MODELS / f"{PRE}Model_Klasifikasi_T{t}.joblib") for t in (1, 2)}
    reg = {t: joblib.load(MODELS / f"{PRE}Model_Regresi_T{t}.joblib") for t in (1, 2)}
    return cfg, clf, reg


PAR, ATURAN, _OUT, SEL = muat_dasar()


def tentukan_tindak_lanjut(r):
    """(tindak lanjut, PIC, eskalasi). Teks dari file aturan; urutan pendorong mengikuti urutan SHAP pada 'alasan'."""
    alasan = r.alasan if isinstance(r.alasan, str) else ""
    calon = []

    def urut(kata):
        i = alasan.find(kata)
        return i if i >= 0 else 10_000

    t = r.tahap_saat_ini
    if t == "Menunggu tagihan RS":
        if (r.rs_jenis == "Pemerintah" and r.rs_kabkota == "Kabupaten") or r.umur_hk >= PAR["menunggu_tagihan_rs_hk"]:
            calon.append((0, "R1"))
        if r.gl_ke_pulang_hk <= 1 or "GL baru terbit" in alasan:
            calon.append((1, "R2"))
    elif t == "Verifikasi JRCare":
        if r.kategori_cidera == "Berat":
            calon.append((urut("Tingkat keparahan"), "R3"))
        if (r.jumlah_tindak_lanjut >= PAR["tindak_lanjut_min"]) or ("Selisih nilai" in alasan):
            calon.append((urut("Berkas sering dikembalikan"), "R4"))
    elif t == "Persetujuan setelah verifikasi":
        if max(r.total_absah if pd.notna(r.total_absah) else 0, r.total_pengajuan) > PAR["nominal_besar_rp"]:
            calon.append((urut("Nominal"), "R5"))
        else:
            calon.append((5000, "R6"))
    elif t in ("Invoice/pengajuan ke Keuangan", "Menunggu pembayaran Keuangan"):
        if r.tunggu_keuangan_hk >= PAR["menunggu_keuangan_hk"]:
            calon.append((0, "R7"))
    kode = sorted(calon)[0][1] if calon else "R0"
    tl = ATURAN.loc[kode]
    esk = ATURAN.loc["R8", "tindak_lanjut"] if r.lewat_sla else ""
    return kode, tl.tindak_lanjut, tl.pic, esk


@st.cache_data
def siapkan_out():
    d = _OUT.copy()
    x = d.apply(tentukan_tindak_lanjut, axis=1, result_type="expand")
    d["kode_aturan"], d["tindak_lanjut"], d["pic"], d["eskalasi"] = x[0], x[1], x[2], x[3]
    sisa = d.sisa_hk_sla
    p1 = d.lewat_sla | ((d.kategori_risiko == "Tinggi") & (sisa <= 5))
    p2 = d.kategori_risiko.isin(["Tinggi", "Sedang"])
    p3 = d.kode_aturan != "R0"
    d["prioritas"] = np.select([p1, p2, p3], ["P1 Segera", "P2 Pantau ketat", "P3 Tindak lanjut rutin"], "P4 Pantau")
    d["jatuh_tempo"] = (sisa >= 0) & (sisa <= 5)
    umum = (d.kode_aturan == "R0") & d.prioritas.isin(["P1 Segera", "P2 Pantau ketat"])
    d.loc[umum, "tindak_lanjut"] = "Pantau ketat. Tidak ada aturan khusus yang cocok; ikuti langkah eskalasi bila sudah lewat SLA."
    d.loc[umum, "pic"] = "Petugas pemegang berkas"
    return d


OUT = siapkan_out()
CFG, CLF, REG = muat_model()
TH = {int(k): v for k, v in CFG["threshold"].items()}
TH_S = {int(k): v for k, v in CFG["threshold_sedang"].items()}


# ------------------------------------------------------------------ filter bersama
def reset_rs():
    st.session_state["f_rs"] = "Semua rumah sakit"


def render_filter():
    """Dipanggil sekali di app.py; hasil dibaca halaman lewat saring()."""
    sb = st.sidebar
    sb.markdown(f'<div style="font-weight:700;font-size:15px;color:{BIRU_TUA}">FILTER MONITORING</div>'
                f'<div class="jr-card-note" style="margin-bottom:6px">Berlaku di kedua halaman</div>', unsafe_allow_html=True)
    wil = sorted(set(OUT.wilayah) | set(SEL.wilayah))
    w = sb.selectbox("Wilayah (kanwil)", ["Semua wilayah"] + wil, key="f_w", on_change=reset_rs)
    sub_o = OUT if w == "Semua wilayah" else OUT[OUT.wilayah == w]
    sub_s = SEL if w == "Semua wilayah" else SEL[SEL.wilayah == w]
    rs = sb.selectbox("Rumah sakit", ["Semua rumah sakit"] + sorted(set(sub_o.rs_nama) | set(sub_s.rs_nama)), key="f_rs")
    ob = OUT if w == "Semua wilayah" else OUT[OUT.wilayah == w]
    ob = ob if rs == "Semua rumah sakit" else ob[ob.rs_nama == rs]
    tahap = [t for t in URUT_TAHAP if t in set(ob.tahap_saat_ini)]
    sb.selectbox("Tahap proses (berkas outstanding)", ["Semua tahap"] + tahap, key="f_t")
    sb.markdown("---")
    sb.caption(f"Tanggal data: {pd.Timestamp(PAR['tanggal_data']).strftime('%d %b %Y')}. Decision support, bukan keputusan otomatis.")
    with sb.expander("Istilah singkat"):
        st.markdown("**Outstanding**: berkas yang belum dibayar.  \n"
                    "**Titik 1**: saat berkas diterima (tahap Verifikasi JRCare).  \n"
                    "**Titik 2**: setelah verifikasi (persetujuan sampai pembayaran).  \n"
                    "**Belum dinilai**: RS belum menagih, model belum bisa menilai.  \n"
                    "**P1 sampai P4**: tingkat prioritas tindak lanjut, P1 paling mendesak.  \n"
                    "**PIC**: petugas atau pihak yang menindaklanjuti.  \n"
                    "**HK**: hari kerja. SLA total 30 HK.")


def filter_aktif():
    s = st.session_state
    return s.get("f_w", "Semua wilayah"), s.get("f_rs", "Semua rumah sakit"), s.get("f_t", "Semua tahap")


def saring(df, pakai_tahap=False):
    w, rs, t = filter_aktif()
    if w != "Semua wilayah": df = df[df.wilayah == w]
    if rs != "Semua rumah sakit": df = df[df.rs_nama == rs]
    if pakai_tahap and t != "Semua tahap": df = df[df.tahap_saat_ini == t]
    return df


def lokasi_teks():
    w, rs, _ = filter_aktif()
    if rs != "Semua rumah sakit": return rs
    return f"Kanwil {w.title()}" if w != "Semua wilayah" else "Seluruh wilayah"


def kuadran_kanwil(o):
    """Matriks kuadran (gaya versi 1): X = rata-rata probabilitas melanggar, Y = volume berkas outstanding."""
    g = o.groupby("wilayah").agg(volume=("no_berkas", "size"), lewat=("lewat_sla", "sum"), umur=("umur_hk", "mean"),
                                 nilai=("total_pengajuan", "sum"))
    dn = o[o.kategori_risiko != "Belum dinilai"]
    g["prob"] = dn.groupby("wilayah").prob_langgar.mean() * 100
    g["tinggi"] = o[o.kategori_risiko == "Tinggi"].groupby("wilayah").size()
    g = g.fillna({"tinggi": 0, "prob": 0})
    mx, my = g.volume.median(), g.prob.median()

    def q(r):
        if r.volume > mx and r.prob > my: return "Prioritas utama"
        if r.volume > mx: return "Volume tinggi, risiko relatif rendah"
        if r.prob > my: return "Risiko tinggi, volume rendah"
        return "Risiko dan volume relatif rendah"

    g["kuadran"] = g.apply(q, axis=1)
    return g, mx, my


WARNA_Q = {"Prioritas utama": MERAH, "Volume tinggi, risiko relatif rendah": BIRU,
           "Risiko tinggi, volume rendah": ORANYE, "Risiko dan volume relatif rendah": HIJAU}
