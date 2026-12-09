"""Halaman 2: prediksi risiko, daftar berkas untuk tindak lanjut, performa model. DATA DUMMY."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from jr_common import (BIRU, BIRU_TUA, CLF, DATA, HIJAU, MERAH, NAVY, ORANYE, OUT, PAR, PRE, REG, SEL, TH, TH_S, UNGU, URUT_TAHAP,
                       WARNA_Q, WARNA_RISIKO, ATURAN, angka, kategori_dari_skor, filter_aktif, gaya_plot, icon, kpi, kuadran_kanwil, lokasi_teks,
                       persen, rupiah, saring, section)
from jr_common import CFG as CFG_MODEL      # konfigurasi model (threshold); CFG di bawah adalah konfigurasi plotly

CFG = {"displayModeBar": False}
pc = lambda x: f"{x * 100:.2f}".replace(".", ",")      # probabilitas ke persen, 2 desimal, koma desimal
w_aktif, rs_aktif, t_aktif = filter_aktif()
o = saring(OUT, pakai_tahap=True)
if o.empty:
    st.info("Tidak ada berkas pada kombinasi filter ini.")
    st.stop()
dinilai = o[o.kategori_risiko != "Belum dinilai"]
belum_lewat = dinilai[~dinilai.lewat_sla]

# ------------------------------------------------------------------ KPI
n_tinggi = int((o.kategori_risiko == "Tinggi").sum())
n_tinggi_blm = int(((o.kategori_risiko == "Tinggi") & ~o.lewat_sla).sum())
proyeksi = float(belum_lewat.prob_langgar.sum())
n_jt = int(o.jatuh_tempo.sum())
n_tl = int(o.prioritas.isin(["P1 Segera", "P2 Pantau ketat", "P3 Tindak lanjut rutin"]).sum())
n_p1 = int((o.prioritas == "P1 Segera").sum())
n_p1_lewat = int(((o.prioritas == "P1 Segera") & o.lewat_sla).sum())

section("bolt", "Prediksi risiko dan prioritas", f"{lokasi_teks()} | hasil model Gradient Boosting pada berkas outstanding (data dummy)")
c = st.columns(5)
n_all = len(o); n_blm = int((o.kategori_risiko == "Belum dinilai").sum())
c[0].markdown(kpi("file", "Berkas outstanding", angka(n_all), f"{angka(len(dinilai))} dinilai model | {angka(n_blm)} belum dinilai", "biru"), unsafe_allow_html=True)
c[1].markdown(kpi("alert", "Risiko tinggi (prediksi)", angka(n_tinggi), f"{angka(n_tinggi_blm)} di antaranya belum lewat SLA", "merah"), unsafe_allow_html=True)
c[2].markdown(kpi("trend", "Proyeksi melanggar", angka(proyeksi), "Jumlah probabilitas berkas belum lewat SLA", "ungu"), unsafe_allow_html=True)
c[3].markdown(kpi("clock", "Jatuh tempo 5 hari", angka(n_jt), "Sisa SLA 0 sampai 5 hari kerja", "oranye"), unsafe_allow_html=True)
c[4].markdown(kpi("user", "Perlu tindak lanjut", angka(n_tl), f"{angka(n_p1)} P1: {angka(n_p1_lewat)} sudah lewat SLA, {angka(n_p1 - n_p1_lewat)} berisiko tinggi belum lewat", "hijau"), unsafe_allow_html=True)

# strip komposisi: menunjukkan ke mana seluruh berkas outstanding terbagi
kom = o.kategori_risiko.value_counts().reindex(["Tinggi", "Sedang", "Rendah", "Belum dinilai"]).fillna(0)
tot_kom = max(float(kom.sum()), 1.0)
seg = "".join(f'<div style="flex:{max(v, 0.0001)};background:{WARNA_RISIKO[k]};color:#fff;font-size:11.5px;font-weight:600;padding:5px {8 if v/tot_kom >= 0.12 else 1}px;white-space:nowrap;overflow:hidden;text-align:center">'
              f'{(k + " " + angka(v)) if v/tot_kom >= 0.12 else angka(v)}</div>' for k, v in kom.items())
leg = "".join(f'<span style="display:inline-flex;align-items:center;gap:5px;margin-right:16px"><span style="width:10px;height:10px;border-radius:3px;background:{WARNA_RISIKO[k]}"></span>'
              f'{k} {angka(v)} ({f"{v/tot_kom*100:.1f}".replace(".", ",")}%)</span>' for k, v in kom.items())
kiri, kanan = st.columns([8, 4])
with kiri:
    st.markdown(f'<div style="padding-top:4px"><div class="jr-card-note" style="margin-bottom:3px">Komposisi {angka(n_all)} berkas outstanding menurut hasil model</div>'
                f'<div style="display:flex;border-radius:10px;overflow:hidden">{seg}</div>'
                f'<div class="jr-card-note" style="margin-top:5px;display:flex;flex-wrap:wrap;row-gap:2px">{leg}</div></div>', unsafe_allow_html=True)

# insight otomatis + rekomendasi
ins = (f"Dari {angka(len(dinilai))} berkas yang sudah dinilai, model menandai <b>{angka(n_tinggi)}</b> berisiko tinggi. "
       f"Diperkirakan sekitar <b>{angka(proyeksi)}</b> berkas yang belum lewat SLA akan melanggar bila tidak ditangani, dan <b>{angka(n_jt)}</b> berkas jatuh tempo dalam 5 hari kerja. "
       f"{angka(int((o.kategori_risiko == 'Belum dinilai').sum()))} berkas belum dinilai karena RS belum menagih.")
with kanan:
    st.markdown(f'<div class="jr-insight">{ins}</div>', unsafe_allow_html=True)

# rekomendasi (kiri, ditumpuk) + matriks kuadran (kanan)
rek, kq = st.columns([4, 8])
with rek:
  st.markdown("**Rekomendasi tindak lanjut teratas**")
  perlu = o[o.prioritas.isin(["P1 Segera", "P2 Pantau ketat", "P3 Tindak lanjut rutin"])]
  if perlu.empty:
      st.write("Tidak ada tindakan prioritas pada filter ini.")
  else:
      semua_tl = perlu.groupby(["tindak_lanjut", "pic"]).agg(n=("no_berkas", "size"), p1=("prioritas", lambda x: (x == "P1 Segera").sum())).reset_index().sort_values(["n"], ascending=False)
      top = semua_tl.head(3)
      warna = [MERAH, ORANYE, BIRU]
      cols = [st.container()] * 3
      for i, (col, (_, r)) in enumerate(zip(cols, top.iterrows())):
          col.markdown(f'<div class="jr-rec" style="--c:{warna[i]}"><div class="n">{angka(r.n)} berkas</div><div class="a">{r.tindak_lanjut}</div>'
                       f'<div class="p">{icon("user", 14, "#6B7794")} PIC: {r.pic} &nbsp;|&nbsp; {angka(r.p1)} berprioritas P1</div></div>', unsafe_allow_html=True)
      st.caption(f"Menampilkan 3 dari {len(semua_tl)} jenis ({angka(int(top.n.sum()))} dari {angka(len(perlu))} berkas). Daftar lengkap ada di tabel.")

# ------------------------------------------------------------------ kuadran + proyeksi
with kq:
    with st.container(border=True):
        st.markdown("**Matriks kuadran: volume dan risiko per kanwil**")
        base = OUT if t_aktif == "Semua tahap" else OUT[OUT.tahap_saat_ini == t_aktif]
        g, mx, my = kuadran_kanwil(base)
        fig = go.Figure()
        for q, sub in g.groupby("kuadran"):
            label_kanwil = set(g[g.kuadran == "Prioritas utama"].volume.nlargest(5).index) | {w_aktif}
            tampil = [(k if k in label_kanwil else "") for k, r in sub.iterrows()]
            cd = np.array([[k.title(), angka(r.volume), persen(r.prob), angka(r.tinggi), angka(r.lewat), q] for k, r in sub.iterrows()], dtype=object)
            fig.add_trace(go.Scatter(x=sub.prob, y=sub.volume, mode="markers+text", name=q, text=[t.title() for t in tampil], textposition="top center",
                                     textfont=dict(size=10), customdata=cd, cliponaxis=False,
                                     marker=dict(size=15, color=WARNA_Q[q], line=dict(color=[NAVY if k == w_aktif else "white" for k in sub.index], width=[3 if k == w_aktif else 1.5 for k in sub.index])),
                                     hovertemplate="<b>Kanwil %{customdata[0]}</b><br><i>%{customdata[5]}</i><br>Volume: <b>%{customdata[1]}</b> berkas<br>Rata-rata probabilitas melanggar: <b>%{customdata[2]}</b><br>Risiko tinggi: %{customdata[3]} | Lewat SLA: %{customdata[4]}<extra></extra>"))
        fig.add_vline(x=my, line_dash="dash", line_color="#7C88A4"); fig.add_hline(y=mx, line_dash="dash", line_color="#7C88A4")
        fig.update_layout(xaxis_title="Rata-rata probabilitas melanggar SLA (%)", yaxis_title="Jumlah berkas outstanding")
        gaya_plot(fig, 360, legend=True); fig.update_layout(margin=dict(l=8, r=12, t=64, b=8), legend=dict(orientation="h", x=0, y=1.0, yanchor="bottom", font=dict(size=10.5)))
        st.plotly_chart(fig, width="stretch", config=CFG)
        st.caption(f"Label: 5 kanwil terbesar di Prioritas utama (lainnya lewat hover). Garis putus-putus = median antar kanwil (volume {mx:.0f} berkas; probabilitas {my:.1f}%).")
        with st.expander("Daftar kanwil per kuadran"):
            cq = st.columns(4)
            for col, q in zip(cq, WARNA_Q):
                sub = g[g.kuadran == q].sort_values("volume", ascending=False)
                col.markdown(f'<span class="jr-badge" style="background:{WARNA_Q[q]}">{q}</span> ({len(sub)})', unsafe_allow_html=True)
                for k, r in sub.iterrows():
                    col.write(f"{k.title()}: {int(r.volume)} berkas, {persen(r.prob)}")
# ------------------------------------------------------------------ peringkat + pendorong
a, b, c = st.columns(3)
with a:
    with st.container(border=True):
        st.markdown("**Proyeksi pelanggaran SLA per tahap**")
        grp = o.groupby("tahap_saat_ini")
        pj = pd.DataFrame({"Sudah lewat SLA (fakta)": grp.lewat_sla.sum(),
                           "Diprediksi melanggar": belum_lewat.groupby("tahap_saat_ini").prob_langgar.sum(),
                           "Jatuh tempo 5 hari": grp.jatuh_tempo.sum()}).fillna(0)
        pj = pj.loc[pj.sum(axis=1).sort_values(ascending=False).index]
        fig = go.Figure()
        for kol, wr in zip(pj.columns, [MERAH, UNGU, ORANYE]):
            fig.add_bar(y=pj.index, x=pj[kol], name=kol, orientation="h", marker_color=wr, hovertemplate="%{y}<br>" + kol + ": <b>%{x:.0f}</b> berkas<extra></extra>")
        fig.update_layout(barmode="group", yaxis=dict(autorange="reversed", tickfont=dict(size=10)), xaxis_title=None)
        gaya_plot(fig, 290, legend=True); fig.update_layout(legend=dict(orientation="h", y=-0.12, font=dict(size=10)))
        st.plotly_chart(fig, width="stretch", config=CFG)
        st.caption("Tahap 'Menunggu tagihan RS' belum diprediksi karena RS belum menagih.")
with b:
    with st.container(border=True):
        kel = "rs_nama" if w_aktif != "Semua wilayah" else "wilayah"
        nama = "rumah sakit" if kel == "rs_nama" else "kanwil"
        ukuran = st.radio("Peringkat berdasarkan", ["Berkas risiko tinggi", "Rata-rata probabilitas melanggar"], horizontal=True, label_visibility="collapsed",
                          format_func=lambda x: {"Rata-rata probabilitas melanggar": "Rata-rata prob."}.get(x, x))
        if ukuran == "Berkas risiko tinggi":
            sr = o[o.kategori_risiko == "Tinggi"].groupby(kel).size(); ft = lambda v: f"{v:.0f}"
        else:
            sr = dinilai.groupby(kel).prob_langgar.mean() * 100; ft = lambda v: persen(v)
        sr = sr.sort_values(ascending=False).head(10)
        fig = go.Figure(go.Bar(y=[i.title() if kel == "wilayah" else i for i in sr.index], x=sr.values, orientation="h", marker_color=MERAH,
                               text=[ft(v) for v in sr.values], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}: <b>%{x:.1f}</b><extra></extra>"))
        fig.update_layout(title=dict(text=f"Top 10 {nama}", font=dict(size=13)), yaxis=dict(autorange="reversed", tickfont=dict(size=10)))
        gaya_plot(fig, 270)
        st.plotly_chart(fig, width="stretch", config=CFG)
with c:
    with st.container(border=True):
        st.markdown(f"**Pendorong risiko ({angka(n_tinggi)} berkas berisiko tinggi)**")
        al = o[o.kategori_risiko == "Tinggi"].alasan.dropna().str.split("; ").explode().str.replace(r"\s*\(.*\)|:.*", "", regex=True).str.strip()
        pd_ = al.value_counts()
        if len(pd_) > 6:
            pd_ = pd.concat([pd_.head(6), pd.Series({"Lainnya": pd_.iloc[6:].sum()})])
        pers = pd_ / pd_.sum() * 100
        fig = go.Figure(go.Bar(y=list(pd_.index), x=pers.values, orientation="h", marker_color=BIRU, text=[persen(v, 1) for v in pers.values], textposition="outside",
                               cliponaxis=False, customdata=pd_.values, hovertemplate="%{y}<br>Muncul pada <b>%{customdata}</b> berkas (%{x:.1f}%)<extra></extra>"))
        fig.update_layout(yaxis=dict(autorange="reversed", tickfont=dict(size=10)), xaxis=dict(range=[0, pers.max() * 1.25], showticklabels=False))
        gaya_plot(fig, 270)
        fig.update_layout(margin=dict(l=0, r=30, t=4, b=0))
        st.plotly_chart(fig, width="stretch", config=CFG)
        st.caption("Dari tiga pendorong teratas (SHAP) tiap berkas berisiko tinggi; menunjukkan faktor yang paling sering muncul, bukan sebab pasti.")

# ------------------------------------------------------------------ tab
t1, t2, t3 = st.tabs(["Daftar berkas untuk tindak lanjut", "Performa model dan keterbatasan", "Simulasi satu berkas"])


# ---------- popup detail berkas
@st.dialog("Detail dan rekomendasi berkas", width="large")
def detail(r):
    warna = WARNA_RISIKO[r.kategori_risiko]
    pr_warna = {"P1": MERAH, "P2": ORANYE, "P3": BIRU, "P4": "#8A94A6"}[r.prioritas[:2]]
    st.markdown(f'<div style="font-size:20px;font-weight:700;color:{NAVY}">{r.no_berkas}</div>'
                f'<span class="jr-badge" style="background:{warna}">Risiko {r.kategori_risiko}</span>'
                f'<span class="jr-badge" style="background:{pr_warna}">{r.prioritas}</span>'
                f'<span class="jr-card-note">{r.wilayah.title()} | {r.rs_nama} ({r.rs_jenis}, {r.rs_kabkota})</span>', unsafe_allow_html=True)
    idx = URUT_TAHAP.index(r.tahap_saat_ini)
    langkah = ["Tagihan RS", "Verifikasi", "Persetujuan", "Invoice", "Bayar"]
    html = '<div class="jr-step">'
    for i, nm in enumerate(langkah):
        b_ = HIJAU if i < idx else (BIRU if i == idx else "#D5DDEB"); l_ = HIJAU if i <= idx else "#D5DDEB"
        isi = "&#10003;" if i < idx else str(i + 1)
        html += f'<div class="s" style="--b:{b_};--l:{l_}"><div class="c">{isi}</div>{nm}</div>'
    st.markdown(html + "</div>", unsafe_allow_html=True)
    st.caption(f"Posisi saat ini: {r.tahap_saat_ini}")
    c1, c2 = st.columns([2, 3])
    with c1:
        if r.kategori_risiko == "Belum dinilai" or pd.isna(r.prob_langgar):
            st.info("Belum dinilai: RS belum menagih, jadi model belum punya informasi untuk memprediksi.")
        else:
            titik = int(r.titik) if pd.notna(r.titik) else 2
            gauge = go.Figure(go.Indicator(mode="gauge+number", value=r.prob_langgar * 100, number=dict(suffix="%", font=dict(size=34, color=NAVY)),
                                           title=dict(text="Probabilitas melanggar 30 hari", font=dict(size=12)),
                                           gauge=dict(axis=dict(range=[0, 100]), bar=dict(color=warna, thickness=0.3),
                                                      steps=[dict(range=[0, TH_S[titik] * 100], color="#E4F5EC"), dict(range=[TH_S[titik] * 100, TH[titik] * 100], color="#FDF0D2"),
                                                             dict(range=[TH[titik] * 100, 100], color="#FBE0E0")],
                                                      threshold=dict(line=dict(color=NAVY, width=3), value=TH[titik] * 100))))
            gaya_plot(gauge, 220); gauge.update_layout(margin=dict(l=10, r=10, t=40, b=0))
            st.plotly_chart(gauge, width="stretch", config=CFG)
            st.caption(f"Garis hitam = batas Tinggi ({pc(TH[titik])}%). Sedang mulai {pc(TH_S[titik])}%.")
    with c2:
        m = st.columns(2)
        m[0].metric("Umur berkas", f"{int(r.umur_hk)} hari"); m[1].metric("Sisa SLA", f"{int(r.sisa_hk_sla)} hari")
        m[0].metric("Prediksi durasi total", "-" if pd.isna(r.prediksi_durasi_hk) else f"{r.prediksi_durasi_hk:.1f} hari"); m[1].metric("Nilai pengajuan", rupiah(r.total_pengajuan))
    if isinstance(r.alasan, str) and r.alasan:
        st.markdown("**Mengapa berisiko**")
        st.markdown(" ".join(f'<span class="jr-badge" style="background:{BIRU_TUA}">{x}</span>' for x in r.alasan.split("; ")), unsafe_allow_html=True)
    st.markdown(f'<div class="jr-rec" style="--c:{BIRU};margin-top:10px"><div class="p">TINDAK LANJUT DISARANKAN</div><div class="a" style="font-size:15px;font-weight:600">{r.tindak_lanjut}</div>'
                f'<div class="p">{icon("user", 14, "#6B7794")} PIC: {r.pic}</div></div>', unsafe_allow_html=True)
    if r.eskalasi:
        st.markdown(f'<div class="jr-rec" style="--c:{MERAH};margin-top:8px"><div class="p" style="color:{MERAH}">ESKALASI (lewat SLA)</div><div class="a">{r.eskalasi}</div>'
                    f'<div class="p">PIC: Kasubbag</div></div>', unsafe_allow_html=True)
    st.caption("Skor adalah indikasi untuk prioritas; keputusan akhir ada pada petugas. Data dummy.")


with t1:
    f1, f2, f3 = st.columns([4, 2, 3])
    pilih = f1.multiselect("Prioritas", ["P1 Segera", "P2 Pantau ketat", "P3 Tindak lanjut rutin", "P4 Pantau"],
                           default=["P1 Segera", "P2 Pantau ketat", "P3 Tindak lanjut rutin"],
                           format_func=lambda x: {"P3 Tindak lanjut rutin": "P3 Rutin"}.get(x, x))
    cari = f2.text_input("Cari no berkas atau RS")
    urut = f3.selectbox("Urutkan daftar", ["Rekomendasi (prioritas, lalu risiko)", "Probabilitas melanggar tertinggi", "Paling lewat SLA", "Nilai pengajuan terbesar"],
                       format_func=lambda x: {"Rekomendasi (prioritas, lalu risiko)": "Prioritas, lalu risiko", "Probabilitas melanggar tertinggi": "Probabilitas tertinggi"}.get(x, x))
    tb = o[o.prioritas.isin(pilih)]
    if cari:
        tb = tb[tb.no_berkas.str.contains(cari, case=False) | tb.rs_nama.str.contains(cari, case=False)]
    kunci_urut = {
        "Rekomendasi (prioritas, lalu risiko)": (["prioritas", "prob_langgar", "sisa_hk_sla", "total_pengajuan"], [True, False, True, False]),
        "Probabilitas melanggar tertinggi": (["prob_langgar", "sisa_hk_sla", "total_pengajuan"], [False, True, False]),
        "Paling lewat SLA": (["sisa_hk_sla", "prob_langgar", "total_pengajuan"], [True, False, False]),
        "Nilai pengajuan terbesar": (["total_pengajuan", "prob_langgar"], [False, False]),
    }[urut]
    tb = tb.sort_values(kunci_urut[0], ascending=kunci_urut[1], na_position="last").reset_index(drop=True)
    st.caption("**Urutan rekomendasi:** (1) tingkat prioritas P1 sampai P4, supaya berkas yang sudah lewat SLA atau hampir jatuh tempo tetap di atas walau belum bisa dinilai model; "
               "(2) di dalam tiap tingkat, probabilitas melanggar tertinggi lebih dulu; (3) bila sama atau belum dinilai, sisa hari SLA paling sedikit; "
               "(4) lalu nilai pengajuan terbesar, karena dana yang tertahan lebih besar.")
    st.markdown(f'<div class="jr-insight" style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:9px 14px">'
                f'<span class="jr-badge" style="background:{BIRU};font-size:13px;margin:0">{angka(len(tb))} berkas</span>'
                f'<span>{icon("pin", 16, BIRU)} Klik <b style="color:{BIRU}">nomor berkas berwarna biru</b> untuk membuka detail dan rekomendasi. '
                f'Klik judul kolom untuk mengurutkan ulang.</span></div>', unsafe_allow_html=True)
    cols = ["prioritas", "no_berkas", "prob", "kategori_risiko", "titik_txt", "wilayah", "rs_nama", "tahap_saat_ini", "umur_hk", "sisa_hk_sla", "prediksi_durasi_hk",
            "total_pengajuan", "alasan", "tindak_lanjut", "pic", "eskalasi"]
    v = tb.assign(prob=(tb.prob_langgar * 100).round(2), titik_txt=tb.titik.map({0: "-", 1: "1", 2: "2"}))[cols].copy()
    v["no_berkas"] = "\u25B8 " + v.no_berkas
    v = v.rename(columns={"prioritas": "Prioritas", "no_berkas": "No berkas", "wilayah": "Kanwil", "rs_nama": "Rumah sakit", "tahap_saat_ini": "Tahap",
                          "umur_hk": "Umur (hari)", "sisa_hk_sla": "Sisa hari SLA", "prob": "Prob. melanggar (%)", "prediksi_durasi_hk": "Prediksi durasi (hari)",
                          "kategori_risiko": "Risiko", "titik_txt": "Titik", "total_pengajuan": "Nilai pengajuan (Rp)", "alasan": "Pendorong risiko",
                          "tindak_lanjut": "Tindak lanjut disarankan", "pic": "PIC", "eskalasi": "Eskalasi"})
    PENUH = {"Tinggi": (MERAH, "white"), "Sedang": (ORANYE, NAVY), "Rendah": (HIJAU, "white"), "Belum dinilai": ("#AAB4C5", NAVY)}
    LEMBUT = {"Tinggi": ("#FBE0E0", "#9B1C1C"), "Sedang": ("#FDEBC8", "#7A4B00"), "Rendah": ("#DDF3E8", "#17603C"), "Belum dinilai": ("#E6EAF2", "#4A5670")}

    def kolom_prob(kol):    # warna sel mengikuti kategori pada kolom Risiko
        return [f"background-color:{PENUH[r_][0]};color:{PENUH[r_][1]};font-weight:600;text-align:center" for r_ in v.loc[kol.index, "Risiko"]]

    def kolom_risiko(kol):
        return [f"background-color:{LEMBUT[r_][0]};color:{LEMBUT[r_][1]};font-weight:600" for r_ in kol]

    gaya = (v.style.apply(kolom_prob, subset=["Prob. melanggar (%)"]).apply(kolom_risiko, subset=["Risiko"])
            .map(lambda x_: f"color:{BIRU};font-weight:600", subset=["No berkas"])
            .format({"Prob. melanggar (%)": "{:.2f}", "Prediksi durasi (hari)": "{:.1f}"}, na_rep="-"))
    ev = st.dataframe(gaya, hide_index=True, height=440, width="stretch", on_select="rerun", selection_mode="single-cell", key="tabel_prioritas",
                      column_config={"Prioritas": st.column_config.TextColumn(width=100),
                                     "No berkas": st.column_config.TextColumn("No berkas", width=120, help="Klik nomor berkas untuk membuka detail dan rekomendasi"),
                                     "Risiko": st.column_config.TextColumn(width=80), "Titik": st.column_config.TextColumn(width=60), "Kanwil": st.column_config.TextColumn(width=105),
                                     "Rumah sakit": st.column_config.TextColumn(width=150), "Tahap": st.column_config.TextColumn(width=130),
                                     "Umur (hari)": st.column_config.NumberColumn(width=85), "Sisa hari SLA": st.column_config.NumberColumn(width=95),
                                     "Prob. melanggar (%)": st.column_config.NumberColumn(format="%.2f", width=130),
                                     "Nilai pengajuan (Rp)": st.column_config.NumberColumn(format="localized"),
                                     "Pendorong risiko": st.column_config.TextColumn(width="large"),
                                     "Tindak lanjut disarankan": st.column_config.TextColumn(width="large")})
    st.markdown("Warna kolom Prob. melanggar dan Risiko mengikuti kategori model: " + "; ".join(f"Titik {t_}: Tinggi ≥ {pc(TH[t_])}%, Sedang ≥ {pc(TH_S[t_])}%, Rendah di bawahnya" for t_ in (1, 2)) + ". Batas dihitung di notebook 04 dari prediksi out-of-fold data latih. Titik 1 = tahap Verifikasi JRCare, Titik 2 = tahap sesudahnya, sehingga skor yang sama bisa berbeda kategori. " + " ".join(
        f'<span class="jr-badge" style="background:{PENUH[k_][0]};color:{PENUH[k_][1]}">{k_}</span>' for k_ in ["Tinggi", "Sedang", "Rendah", "Belum dinilai"]), unsafe_allow_html=True)
    d1, d2 = st.columns([1, 3])
    unduh = tb.assign(prob=(tb.prob_langgar * 100).round(2), titik_txt=tb.titik.map({0: "-", 1: "1", 2: "2"}))[cols].copy()
    unduh.columns = ["Prioritas", "No berkas", "Prob. melanggar (%)", "Risiko", "Titik", "Kanwil", "Rumah sakit", "Tahap", "Umur (hari)", "Sisa hari SLA", "Prediksi durasi (hari)",
                     "Nilai pengajuan (Rp)", "Pendorong risiko", "Tindak lanjut disarankan", "PIC", "Eskalasi"]
    unduh["Status tindak lanjut"] = ""; unduh["Catatan petugas"] = ""; unduh["Tanggal data"] = PAR["tanggal_data"]
    nama_file = "JR_SMART_SLA_Daftar_Tindak_Lanjut_" + (w_aktif.replace(" ", "_").replace(".", "") if w_aktif != "Semua wilayah" else "Semua_Kanwil") + ".csv"
    d1.download_button("Unduh daftar (CSV)", unduh.to_csv(index=False).encode("utf-8-sig"), nama_file, "text/csv", icon=":material/download:")
    d2.caption("CSV berisi kolom kosong 'Status tindak lanjut' dan 'Catatan petugas' untuk diisi petugas. Format UTF-8, terbuka langsung di Excel.")
    sel_c = ev.selection.cells if ev and ev.selection and "cells" in ev.selection else []
    klik = [c_ for c_ in sel_c if c_[1] == "No berkas"]
    if klik:
        r = tb.iloc[klik[0][0]]
        kunci = r.no_berkas
        if st.session_state.get("detail_terakhir") != kunci:
            st.session_state["detail_terakhir"] = kunci
            detail(r)
        if st.button(f"Buka kembali detail {kunci}"):
            detail(r)
    else:
        st.session_state["detail_terakhir"] = None
    st.caption("Alasan berasal dari SHAP model. Tindak lanjut dan PIC berasal dari aturan yang dapat diubah di data/JR_SMART_SLA_Aturan_Tindak_Lanjut.csv (asumsi kelompok, belum divalidasi di lapangan).")
    st.caption("Prediksi durasi untuk berkas yang sudah lewat SLA dibatasi minimal sama dengan umur berkas saat ini.")
    st.markdown("**Arti prioritas:** P1 = sudah lewat SLA (sudah pasti melanggar), atau berisiko tinggi dengan sisa SLA 5 hari atau kurang. P2 = berisiko tinggi atau sedang. P3 = ada tindak lanjut dari aturan (misalnya menunggu tagihan RS atau pembayaran). P4 = cukup dipantau.")

with t2:
    kl = pd.read_csv(DATA / f"{PRE}Perbandingan_Klasifikasi.csv"); rg = pd.read_csv(DATA / f"{PRE}Perbandingan_Regresi.csv"); rg.columns = [c_.replace("(HK)", "(hari)") for c_ in rg.columns]
    prev = float(SEL.langgar_sla.mean())
    st.subheader("Kinerja pada data uji (data dummy)")
    c1, c2 = st.columns(2)
    c1.markdown("**Klasifikasi: apakah total proses melebihi 30 hari?** Titik 1 = tagihan baru diterima, Titik 2 = verifikasi selesai.")
    c1.dataframe(kl, hide_index=True, width="stretch")
    c1.caption(f"Tanpa model: PR-AUC sama dengan proporsi kelas positif (sekitar {prev:.3f}) dan ROC-AUC 0,5. Logistic Regression adalah baseline.")
    c2.markdown("**Regresi: berapa hari total prosesnya?**")
    c2.dataframe(rg, hide_index=True, width="stretch")
    med_mae = float((SEL.durasi_total_hk - SEL.durasi_total_hk.median()).abs().mean())
    c2.caption(f"Tanpa model (menebak median) MAE sekitar {med_mae:.1f} hari".replace(".", ",") + ". Ridge adalah baseline.")
    gb = kl[(kl.Model == "Gradient Boosting") & (kl.Titik == 2)].iloc[0]
    st.markdown(f'<div class="jr-insight"><b>Insight validasi.</b> Pada Titik 2, Gradient Boosting menangkap sekitar {gb.Recall*100:.0f}% berkas yang benar-benar melanggar (recall). '
                f'Dari 100 berkas yang ditandai berisiko, sekitar {gb.Precision*100:.0f} benar-benar melanggar, sisanya perlu dipandang sebagai kemungkinan false alarm. '
                f'PR-AUC {gb["PR-AUC"]:.3f} jauh di atas tanpa model ({prev:.3f}), tetapi hanya sedikit di atas Logistic Regression. '
                f'Skor setinggi ini muncul karena lama penagihan RS sudah diketahui saat prediksi dan pola itu ditanam di generator, jadi tidak boleh dibaca sebagai kinerja operasional. '
                f'Threshold dipilih dari prediksi out-of-fold data latih agar recall diutamakan (F2). Semua angka berasal dari data sintetis.</div>', unsafe_allow_html=True)
    imp = pd.read_csv(DATA / f"{PRE}Pentingnya_Fitur.csv", index_col=0).iloc[:, 0]
    LBL = {"durasi_A": "Lama penagihan RS", "log_total_pengajuan": "Nominal tagihan", "durasi_B": "Lama verifikasi JRCare", "penerimaan_bulan": "Bulan penerimaan",
           "log_total_absah": "Nominal disahkan", "selisih_rasio": "Selisih diajukan-disahkan", "jumlah_tindak_lanjut": "Berkas dikembalikan", "bayar_wilayah": "Kanwil",
           "status_jaminan_ganda": "Jaminan ganda", "kode_petugas": "Kode petugas (pengecoh)", "penerimaan_hari": "Hari penerimaan", "rs_jenis": "Jenis RS", "lama_rawat": "Lama rawat"}
    imp.index = [LBL.get(i, i) for i in imp.index]
    imp = imp.sort_values(ascending=False).head(10)
    fig = go.Figure(go.Bar(y=imp.index, x=imp.values, orientation="h", marker_color=BIRU, text=[f"{x:.2f}" for x in imp.values], textposition="outside", cliponaxis=False))
    fig.update_layout(title=dict(text="Fitur paling berpengaruh (rata-rata |SHAP|, Titik 2)", font=dict(size=13)), yaxis=dict(autorange="reversed"))
    gaya_plot(fig, 360)
    st.plotly_chart(fig, width="stretch", config=CFG)
    st.subheader("Keterbatasan")
    st.markdown("""
