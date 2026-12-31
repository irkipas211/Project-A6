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
    if q_pct > 90:
        return "Quartzolite"
    if q_pct > 60:
        return "Quartz-rich granitoid / Batuan kaya kuarsa"

    denom = a_pct + p_pct
    p_ratio = (p_pct / denom * 100.0) if denom > 0 else 0.0

    if q_pct >= 20:
        if p_ratio < 10:
            return "K-feldspar rhyolite"
        if p_ratio < 35:
            return "Syeno-rhyolite"
        if p_ratio < 65:
            return "Monzo-rhyolite"
        return "Dacite"

    if q_pct >= 5:
        if p_ratio < 10:
            return "K-Feldspar quartz trachyte"
        if p_ratio < 35:
            return "Quartz trachyte"
        if p_ratio < 65:
            return "Quartz latite"
        return "Basalt/Andesite"

    if p_ratio < 10:
        return "K-Feldspar trachyte"
    if p_ratio < 35:
        return "Trachyte"
    if p_ratio < 65:
        return "Latite"
    return "Basalt/Andesite"


def qapf_to_xy(q: float, af: float, p: float):
    total = q + af + p
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    qn = q / total
    pn = p / total
    x = pn + 0.5 * qn
    y = SQRT3_2 * qn
    return x, y


def _ratio_line_x(r: float, q_frac: float) -> float:
    """Posisi x pada garis pembagi P/(P+Af)=r di ketinggian q_frac (0..0.60)."""
    t = q_frac / 0.60
    return (1.0 - t) * r + t * (0.3 + 0.4 * r)


