import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Persentase Batuan (QAPF)", page_icon="🪨", layout="wide")
st.title("🪨 Persentase Batuan — Perhitungan & Diagram Terner QAPF")
st.caption("Hitung persentase komposisi Q, A, P dari jumlah cacahan titik dan plot ke diagram terner QAPF.")

SQRT3_2 = np.sqrt(3.0) / 2.0


def fmt_id(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def classify_qap_volcanic(q_pct: float, a_pct: float, p_pct: float) -> str:
    if q_pct > 60:
        return "Batuan kaya kuarsa (> 60% Q)"
    denom = a_pct + p_pct
    p_ratio = (p_pct / denom * 100.0) if denom > 0 else 0.0

    if q_pct >= 20:
        if p_ratio < 10:
            return "Alkali feldspar rhyolite"
        if p_ratio < 35:
            return "Rhyolite (Syeno- / Monzo-rhyolite)"
        if p_ratio < 65:
            return "Rhyodacite"
        return "Dacite"

    if q_pct >= 5:
        if p_ratio < 10:
            return "Alkali feldspar quartz trachyte"
        if p_ratio < 35:
            return "Quartz trachyte"
        if p_ratio < 65:
            return "Quartz latite"
        return "Quartz andesite / Quartz basalt"

    if p_ratio < 10:
        return "Alkali feldspar trachyte"
    if p_ratio < 35:
        return "Trachyte"
    if p_ratio < 65:
        return "Latite"
    return "Basalt / Andesite"


def qapf_to_xy(q: float, af: float, p: float):
    total = q + af + p
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    qn = q / total
    pn = p / total
    x = pn + 0.5 * qn
    y = SQRT3_2 * qn
    return x, y


def draw_qapf_base(ax, show_guides=True, q_val=None, af_val=None, p_val=None):
    # Segitiga utama (Af kiri bawah [0,0], P kanan bawah [1,0], Q atas [0.5, sqrt(3)/2])
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=2.0)

    # Garis horizontal Q = 20% dan Q = 60%
    for q_pct in [20, 60]:
        q_frac = q_pct / 100.0
        y_line = SQRT3_2 * q_frac
        x_left = 0.5 * q_frac
        x_right = 1.0 - 0.5 * q_frac
        ax.plot([x_left, x_right], [y_line, y_line], color="black", linewidth=1.3)

    # Garis pembagi Af / P (rasio P/(P+Af) = 0.10, 0.35, 0.65, 0.90) pada zona Q <= 60%
    for r in [0.10, 0.35, 0.65, 0.90]:
        x0, y0 = r, 0.0
        x1, y1 = 0.3 + 0.4 * r, 0.6 * SQRT3_2
        ax.plot([x0, x1], [y0, y1], color="black", linewidth=1.2)

    # Garis batas bawah Q ~ 5% pada zona Trachyte / Latite
    q_sub = 0.05
    y_sub = SQRT3_2 * q_sub
    x_sub_l = 0.5 * q_sub
    x_sub_r = 0.5 * q_sub + 0.65 * (1.0 - q_sub)
    ax.plot([x_sub_l, x_sub_r], [y_sub, y_sub], color="black", linewidth=1.0)

    # Tick marks & angka 10..90 di ketiga sisi
    for t in range(10, 100, 10):
        f = t / 100.0

        # Sisi kiri (Q naik dari bawah ke atas)
        xl, yl = 0.5 * f, SQRT3_2 * f
        ax.plot([xl, xl - 0.015], [yl, yl + 0.008], color="black", linewidth=0.9)
        ax.text(xl - 0.025, yl, f"{t}", fontsize=8.5, ha="right", va="center")

        # Sisi kanan (10 di atas -> 90 di bawah, tepat di tepi segitiga)
        xr, yr = 0.5 + 0.5 * f, SQRT3_2 * (1.0 - f)
        ax.plot([xr, xr + 0.015], [yr, yr + 0.008], color="black", linewidth=0.9)
        ax.text(xr + 0.025, yr, f"{t}", fontsize=8.5, ha="left", va="center")

        # Sisi bawah (Af: 90 di kiri -> 10 di kanan)
        xb = f
        ax.plot([xb, xb], [0.0, -0.018], color="black", linewidth=0.9)
        ax.text(xb, -0.032, f"{100 - t}", fontsize=8.5, ha="center", va="top")

    # Label sudut
    ax.text(0.5, SQRT3_2 + 0.045, "Quartz (Q)", fontsize=12, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.02, -0.075, "K-Feldspar (Af)", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.02, -0.075, "Plagioclase (P)", fontsize=11, fontweight="bold", ha="center", va="top")

    # Label bidang utama
    ax.text(0.50, SQRT3_2 * 0.40, "Monzo-rhyolite", fontsize=8.5, ha="center", va="center")
    ax.text(0.28, SQRT3_2 * 0.40, "Syeno-rhyolite", fontsize=8.5, ha="center", va="center")
    ax.text(0.71, SQRT3_2 * 0.40, "Dacite", fontsize=8.5, ha="center", va="center")
    ax.text(0.50, SQRT3_2 * 0.13, "Quartz latite", fontsize=8.5, ha="center", va="center")
    ax.text(0.25, SQRT3_2 * 0.13, "Quartz trachyte", fontsize=8.5, ha="center", va="center")
    ax.text(0.75, SQRT3_2 * 0.12, "Basalt / Andesite", fontsize=8.5, ha="center", va="center")
    ax.text(0.50, SQRT3_2 * 0.025, "Latite", fontsize=8, ha="center", va="center")
    ax.text(0.24, SQRT3_2 * 0.025, "Trachyte", fontsize=8, ha="center", va="center")

    # Garis proyeksi merah melewati titik plot
    if show_guides and q_val is not None and af_val is not None and p_val is not None:
        total = q_val + af_val + p_val
        if total > 0:
            qn = q_val / total
            an = af_val / total
            pn = p_val / total
            px, py = qapf_to_xy(q_val, af_val, p_val)

            # 1. Garis horizontal konstan Q
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [py, py], color="#b22222", linewidth=1.4)
            # 2. Garis konstan P
            ax.plot([pn, 0.5 + 0.5 * pn], [0.0, SQRT3_2 * (1.0 - pn)], color="#b22222", linewidth=1.4)
            # 3. Garis konstan Af
            ax.plot([1.0 - an, 0.5 * (1.0 - an)], [0.0, SQRT3_2 * (1.0 - an)], color="#b22222", linewidth=1.4)

    ax.set_xlim(-0.12, 1.12)
    ax.set_ylim(-0.13, SQRT3_2 + 0.11)
    ax.set_aspect("equal")
    ax.axis("off")


