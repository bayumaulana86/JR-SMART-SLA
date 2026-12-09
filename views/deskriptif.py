"""Halaman 1: kondisi riil seluruh berkas (deskriptif). DATA DUMMY."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import json
from jr_common import (TAHAP_WARNA, BIRU, BIRU_TUA, DATA, HIJAU, MERAH, NAVY, ORANYE, OUT, SEL, UNGU, URUT_TAHAP, WARNA_Q, KOORD, PAR,
                       angka, filter_aktif, gaya_plot, kpi, kuadran_kanwil, lokasi_teks, persen, rupiah, saring, section)

CFG = {"displayModeBar": False}
OUTLINE = json.load(open(DATA / "peta_indonesia_outline.json"))
w_aktif, rs_aktif, t_aktif = filter_aktif()
o = saring(OUT, pakai_tahap=True)
s = saring(SEL)
if o.empty and s.empty:
    st.info("Tidak ada berkas pada kombinasi filter ini.")
    st.stop()

# ------------------------------------------------------------------ KPI
n_sel, n_out = len(s), len(o)
n_tot = n_sel + n_out
tepat = s.tepat_sla.mean() * 100 if n_sel else np.nan
lewat = int(o.lewat_sla.sum())
nilai_tahan = o.total_pengajuan.sum()
nilai_bayar = s.nilai.sum()

section("layers", "Ringkasan keseluruhan berkas", f"{lokasi_teks()} | data per {pd.Timestamp(PAR['tanggal_data']).strftime('%d %B %Y')}")
c = st.columns(4)
c[0].markdown(kpi("file", "Total berkas (LL/GL)", angka(n_tot), f"{angka(n_sel)} selesai dibayar | {angka(n_out)} outstanding", "biru"), unsafe_allow_html=True)
c[1].markdown(kpi("check", "Selesai tepat SLA 30 hari", "-" if np.isnan(tepat) else persen(tepat),
                  f"Median durasi {s.durasi_total_hk.median():.0f} hari dari {angka(n_sel)} berkas selesai" if n_sel else "", "hijau"), unsafe_allow_html=True)
c[2].markdown(kpi("alert", "Outstanding sudah lewat SLA", angka(lewat),
                  f"{persen(lewat / n_out * 100) if n_out else '0%'} dari berkas outstanding", "merah"), unsafe_allow_html=True)
c[3].markdown(kpi("wallet", "Nilai pengajuan tertahan", rupiah(nilai_tahan), f"Telah dibayar: {rupiah(nilai_bayar)}", "oranye"), unsafe_allow_html=True)

# insight otomatis
if n_out:
    tp = o.tahap_saat_ini.value_counts()
    rs_top = o.groupby("rs_nama").size().sort_values(ascending=False)
    kalimat = (f"{lokasi_teks()} memiliki {angka(n_out)} berkas outstanding dengan nilai {rupiah(nilai_tahan)}. "
               f"Penumpukan terbesar di tahap <b>{tp.index[0]}</b> ({angka(tp.iloc[0])} berkas, {persen(tp.iloc[0] / n_out * 100, 0)}). "
               f"{angka(lewat)} berkas sudah lewat SLA. ")
    if rs_aktif == "Semua rumah sakit":
        kalimat += f"RS dengan berkas terbanyak: <b>{rs_top.index[0]}</b> ({angka(rs_top.iloc[0])} berkas)."
    st.markdown(f'<div class="jr-insight" style="margin-top:10px">{kalimat}</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ peta + aging
st.markdown("")
col_peta, col_kanan = st.columns([7, 5])

CFG_PETA = {"scrollZoom": True, "displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d", "toImage"]}

with col_peta:
    with st.container(border=True):
        st.markdown("**Peta sebaran berkas outstanding per kanwil**")
        k1, k2 = st.columns([5, 3])
        mode = k1.radio("Warna titik", ["Kuadran", "% risiko tinggi", "Rata-rata umur"], horizontal=True, label_visibility="collapsed")
        latar = k2.radio("Latar peta", ["Peta jalan", "Skematis"], horizontal=True, label_visibility="collapsed",
                         help="Peta jalan memuat peta dari internet. Pilih Skematis bila jaringan membatasi akses.")
        base = OUT if t_aktif == "Semua tahap" else OUT[OUT.tahap_saat_ini == t_aktif]
        g, mx, my = kuadran_kanwil(base)
        tot = len(base)
        tahap_top = base.groupby(["wilayah", "tahap_saat_ini"]).size().reset_index(name="n").sort_values("n", ascending=False).drop_duplicates("wilayah").set_index("wilayah")
        rs_top_k = base.groupby(["wilayah", "rs_nama"]).size().reset_index(name="n").sort_values("n", ascending=False).drop_duplicates("wilayah").set_index("wilayah")
        g = g.join(tahap_top.rename(columns={"tahap_saat_ini": "tahap", "n": "n_tahap"})).join(rs_top_k.rename(columns={"rs_nama": "rs", "n": "n_rs"}))
        g["lat"] = [KOORD[k][0] for k in g.index]; g["lon"] = [KOORD[k][1] for k in g.index]
        g["pct_tinggi"] = np.where(g.volume > 0, g.tinggi / g.volume * 100, 0)

        def bar(p):
            k = int(round(min(p, 100) / 10))
            return "█" * k + "░" * (10 - k)

        custom = np.array([[k, angka(r.volume), persen(r.volume / tot * 100), angka(r.tinggi), persen(r.pct_tinggi, 0), bar(r.pct_tinggi),
                            angka(r.lewat), f"{r.umur:.1f}", rupiah(r.nilai), f"{r.tahap} ({int(r.n_tahap)})", f"{r.rs} ({int(r.n_rs)})", r.kuadran]
                           for k, r in g.iterrows()], dtype=object)
        extra = {}
        if mode == "Kuadran":
            warna = [WARNA_Q[q] for q in g.kuadran]
        elif mode == "% risiko tinggi":
            warna = g.pct_tinggi; extra = dict(colorscale=[[0, "#CFE3FB"], [1, MERAH]], showscale=True, colorbar=dict(title="% tinggi", thickness=10, len=0.6))
        else:
            warna = g.umur; extra = dict(colorscale=[[0, "#CFE3FB"], [1, BIRU_TUA]], showscale=True, colorbar=dict(title="hari", thickness=10, len=0.6))
        ukuran = 10 + np.sqrt(g.volume / g.volume.max()) * 38
        hover = ("<b>Kanwil %{customdata[0]}</b><br><i>%{customdata[11]}</i><br>━━━━━━━━━━━━━━<br>"
                 "Outstanding: <b>%{customdata[1]}</b> berkas (%{customdata[2]})<br>"
                 "Risiko tinggi: <b>%{customdata[3]}</b> (%{customdata[4]})<br>%{customdata[5]}<br>"
                 "Lewat SLA: <b>%{customdata[6]}</b> berkas<br>Rata-rata umur: <b>%{customdata[7]} hari</b><br>"
                 "Nilai tertahan: <b>%{customdata[8]}</b><br>Tahap terpadat: %{customdata[9]}<br>RS terpadat: %{customdata[10]}<extra></extra>")
        sel_ = g.index == w_aktif
        fig = go.Figure()
        if latar == "Peta jalan":
            if sel_.any():   # cincin penanda kanwil terpilih
                fig.add_trace(go.Scattermap(lat=g.lat[sel_], lon=g.lon[sel_], mode="markers", hoverinfo="skip", showlegend=False,
                                            marker=dict(size=ukuran[sel_] + 16, color=NAVY, opacity=0.35)))
            fig.add_trace(go.Scattermap(lat=g.lat, lon=g.lon, mode="markers", customdata=custom, hovertemplate=hover, showlegend=False,
                                        marker=dict(size=ukuran, color=warna, opacity=0.85, **extra)))
            fig.update_layout(map=dict(style="carto-positron", center=dict(lat=-2.6, lon=118.0), zoom=3.4), dragmode="pan")
        else:
            for poly in OUTLINE:
                xs, ys = zip(*poly["c"])
                fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", fill="toself", fillcolor="#DCE7F7" if poly["n"] == "Indonesia" else "#EEF2F9",
                                         line=dict(color="#BFD0EA", width=0.8), hoverinfo="skip", showlegend=False))
            fig.add_trace(go.Scatter(x=g.lon, y=g.lat, customdata=custom, mode="markers", hovertemplate=hover, showlegend=False,
                                     marker=dict(size=ukuran, color=warna, opacity=0.88, line=dict(color=["#1B2A4A" if k else "white" for k in sel_], width=[3 if k else 1.2 for k in sel_]), **extra)))
            fig.update_xaxes(range=[94, 142], showgrid=False, zeroline=False, showticklabels=False, scaleanchor="y", scaleratio=1, constrain="domain")
            fig.update_yaxes(range=[-11.5, 6.5], showgrid=False, zeroline=False, showticklabels=False)
            fig.update_layout(dragmode="pan")
        gaya_plot(fig, 470); fig.update_layout(margin=dict(l=0, r=0, t=4, b=0))
        st.plotly_chart(fig, width="stretch", config=CFG_PETA)
        if mode == "Kuadran":
            st.markdown(" ".join(f'<span class="jr-badge" style="background:{c_}">{q}</span>' for q, c_ in WARNA_Q.items()), unsafe_allow_html=True)
        st.caption("Scroll untuk zoom, seret untuk menggeser, arahkan kursor ke titik untuk rincian. Ukuran titik = jumlah berkas outstanding; kanwil terpilih diberi cincin.")

with col_kanan:
    with st.container(border=True):
        st.markdown("**Komposisi berkas outstanding menurut tahap**")
        kt = o.tahap_saat_ini.value_counts().reindex([t for t in URUT_TAHAP]).dropna().sort_values(ascending=False)
        fig = go.Figure(go.Pie(labels=kt.index, values=kt.values, hole=0.62, sort=False, direction="clockwise",
                               marker=dict(colors=[TAHAP_WARNA[t] for t in kt.index], line=dict(color="white", width=2)),
                               text=[angka(v_) if v_ / kt.sum() >= 0.07 else "" for v_ in kt.values], textinfo="text", textfont=dict(size=12, color="white"),
                               customdata=list(kt.index), hovertemplate="%{customdata}<br><b>%{value}</b> berkas (%{percent})<extra></extra>"))
        fig.add_annotation(text=f"<b>{angka(len(o))}</b><br><span style='font-size:11px;color:#6B7794'>berkas</span>", showarrow=False, font=dict(size=26, color=NAVY))
        gaya_plot(fig, 225, legend=True)
        fig.update_layout(legend=dict(orientation="v", x=1.0, y=0.5, font=dict(size=10.5)), margin=dict(l=0, r=0, t=4, b=0))
        st.plotly_chart(fig, width="stretch", config=CFG)
        if len(kt):
            st.caption(f"{kt.index[0]} memegang {persen(kt.iloc[0] / kt.sum() * 100, 0)} dari seluruh berkas outstanding.")
    with st.container(border=True):
        st.markdown("**Umur berkas outstanding (hari kerja sejak rawat akhir)**")
        bins = pd.cut(o.umur_hk, [-1, 10, 20, 30, 10_000], labels=["0-10 hari", "11-20 hari", "21-30 hari", "Lewat 30 hari"])
        ag = pd.crosstab(bins, o.tahap_saat_ini).reindex(columns=[t for t in URUT_TAHAP if t in set(o.tahap_saat_ini)], fill_value=0)
        fig = go.Figure()
        for t in ag.columns:
            fig.add_bar(y=ag.index.astype(str), x=ag[t], name=t, orientation="h", marker_color=TAHAP_WARNA[t],
                        hovertemplate="%{y} | " + t + ": <b>%{x}</b> berkas<extra></extra>")
        tot_b = ag.sum(axis=1)
        fig.update_layout(barmode="stack", yaxis=dict(autorange="reversed"))
        for k, v in tot_b.items():
            fig.add_annotation(y=str(k), x=v, text=f" <b>{angka(v)}</b>", showarrow=False, xanchor="left", font=dict(size=12))
        gaya_plot(fig, 230, legend=False); fig.update_layout(margin=dict(l=0, r=30, t=4, b=0))
        st.plotly_chart(fig, width="stretch", config=CFG)
        lewat_pct = tot_b.get("Lewat 30 hari", 0) / max(tot_b.sum(), 1) * 100
        st.caption(f"{angka(tot_b.get('21-30 hari', 0))} berkas berumur 21-30 hari akan melewati SLA bila tidak bergerak. Berkas lewat SLA: {persen(lewat_pct)}. Warna sama dengan diagram tahap di atas.")

# ------------------------------------------------------------------ tren bulanan
section("trend", "Tren bulanan", "Beban GL yang terbit dan ketepatan penyelesaian")
a, b = st.columns(2)
with a:
    with st.container(border=True):
        st.markdown("**GL terbit per bulan, menurut status berkas saat ini**")
        m1 = s.groupby("bln_gl").size(); m2 = o.groupby("bln_gl").size()
        bl = sorted(set(m1.index) | set(m2.index))
        fig = go.Figure()
        fig.add_bar(x=[x.strftime("%b %y") for x in bl], y=[m1.get(x, 0) for x in bl], name="Sudah dibayar", marker_color=HIJAU,
                    hovertemplate="%{x}: <b>%{y}</b> berkas sudah dibayar<extra></extra>")
        fig.add_bar(x=[x.strftime("%b %y") for x in bl], y=[m2.get(x, 0) for x in bl], name="Masih outstanding", marker_color=ORANYE,
                    hovertemplate="%{x}: <b>%{y}</b> berkas outstanding<extra></extra>")
        fig.update_layout(barmode="stack", yaxis_title="Jumlah GL")
        gaya_plot(fig, 320, legend=True)
        st.plotly_chart(fig, width="stretch", config=CFG)
        st.caption("Bulan terbaru didominasi berkas outstanding karena belum sempat selesai, bukan berarti kinerja memburuk.")
with b:
    with st.container(border=True):
        st.markdown("**Ketepatan SLA berkas yang dibayar tiap bulan**")
        t = s.groupby("bln_bayar").agg(n=("no_berkas", "size"), tepat=("tepat_sla", "mean"))
        t = t[t.n >= 5]
        fig = go.Figure(go.Scatter(x=[x.strftime("%b %y") for x in t.index], y=t.tepat * 100, mode="lines+markers", line=dict(color=HIJAU, width=3),
                                   marker=dict(size=9, line=dict(color="white", width=2)), customdata=t.n,
                                   hovertemplate="%{x}: <b>%{y:.1f}%</b> tepat SLA<br>dari %{customdata} berkas dibayar<extra></extra>"))
        fig.update_layout(yaxis=dict(title="% tepat SLA 30 hari", range=[max(0, (t.tepat.min() * 100 - 8) if len(t) else 0), 100]))
        gaya_plot(fig, 320)
        st.plotly_chart(fig, width="stretch", config=CFG)
        st.caption("Dihitung dari bulan pembayaran, jadi tidak terpengaruh berkas yang belum selesai.")

# ------------------------------------------------------------------ segmen + rupiah
section("clock", "Di mana waktu terpakai dan berapa dana tertahan", "Bottleneck per segmen proses dan nilai per tahap")
a, b = st.columns(2)
with a:
    with st.container(border=True):
        st.markdown("**Durasi per segmen proses (berkas selesai)**")
        seg = [("Penagihan RS", "seg_A", 14), ("Verifikasi JRCare", "seg_B", 2), ("Persetujuan sampai bayar", "seg_C", 14)]
        med = [s[k].median() for _, k, _ in seg]; p90 = [s[k].quantile(0.9) for _, k, _ in seg]
        nm = [x for x, _, _ in seg]
        fig = go.Figure()
        fig.add_bar(y=nm, x=med, name="Median", orientation="h", marker_color=BIRU, text=[f"{v:.0f}" for v in med], textposition="outside",
                    hovertemplate="%{y}: median <b>%{x:.0f} hari</b><extra></extra>")
        fig.add_bar(y=nm, x=p90, name="P90 (10% terlama)", orientation="h", marker_color="#9CC4F5", text=[f"{v:.0f}" for v in p90], textposition="outside",
                    hovertemplate="%{y}: P90 <b>%{x:.0f} hari</b><extra></extra>")
        fig.add_trace(go.Scatter(y=nm, x=[t for _, _, t in seg], mode="markers", name="Target SLA", marker=dict(symbol="diamond", size=13, color=MERAH, line=dict(color="white", width=1.5)),
                                 hovertemplate="%{y}: target <b>%{x} hari</b><extra></extra>"))
        fig.update_layout(barmode="group", yaxis=dict(autorange="reversed"), xaxis=dict(range=[0, max(max(p90), max(t_ for _, _, t_ in seg)) * 1.18]))
        gaya_plot(fig, 320, legend=True); fig.update_layout(legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig, width="stretch", config=CFG)
        lebih = [(n_, m_, t_) for n_, m_, (_, _, t_) in zip(nm, p90, seg) if m_ > t_]
        st.caption("Berlian merah = target. " + (f"P90 melampaui target pada: {', '.join(x[0] for x in lebih)}." if lebih else "P90 semua segmen masih di dalam target."))
with b:
    with st.container(border=True):
        st.markdown("**Nilai pengajuan tertahan per tahap (Rp juta)**")
        r = (o.groupby("tahap_saat_ini").total_pengajuan.sum() / 1e6).sort_values(ascending=False)
        fig = go.Figure(go.Bar(y=r.index, x=r.values, orientation="h", marker_color=[TAHAP_WARNA[t] for t in r.index], text=[f"{v:,.0f}".replace(",", ".") for v in r.values], textposition="outside",
                               cliponaxis=False, hovertemplate="%{y}: <b>Rp %{x:,.0f} juta</b><extra></extra>"))
        fig.update_layout(yaxis=dict(autorange="reversed", categoryorder="array", categoryarray=list(r.index)), xaxis=dict(title="Rp juta", range=[0, r.max() * 1.18]))
        gaya_plot(fig, 320)
        st.plotly_chart(fig, width="stretch", config=CFG)
        if len(r):
            st.caption(f"{r.index[0]} menahan {persen(r.iloc[0] / r.sum() * 100, 0)} dari seluruh nilai outstanding.")

# ------------------------------------------------------------------ heatmap + pareto
section("hospital", "Konsentrasi masalah", "Kombinasi kanwil dan tahap, serta rumah sakit penyumbang terbesar")
a, b = st.columns([7, 5])
with a:
    with st.container(border=True):
        st.markdown("**Heatmap berkas outstanding: kanwil x tahap (10 teratas)**")
        base = OUT if w_aktif == "Semua wilayah" else OUT[OUT.wilayah == w_aktif]
        if rs_aktif != "Semua rumah sakit": base = base[base.rs_nama == rs_aktif]
        if w_aktif == "Semua wilayah":
            tp = base.pivot_table(index="wilayah", columns="tahap_saat_ini", values="no_berkas", aggfunc="count", fill_value=0)
            baris_judul = "kanwil"
        else:
            tp = base.pivot_table(index="rs_nama", columns="tahap_saat_ini", values="no_berkas", aggfunc="count", fill_value=0)
            baris_judul = "rumah sakit"
        tp = tp.reindex(columns=[t for t in URUT_TAHAP if t in tp.columns], fill_value=0)
        tp = tp.loc[tp.sum(axis=1).sort_values(ascending=False).head(10).index]
        fig = go.Figure(go.Heatmap(z=tp.values, x=[t.replace("Persetujuan setelah verifikasi", "Persetujuan").replace("Invoice/pengajuan ke Keuangan", "Invoice Keuangan").replace("Menunggu pembayaran Keuangan", "Tunggu bayar") for t in tp.columns],
                                   y=[i.title() if w_aktif == "Semua wilayah" else i for i in tp.index],
                                   colorscale=[[0, "#FFF4F2"], [0.35, "#F8B4A8"], [0.7, "#E5533D"], [1, "#8E1B10"]], text=tp.values, texttemplate="%{text}", showscale=False,
                                   hovertemplate="%{y}<br>%{x}: <b>%{z}</b> berkas<extra></extra>", xgap=3, ygap=3))
        fig.update_layout(yaxis=dict(autorange="reversed"))
        gaya_plot(fig, 380)
        st.plotly_chart(fig, width="stretch", config=CFG)
        st.caption(f"Makin gelap makin banyak berkas. Baris diurutkan menurut total {baris_judul}.")
with b:
    with st.container(border=True):
        st.markdown("**Top 10 RS dengan outstanding terbanyak**")
        rs_tahap = pd.crosstab(o.rs_nama, o.tahap_saat_ini)
        rs_tahap = rs_tahap.reindex(columns=[t for t in URUT_TAHAP if t in rs_tahap.columns], fill_value=0)
        top = rs_tahap.loc[rs_tahap.sum(axis=1).sort_values(ascending=False).head(10).index]
        nm_ = [x if len(x) <= 26 else x[:25] + "…" for x in top.index]
        fig = go.Figure()
        for t in top.columns:
            fig.add_bar(y=nm_, x=top[t], name=t, orientation="h", marker_color=TAHAP_WARNA[t],
                        customdata=top.index, hovertemplate="%{customdata}<br>" + t + ": <b>%{x}</b> berkas<extra></extra>")
        tot_rs = top.sum(axis=1)
        for n_, v_ in zip(nm_, tot_rs):
            fig.add_annotation(y=n_, x=v_, text=f" <b>{angka(v_)}</b>", showarrow=False, xanchor="left", font=dict(size=11))
        fig.update_layout(barmode="stack", yaxis=dict(autorange="reversed", tickfont=dict(size=10)), xaxis=dict(range=[0, tot_rs.max() * 1.15]))
        gaya_plot(fig, 380, legend=False); fig.update_layout(margin=dict(l=0, r=10, t=4, b=0))
        st.plotly_chart(fig, width="stretch", config=CFG)
        total_o = max(len(o), 1)
        st.caption(f"{len(top)} rumah sakit teratas menyumbang {persen(tot_rs.sum() / total_o * 100, 0)} dari {angka(total_o)} berkas outstanding. "
                   "Warna menunjukkan tahap tempat berkas tertahan (sama dengan diagram tahap di atas).")

st.caption("Halaman 2 berisi prediksi risiko, daftar berkas yang perlu ditindaklanjuti, dan rekomendasi tindakan.")
