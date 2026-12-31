import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Persentase Batuan — Streckeisen", page_icon="🪨", layout="wide")
st.title("🪨 Persentase Batuan — Streckeisen (QAPF Vulkanik)")
st.caption("Hitung persentase Q, A, P dari jumlah cacahan titik dan plot ke diagram terner QAPF Vulkanik.")

SQRT3_2 = np.sqrt(3.0) / 2.0


def fmt_id(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def qap_to_xy(q_pct: float, a_pct: float, p_pct: float):
    total = q_pct + a_pct + p_pct
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    qn = q_pct / total
    pn = p_pct / total
    x = pn + 0.5 * qn
    y = SQRT3_2 * qn
    return x, y


def _ratio_line_x(r: float, q_frac: float) -> float:
    t = q_frac / 0.60
    return (1.0 - t) * r + t * (0.3 + 0.4 * r)


def classify_streckeisen_volcanic(q_pct: float, a_pct: float, p_pct: float) -> str:
    if q_pct > 90:
        return "Quartzolite"
    if q_pct > 60:
        return "Quartz-rich granitoid"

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


def draw_streckeisen_volcanic(ax, show_guides: bool = True, q_val=None, a_val=None, p_val=None):
    # Segitiga utama (A kiri bawah [0,0], P kanan bawah [1,0], Q atas [0.5, sqrt(3)/2])
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=1.8, zorder=3)

    # Garis horizontal Q = 90%, 60%, dan 20%
    for q_frac, lw in [(0.90, 1.3), (0.60, 1.5), (0.20, 1.4)]:
        ax.plot(
            [0.5 * q_frac, 1.0 - 0.5 * q_frac],
            [SQRT3_2 * q_frac, SQRT3_2 * q_frac],
            color="black",
            linewidth=lw,
            zorder=2,
        )

    # Garis pembagi rasio P/(P+A) = 0.10, 0.35, 0.65
    for r in [0.10, 0.35, 0.65]:
        ax.plot([r, 0.3 + 0.4 * r], [0.0, 0.6 * SQRT3_2], color="black", linewidth=1.3, zorder=2)

    # Garis Q = 5% hanya di zona A-P (r <= 0.65)
    q5 = 0.05
    ax.plot([0.5 * q5, _ratio_line_x(0.65, q5)], [SQRT3_2 * q5, SQRT3_2 * q5], color="black", linewidth=1.2, zorder=2)

    # Tick marks pendek & lurus + angka 10..90
    for t in range(10, 100, 10):
        f = t / 100.0
        xl, yl = 0.5 * f, SQRT3_2 * f
        ax.plot([xl, xl - 0.010], [yl, yl], color="black", linewidth=1.0, zorder=3)
        ax.text(xl - 0.018, yl, f"{t}", fontsize=8.5, fontweight="bold", ha="right", va="center")

        xr, yr = 0.5 + 0.5 * f, SQRT3_2 * (1.0 - f)
        ax.plot([xr, xr + 0.010], [yr, yr], color="black", linewidth=1.0, zorder=3)
        ax.text(xr + 0.018, yr, f"{t}", fontsize=8.5, fontweight="bold", ha="left", va="center")

        xb = f
        ax.plot([xb, xb], [0.0, -0.012], color="black", linewidth=1.0, zorder=3)
        ax.text(xb, -0.022, f"{100 - t}", fontsize=8.5, fontweight="bold", ha="center", va="top")

    # Angka 0 dan 100 di sudut
    ax.text(0.475, SQRT3_2, "100", fontsize=8.5, fontweight="bold", ha="right", va="center")
    ax.text(0.515, SQRT3_2 + 0.002, "0", fontsize=8.5, fontweight="bold", ha="left", va="center")
    ax.text(-0.018, 0.005, "0", fontsize=8.5, fontweight="bold", ha="right", va="center")
    ax.text(0.0, -0.022, "100", fontsize=8.5, fontweight="bold", ha="center", va="top")
    ax.text(1.018, 0.005, "100", fontsize=8.5, fontweight="bold", ha="left", va="center")
    ax.text(1.0, -0.022, "0", fontsize=8.5, fontweight="bold", ha="center", va="top")

    # Label sudut
    ax.text(0.5, SQRT3_2 + 0.032, "Quartz", fontsize=11.5, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.05, -0.058, "K-Feldspar", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.04, -0.058, "Plagioclase", fontsize=11, fontweight="bold", ha="center", va="top")

    # Label bidang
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
    ax.text(0.355, SQRT3_2 * 0.40, "Syeno-\nrhyolite", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(0.515, SQRT3_2 * 0.40, "Monzo-\nrhyolite", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(0.705, SQRT3_2 * 0.40, "Dacite", fontsize=7.5, fontweight="bold", ha="center", va="center")

    ax.text(0.105, SQRT3_2 * 0.115, "K-Feldspar\nquartz\ntrachyte", fontsize=6.0, fontweight="bold", ha="center", va="center", linespacing=1.05)
    ax.text(0.265, SQRT3_2 * 0.125, "Quartz trachyte", fontsize=7.0, fontweight="bold", ha="center", va="center")
    ax.text(0.505, SQRT3_2 * 0.125, "Quartz latite", fontsize=7.0, fontweight="bold", ha="center", va="center")
    ax.text(0.770, SQRT3_2 * 0.135, "Basalt/Andesite", fontsize=7.2, fontweight="bold", ha="center", va="center")

    ax.text(0.068, SQRT3_2 * 0.025, "K-Feldspar\ntrachyte", fontsize=5.8, fontweight="bold", ha="center", va="center", linespacing=1.0)
    ax.text(0.205, SQRT3_2 * 0.025, "Trachyte", fontsize=6.8, fontweight="bold", ha="center", va="center")
    ax.text(0.505, SQRT3_2 * 0.025, "Latite", fontsize=6.8, fontweight="bold", ha="center", va="center")

    # 3 garis proyeksi merah berhenti pas di tepi segitiga
    if show_guides and q_val is not None and a_val is not None and p_val is not None:
        total = q_val + a_val + p_val
        if total > 0:
            qn, an, pn = q_val / total, a_val / total, p_val / total
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [SQRT3_2 * qn, SQRT3_2 * qn], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 + 0.5 * pn, pn], [SQRT3_2 * (1.0 - pn), 0.0], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 * (1.0 - an), 1.0 - an], [SQRT3_2 * (1.0 - an), 0.0], color="#b22222", linewidth=1.6, zorder=4)

    ax.set_xlim(-0.14, 1.14)
    ax.set_ylim(-0.11, SQRT3_2 + 0.09)
    ax.set_aspect("equal")
    ax.axis("off")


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