st.subheader("Input Jumlah Titik / Cacahan (Q, A, P)")
c1, c2, c3, c4 = st.columns([1, 1, 1, 1.3])
with c1:
    q_cnt = st.number_input("Kuarsa (Q)", min_value=0, value=2, step=1, key="rock_q_cnt")
with c2:
    a_cnt = st.number_input("Alkali Feldspar (A)", min_value=0, value=4, step=1, key="rock_a_cnt")
with c3:
    p_cnt = st.number_input("Plagioklas (P)", min_value=0, value=58, step=1, key="rock_p_cnt")
with c4:
    sample_label = st.text_input("Label Sampel", value="ST-01", key="rock_sample_label")
    klasifikasi_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_klas_custom")

opt1, opt2 = st.columns([1, 1])
with opt1:
    show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_show_guides")
with opt2:
    point_color = st.color_picker("Warna Titik Plot", value="#00e600", key="rock_point_color")

total_cnt = q_cnt + a_cnt + p_cnt
if total_cnt <= 0:
    st.warning("Total Q + A + P harus lebih dari 0.")
    st.stop()

q_pct = (q_cnt / total_cnt) * 100.0
a_pct = (a_cnt / total_cnt) * 100.0
p_pct = (p_cnt / total_cnt) * 100.0
klasifikasi_hasil = klasifikasi_custom.strip() or classify_qap_volcanic(q_pct, a_pct, p_pct)