def draw_qapf_base(ax, show_guides=True, q_val=None, af_val=None, p_val=None):
    # Segitiga utama (Af kiri bawah [0,0], P kanan bawah [1,0], Q atas [0.5, sqrt(3)/2])
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=1.8, zorder=3)

    # Garis horizontal Q = 90%, 60%, dan 20% (penuh dari kiri ke kanan)
    for q_frac, lw in [(0.90, 1.3), (0.60, 1.5), (0.20, 1.4)]:
        ax.plot(
            [0.5 * q_frac, 1.0 - 0.5 * q_frac],
            [SQRT3_2 * q_frac, SQRT3_2 * q_frac],
            color="black",
            linewidth=lw,
            zorder=2,
        )

    # Garis pembagi rasio P/(P+Af) = 0.10, 0.35, 0.65 saja (tanpa garis kanan 0.90)
    for r in [0.10, 0.35, 0.65]:
        x0, y0 = r, 0.0
        x1, y1 = 0.3 + 0.4 * r, 0.6 * SQRT3_2
        ax.plot([x0, x1], [y0, y1], color="black", linewidth=1.3, zorder=2)

    # Garis Q = 5% hanya di zona Af-P (r <= 0.65), tidak memotong Basalt/Andesite
    q5 = 0.05
    y5 = SQRT3_2 * q5
    x5_l = 0.5 * q5
    x5_r = _ratio_line_x(0.65, q5)
    ax.plot([x5_l, x5_r], [y5, y5], color="black", linewidth=1.2, zorder=2)

    # Tick marks pendek & lurus di ketiga sisi + angka 10..90
    for t in range(10, 100, 10):
        f = t / 100.0

        # Sisi kiri (Q naik 10..90 dari bawah ke atas)
        xl, yl = 0.5 * f, SQRT3_2 * f
        ax.plot([xl, xl - 0.010], [yl, yl], color="black", linewidth=1.0, zorder=3)
        ax.text(xl - 0.018, yl, f"{t}", fontsize=8.5, fontweight="bold", ha="right", va="center")

        # Sisi kanan (10 di atas -> 90 di bawah, tepat di tepi segitiga)
        xr, yr = 0.5 + 0.5 * f, SQRT3_2 * (1.0 - f)
        ax.plot([xr, xr + 0.010], [yr, yr], color="black", linewidth=1.0, zorder=3)
        ax.text(xr + 0.018, yr, f"{t}", fontsize=8.5, fontweight="bold", ha="left", va="center")

        # Sisi bawah (Af: 90 di kiri -> 10 di kanan)
        xb = f
        ax.plot([xb, xb], [0.0, -0.012], color="black", linewidth=1.0, zorder=3)
        ax.text(xb, -0.022, f"{100 - t}", fontsize=8.5, fontweight="bold", ha="center", va="top")

    # Angka 0 dan 100 di ketiga sudut
    ax.text(0.475, SQRT3_2, "100", fontsize=8.5, fontweight="bold", ha="right", va="center")
    ax.text(0.515, SQRT3_2 + 0.002, "0", fontsize=8.5, fontweight="bold", ha="left", va="center")

    ax.text(-0.018, 0.005, "0", fontsize=8.5, fontweight="bold", ha="right", va="center")
    ax.text(0.0, -0.022, "100", fontsize=8.5, fontweight="bold", ha="center", va="top")

    ax.text(1.018, 0.005, "100", fontsize=8.5, fontweight="bold", ha="left", va="center")
    ax.text(1.0, -0.022, "0", fontsize=8.5, fontweight="bold", ha="center", va="top")

    # Label sudut utama
    ax.text(0.5, SQRT3_2 + 0.032, "Quartz", fontsize=11.5, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.05, -0.058, "K-Feldspar", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.04, -0.058, "Plagioclase", fontsize=11, fontweight="bold", ha="center", va="top")

    # Label K-feldspar rhyolite lebih miring mengikuti sisi kiri (65°)
    q_mid_rhy = 0.40
    x_rhy_mid = 0.5 * (0.5 * q_mid_rhy + _ratio_line_x(0.10, q_mid_rhy))
    ax.text(
        x_rhy_mid,
        SQRT3_2 * q_mid_rhy,
        "K-feldspar rhyolite",
        fontsize=6.4,
        fontweight="bold",
        ha="center",
        va="center",
        rotation=65,
        rotation_mode="anchor",
    )

    # Label bidang lainnya
    ax.text(0.355, SQRT3_2 * 0.40, "Syeno-\nrhyolite", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(0.515, SQRT3_2 * 0.40, "Monzo-\nrhyolite", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(0.705, SQRT3_2 * 0.40, "Dacite", fontsize=7.5, fontweight="bold", ha="center", va="center")

    ax.text(
        0.105,
        SQRT3_2 * 0.115,
        "K-Feldspar\nquartz\ntrachyte",
        fontsize=6.0,
        fontweight="bold",
        ha="center",
        va="center",
        linespacing=1.05,
    )
    ax.text(0.265, SQRT3_2 * 0.125, "Quartz trachyte", fontsize=7.0, fontweight="bold", ha="center", va="center")
    ax.text(0.505, SQRT3_2 * 0.125, "Quartz latite", fontsize=7.0, fontweight="bold", ha="center", va="center")
    ax.text(0.770, SQRT3_2 * 0.135, "Basalt/Andesite", fontsize=7.2, fontweight="bold", ha="center", va="center")

    ax.text(
        0.068,
        SQRT3_2 * 0.025,
        "K-Feldspar\ntrachyte",
        fontsize=5.8,
        fontweight="bold",
        ha="center",
        va="center",
        linespacing=1.0,
    )
    ax.text(0.205, SQRT3_2 * 0.025, "Trachyte", fontsize=6.8, fontweight="bold", ha="center", va="center")
    ax.text(0.505, SQRT3_2 * 0.025, "Latite", fontsize=6.8, fontweight="bold", ha="center", va="center")

    # 3 Garis proyeksi merah berhenti tepat di tepi segitiga
    if show_guides and q_val is not None and af_val is not None and p_val is not None:
        total = q_val + af_val + p_val
        if total > 0:
            qn = q_val / total
            an = af_val / total
            pn = p_val / total
            px, py = qapf_to_xy(q_val, af_val, p_val)

            # 1. Garis horizontal konstan Q (berhenti tepat di sisi kiri dan kanan)
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [py, py], color="#b22222", linewidth=1.6, zorder=4)
            # 2. Garis konstan P (berhenti tepat di sisi kanan dan alas bawah)
            x_p1, y_p1 = 0.5 + 0.5 * pn, SQRT3_2 * (1.0 - pn)
            ax.plot([x_p1, pn], [y_p1, 0.0], color="#b22222", linewidth=1.6, zorder=4)
            # 3. Garis konstan Af (berhenti tepat di sisi kiri dan alas bawah)
            x_a1, y_a1 = 0.5 * (1.0 - an), SQRT3_2 * (1.0 - an)
            ax.plot([x_a1, 1.0 - an], [y_a1, 0.0], color="#b22222", linewidth=1.6, zorder=4)

    ax.set_xlim(-0.14, 1.14)
    ax.set_ylim(-0.11, SQRT3_2 + 0.09)
    ax.set_aspect("equal")
    ax.axis("off")


st.subheader("Input Jumlah Titik / Cacahan (Q, A, P)")
c1, c2, c3, c4 = st.columns([1, 1, 1, 1.3])
with c1:
    q_cnt = st.number_input("Kuarsa (Q)", min_value=0, value=0, step=1, key="rock_q_cnt")
with c2:
    a_cnt = st.number_input("Alkali Feldspar (A)", min_value=0, value=0, step=1, key="rock_a_cnt")
with c3:
    p_cnt = st.number_input("Plagioklas (P)", min_value=0, value=0, step=1, key="rock_p_cnt")
with c4:
    sample_label = st.text_input("Label Sampel (opsional)", value="", key="rock_sample_label")
    klasifikasi_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_klas_custom")

opt1, opt2 = st.columns([1, 1])
with opt1:
    show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_show_guides")
with opt2:
    point_color = st.color_picker("Warna Titik Plot", value="#00ff00", key="rock_point_color")

total_cnt = q_cnt + a_cnt + p_cnt
has_data = total_cnt > 0

if has_data:
    q_pct = (q_cnt / total_cnt) * 100.0
    a_pct = (a_cnt / total_cnt) * 100.0
    p_pct = (p_cnt / total_cnt) * 100.0
    klasifikasi_hasil = klasifikasi_custom.strip() or classify_qap_volcanic(q_pct, a_pct, p_pct)
else:
    q_pct = 0.0
    a_pct = 0.0
    p_pct = 0.0
    klasifikasi_hasil = klasifikasi_custom.strip() or "Belum ada data (0)"

# Tabel Perhitungan mengikuti tema Light / Dark Mode Streamlit
st.markdown(
    """
    <style>
        .qap-table {
            width: 100%;
            border-collapse: collapse;
            background-color: var(--background-color, transparent);
            color: var(--text-color, inherit);
            font-size: 1rem;
            border: 1.5px solid rgba(128, 128, 128, 0.55);
            border-color: color-mix(in srgb, var(--text-color, currentColor) 45%, transparent);
            margin-bottom: 1rem;
        }
        .qap-table th, .qap-table td {
            border: 1px solid rgba(128, 128, 128, 0.45);
            border-color: color-mix(in srgb, var(--text-color, currentColor) 35%, transparent);
            padding: 10px 14px;
            vertical-align: middle;
        }
        .qap-header {
            text-align: center;
            font-weight: 700;
            background-color: var(--secondary-background-color, rgba(128, 128, 128, 0.12));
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
            border-bottom: 1px solid currentColor;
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
    pct_text = f"{fmt_id(pct)} %" if has_data else "0,00 %"
    body_rows += (
        f"<tr>"
        f"<td class='qap-label'>{label}</td>"
        f"<td class='qap-calc'>"
        f"<span class='qap-frac'><span class='qap-num'>{cnt}</span><span class='qap-den'>{total_cnt}</span></span>"
        f"&times; 100% = {pct_text}"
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
    fig, ax = plt.subplots(figsize=(7.5, 7.2), facecolor="white")
    draw_qapf_base(
        ax,
        show_guides=show_guides and has_data,
        q_val=q_pct if has_data else None,
        af_val=a_pct if has_data else None,
        p_val=p_pct if has_data else None,
    )

    if has_data:
        px, py = qapf_to_xy(q_pct, a_pct, p_pct)
        ax.scatter([px], [py], s=260, color=point_color, edgecolors="none", zorder=6)
        if sample_label.strip():
            ax.text(px, py + 0.032, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

    plt.tight_layout()
    st.pyplot(fig)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")
    file_suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "plot"
    st.download_button(
        "Unduh Diagram QAPF (PNG)",
        data=buf.getvalue(),
        file_name=f"qapf_{file_suffix}.png",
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