- **Data sepenuhnya sintetis.** Metrik hanya menunjukkan seberapa baik model menemukan pola yang kami tanam di generator, bukan kinerja pada data operasional.
- **Parameter SLA adalah asumsi kelompok** (penagihan RS 14 hari, verifikasi 2 hari, persetujuan sampai bayar 14 hari, total 30 hari).
- **Sebagian waktu berada di luar kendali Jasa Raharja**, yaitu penagihan oleh RS.
- **Berkas yang belum ditagih RS tidak diberi skor.** Jumlahnya lebih dari separuh berkas outstanding. Berkas ini dipantau lewat umur dan aturan tindak lanjut; model untuk tahap ini menjadi pengembangan lanjutan.
- **Bias berkas belum selesai (right-censoring).** Model dilatih dari berkas yang sudah dibayar. Berkas yang sangat macet belum selesai sampai tanggal data sehingga tidak punya label dan tidak pernah dilihat model. Pola keterlambatan bisa terbaca lebih ringan, terutama pada bulan penerimaan terakhir.
- **Selisih tipis antar model.** Gradient Boosting hanya sedikit unggul dari Logistic Regression, karena sinyal yang ditanam di data sintetis sebagian besar linear.
- **Satu fitur mendominasi.** Lama penagihan RS (`durasi_A`) jauh di atas fitur lain, sehingga skor tinggi di dashboard ini mencerminkan generator, bukan kondisi lapangan.
- **Aturan tindak lanjut bukan hasil pelatihan.** Dibuat kelompok dari proses kerja dan belum divalidasi di lapangan.
- **Skor adalah indikasi untuk prioritas pemantauan, bukan keputusan otomatis.**
- Kanwil dengan berkas sedikit menghasilkan persentase yang mudah berubah, jadi posisi pada matriks kuadran perlu dibaca hati-hati.
""")
    with st.expander("Log cleaning data"):
        st.dataframe(pd.read_csv(DATA / f"{PRE}Cleaning_Log.csv"), hide_index=True)
    with st.expander("Tabel aturan tindak lanjut (dapat diubah)"):
        st.dataframe(ATURAN.reset_index(), hide_index=True, width="stretch")
        st.json({k: v for k, v in PAR.items() if k != "catatan"})
        st.caption(PAR["catatan"])

with t3:
    st.markdown("Simulasi memanggil **model yang tersimpan (joblib)** untuk satu berkas rekaan. Tidak ada pelatihan ulang.")
    a_, b_, c_ = st.columns(3)
    titik = a_.radio("Posisi berkas", [1, 2], format_func=lambda x: "Titik 1: tagihan baru diterima JRCare" if x == 1 else "Titik 2: verifikasi sudah selesai")
    wil = a_.selectbox("Kanwil", sorted(OUT.bayar_wilayah.unique()), format_func=lambda s_: s_.replace("KANTOR WILAYAH ", "").title())
    jenis = b_.selectbox("Jenis RS", ["Pemerintah", "Swasta"]); lokasi = b_.selectbox("Lokasi RS", ["Kabupaten", "Kota"])
    kat = c_.selectbox("Tingkat keparahan", ["TIDAK_ADA", "Ringan", "Sedang", "Berat"]); lama = c_.number_input("Lama rawat (hari)", 1, 45, 5)
    aju = a_.number_input("Total pengajuan (Rp)", 100_000, 300_000_000, 10_000_000, step=500_000)
    tgl_akhir = b_.date_input("Tanggal pasien selesai dirawat", pd.Timestamp("2026-11-10")); tgl_terima = c_.date_input("Tanggal tagihan diterima JRCare", pd.Timestamp("2026-11-18"))
    gl_dekat = a_.checkbox("GL baru terbit mendekati hari pulang", value=False)
    ganda = b_.selectbox("Jaminan ganda", ["N", "Y"]); limpah = c_.selectbox("Berkas limpahan", ["N", "Y"])
    row = dict(bayar_wilayah=wil, rs_jenis=jenis, rs_kabkota=lokasi, kategori_cidera=None if kat == "TIDAK_ADA" else kat, status_jaminan_ganda=ganda,
               status_limpahan=limpah, berkas_ke=1, lama_rawat=lama, total_pengajuan=aju, tgl_rawat_akhir=pd.Timestamp(tgl_akhir), tgl_penerimaan=pd.Timestamp(tgl_terima),
               tgl_surat_jaminan=pd.Timestamp(tgl_akhir) - pd.Timedelta(days=0 if gl_dekat else max(lama - 1, 0)), kode_petugas=20)
    if titik == 2:
        tgl_ver = a_.date_input("Tanggal verifikasi selesai", pd.Timestamp("2026-11-20")); absah = b_.number_input("Total disahkan (Rp)", 100_000, 300_000_000, int(aju * 0.95), step=500_000)
        tl_ = c_.number_input("Jumlah tindak lanjut (pengembalian)", 0, 6, 0)
        row.update(tgl_verif=pd.Timestamp(tgl_ver), total_absah=absah, jumlah_tindak_lanjut=tl_)
    X = pd.DataFrame([row])
    if tgl_terima < tgl_akhir or (titik == 2 and tgl_ver < tgl_terima):
        st.error("Urutan tanggal tidak logis. Tagihan harus diterima setelah pasien selesai dirawat, dan verifikasi setelah tagihan diterima.")
    else:
        p = float(CLF[titik].predict_proba(X)[:, 1][0]); dur = float(REG[titik].predict(X)[0])
        kr = str(kategori_dari_skor([p], [titik], CFG_MODEL)[0])
        m1, m2, m3 = st.columns(3)
        m1.metric("Probabilitas melanggar 30 hari", persen(p * 100)); m2.metric("Perkiraan durasi total", f"{dur:.1f} hari".replace(".", ",")); m3.metric("Kategori risiko", kr)
        st.caption(f"Titik {titik}: Tinggi ≥ {pc(TH[titik])}%, Sedang ≥ {pc(TH_S[titik])}% (dihitung di notebook 04 dari prediksi out-of-fold data latih). Hasil ini simulasi pada data dummy.")