with st.container(border=True):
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
        klas_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_klas_custom")

    o1, o2 = st.columns([1, 1])
    with o1:
        show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_show_guides")
    with o2:
        point_color = st.color_picker("Warna Titik Plot", value="#00ff00", key="rock_point_color")

total_cnt = q_cnt + a_cnt + p_cnt
has_data = total_cnt > 0

if has_data:
    q_pct = (q_cnt / total_cnt) * 100.0
    a_pct = (a_cnt / total_cnt) * 100.0
    p_pct = (p_cnt / total_cnt) * 100.0
    klas_hasil = klas_custom.strip() or classify_streckeisen_volcanic(q_pct, a_pct, p_pct)
else:
    q_pct = a_pct = p_pct = 0.0
    klas_hasil = klas_custom.strip() or "Belum ada data (0)"

rows = [
    ("Kuarsa (Q)", q_cnt, q_pct),
    ("Alkali Feldspar (A)", a_cnt, a_pct),
    ("Plagioklas (P)", p_cnt, p_pct),
]
body_rows = "".join(
    f"<tr><td class='qap-label'>{lbl}</td><td class='qap-calc'>"
    f"<span class='qap-frac'><span class='qap-num'>{cnt}</span><span class='qap-den'>{total_cnt}</span></span>"
    f"&times; 100% = {fmt_id(pct) + ' %' if has_data else '0,00 %'}</td></tr>"
    for lbl, cnt, pct in rows
)
st.markdown(
    f"<table class='qap-table'><tr><th colspan='2' class='qap-header'>Perhitungan</th></tr>"
    f"{body_rows}"
    f"<tr><td colspan='2' class='qap-header'>Klasifikasi: {klas_hasil}</td></tr></table>",
    unsafe_allow_html=True,
)

with st.container(border=True):
    col_plot, col_meta = st.columns([1.4, 0.8])
    with col_plot:
        fig, ax = plt.subplots(figsize=(7.5, 7.2), facecolor="white")
        draw_streckeisen_volcanic(
            ax,
            show_guides=show_guides and has_data,
            q_val=q_pct if has_data else None,
            a_val=a_pct if has_data else None,
            p_val=p_pct if has_data else None,
        )
        if has_data:
            px, py = qap_to_xy(q_pct, a_pct, p_pct)
            ax.scatter([px], [py], s=260, color=point_color, edgecolors="none", zorder=6)
            if sample_label.strip():
                ax.text(px, py + 0.032, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

        plt.tight_layout()
        st.pyplot(fig)

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")
        suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "plot"
        st.download_button(
            "Unduh Diagram Streckeisen (PNG)",
            data=buf.getvalue(),
            file_name=f"streckeisen_{suffix}.png",
            mime="image/png",
            key="rock_streckeisen_png",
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
        st.dataframe(df_sum := summary_df, width="stretch", key="rock_streckeisen_table")
        st.metric("Total Cacahan", f"{total_cnt}")