# Tabel Perhitungan bergaya rujukan
st.markdown(
    """
    <style>
        .qap-table {
            width: 100%;
            border-collapse: collapse;
            background: #0b0d10;
            color: #ffffff;
            font-size: 1rem;
            border: 1.5px solid #ffffff;
            margin-bottom: 1rem;
        }
        .qap-table th, .qap-table td {
            border: 1px solid #ffffff;
            padding: 10px 14px;
            vertical-align: middle;
        }
        .qap-header {
            text-align: center;
            font-weight: 700;
            background: #14181f;
        }
        .qap-label {
            font-weight: 700;
            padding-left: 28px !important;
        }
        .qap-calc {
            text-align: center;
            white-space: nowrap;
        }
        .qap-frac {
            display: inline-flex;
            flex-direction: column;
            align-items: center;
            line-height: 1.1;
            margin-right: 6px;
            vertical-align: middle;
        }
        .qap-num {
            border-bottom: 1px solid #ffffff;
            padding: 0 6px 2px 6px;
        }
        .qap-den {
            padding: 2px 6px 0 6px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

rows = [
    ("Kuarsa (Q)", q_cnt, q_pct),
    ("Alkali Feldspar (A)", a_cnt, a_pct),
    ("Plagioklas (P)", p_cnt, p_pct),
]

body_rows = ""
for label, cnt, pct in rows:
    body_rows += (
        f"<tr>"
        f"<td class='qap-label'>{label}</td>"
        f"<td class='qap-calc'>"
        f"<span class='qap-frac'><span class='qap-num'>{cnt}</span><span class='qap-den'>{total_cnt}</span></span>"
        f"&times; 100% = {fmt_id(pct)} %"
        f"</td>"
        f"</tr>"
    )

table_html = (
    f"<table class='qap-table'>"
    f"<tr><th colspan='2' class='qap-header'>Perhitungan</th></tr>"
    f"{body_rows}"
    f"<tr><td colspan='2' class='qap-header'>Klasifikasi: {klasifikasi_hasil}</td></tr>"
    f"</table>"
)
st.markdown(table_html, unsafe_allow_html=True)

col_plot, col_meta = st.columns([1.4, 0.8])

with col_plot:
    fig, ax = plt.subplots(figsize=(7.5, 7.2))
    draw_qapf_base(ax, show_guides=show_guides, q_val=q_pct, af_val=a_pct, p_val=p_pct)

    px, py = qapf_to_xy(q_pct, a_pct, p_pct)
    ax.scatter([px], [py], s=140, color=point_color, edgecolors="black", linewidth=1.0, zorder=6)
    ax.text(px, py + 0.032, sample_label, fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

    plt.tight_layout()
    st.pyplot(fig)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, bbox_inches="tight")
    st.download_button(
        "Unduh Diagram QAPF (PNG)",
        data=buf.getvalue(),
        file_name=f"qapf_{sample_label.replace(' ', '_')}.png",
        mime="image/png",
        key="rock_qapf_png",
    )
    plt.close(fig)

with col_meta:
    st.subheader("Rekap Data")
    summary_df = pd.DataFrame(
        {
            "Komponen": ["Kuarsa (Q)", "Alkali Feldspar (A)", "Plagioklas (P)"],
            "Cacahan": [q_cnt, a_cnt, p_cnt],
            "Persentase (%)": [round(q_pct, 2), round(a_pct, 2), round(p_pct, 2)],
        }
    )
    st.dataframe(summary_df, width="stretch", key="rock_qapf_table")
    st.metric("Total Cacahan", f"{total_cnt}")

    csv_out = summary_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh Rekap (CSV)",
        data=csv_out,
        file_name=f"qapf_{sample_label.replace(' ', '_')}.csv",
        mime="text/csv",
        key="rock_qapf_csv",
    )
