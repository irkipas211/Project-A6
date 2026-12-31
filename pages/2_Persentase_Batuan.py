import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Persentase Batuan", page_icon="🪨", layout="wide")
st.title("🪨 Persentase Batuan — Klasifikasi Terner")
st.caption("Pilih jenis diagram klasifikasi, masukkan data, lalu lihat tabel perhitungan dan plot ternernya.")

SQRT3_2 = np.sqrt(3.0) / 2.0


def fmt_id(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def ternary_to_xy(left_pct: float, right_pct: float, top_pct: float):
    total = left_pct + right_pct + top_pct
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    t_norm = top_pct / total
    r_norm = right_pct / total
    x = r_norm + 0.5 * t_norm
    y = SQRT3_2 * t_norm
    return x, y


def _ratio_line_x(r: float, q_frac: float) -> float:
    t = q_frac / 0.60
    return (1.0 - t) * r + t * (0.3 + 0.4 * r)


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


def classify_qap_plutonic(q_pct: float, a_pct: float, p_pct: float) -> str:
    if q_pct > 90:
        return "Quartzolite"
    if q_pct > 60:
        return "Quartz-rich granitoid"

    denom = a_pct + p_pct
    p_ratio = (p_pct / denom * 100.0) if denom > 0 else 0.0

    if q_pct >= 20:
        if p_ratio < 10:
            return "Alkali feldspar granite"
        if p_ratio < 35:
            return "Syenogranite"
        if p_ratio < 65:
            return "Monzogranite"
        if p_ratio < 90:
            return "Granodiorite"
        return "Tonalite"

    if q_pct >= 5:
        if p_ratio < 10:
            return "Alkali feldspar quartz syenite"
        if p_ratio < 35:
            return "Quartz syenite"
        if p_ratio < 65:
            return "Quartz monzonite"
        if p_ratio < 90:
            return "Quartz monzodiorite / Quartz monzogabbro"
        return "Quartz diorite / Quartz gabbro"

    if p_ratio < 10:
        return "Alkali feldspar syenite"
    if p_ratio < 35:
        return "Syenite"
    if p_ratio < 65:
        return "Monzonite"
    if p_ratio < 90:
        return "Monzodiorite / Monzogabbro"
    return "Diorite / Gabbro / Anorthosite"


def draw_qapf_base(ax, mode: str, show_guides: bool, q_val=None, af_val=None, p_val=None):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=1.8, zorder=3)

    if mode == "QAPF Vulkanik (Q-A-P)":
        for q_frac, lw in [(0.90, 1.3), (0.60, 1.5), (0.20, 1.4)]:
            ax.plot(
                [0.5 * q_frac, 1.0 - 0.5 * q_frac],
                [SQRT3_2 * q_frac, SQRT3_2 * q_frac],
                color="black",
                linewidth=lw,
                zorder=2,
            )
        for r in [0.10, 0.35, 0.65]:
            x0, y0 = r, 0.0
            x1, y1 = 0.3 + 0.4 * r, 0.6 * SQRT3_2
            ax.plot([x0, x1], [y0, y1], color="black", linewidth=1.3, zorder=2)

        q5 = 0.05
        ax.plot([0.5 * q5, _ratio_line_x(0.65, q5)], [SQRT3_2 * q5, SQRT3_2 * q5], color="black", linewidth=1.2, zorder=2)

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
    else:
        for q_frac, lw in [(0.90, 1.3), (0.60, 1.5), (0.20, 1.4), (0.05, 1.2)]:
            ax.plot(
                [0.5 * q_frac, 1.0 - 0.5 * q_frac],
                [SQRT3_2 * q_frac, SQRT3_2 * q_frac],
                color="black",
                linewidth=lw,
                zorder=2,
            )
        for r in [0.10, 0.35, 0.65, 0.90]:
            x0, y0 = r, 0.0
            x1, y1 = 0.3 + 0.4 * r, 0.6 * SQRT3_2
            ax.plot([x0, x1], [y0, y1], color="black", linewidth=1.3, zorder=2)

        ax.text(0.23, SQRT3_2 * 0.40, "Af\nGranite", fontsize=7.2, fontweight="bold", ha="center", va="center")
        ax.text(0.355, SQRT3_2 * 0.40, "Syeno-\ngranite", fontsize=7.2, fontweight="bold", ha="center", va="center")
        ax.text(0.515, SQRT3_2 * 0.40, "Monzo-\ngranite", fontsize=7.2, fontweight="bold", ha="center", va="center")
        ax.text(0.695, SQRT3_2 * 0.40, "Grano-\ndiorite", fontsize=7.2, fontweight="bold", ha="center", va="center")
        ax.text(0.835, SQRT3_2 * 0.40, "Tonalite", fontsize=7.2, fontweight="bold", ha="center", va="center")
        ax.text(0.775, SQRT3_2 * 0.125, "Diorite /\nGabbro", fontsize=7.2, fontweight="bold", ha="center", va="center")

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

    ax.text(0.475, SQRT3_2, "100", fontsize=8.5, fontweight="bold", ha="right", va="center")
    ax.text(0.515, SQRT3_2 + 0.002, "0", fontsize=8.5, fontweight="bold", ha="left", va="center")
    ax.text(-0.018, 0.005, "0", fontsize=8.5, fontweight="bold", ha="right", va="center")
    ax.text(0.0, -0.022, "100", fontsize=8.5, fontweight="bold", ha="center", va="top")
    ax.text(1.018, 0.005, "100", fontsize=8.5, fontweight="bold", ha="left", va="center")
    ax.text(1.0, -0.022, "0", fontsize=8.5, fontweight="bold", ha="center", va="top")

    ax.text(0.5, SQRT3_2 + 0.032, "Quartz", fontsize=11.5, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.05, -0.058, "K-Feldspar", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.04, -0.058, "Plagioclase", fontsize=11, fontweight="bold", ha="center", va="top")

    if show_guides and q_val is not None and af_val is not None and p_val is not None:
        total = q_val + af_val + p_val
        if total > 0:
            qn = q_val / total
            an = af_val / total
            pn = p_val / total
            px, py = ternary_to_xy(an, pn, qn)
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [py, py], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 + 0.5 * pn, pn], [SQRT3_2 * (1.0 - pn), 0.0], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 * (1.0 - an), 1.0 - an], [SQRT3_2 * (1.0 - an), 0.0], color="#b22222", linewidth=1.6, zorder=4)

    ax.set_xlim(-0.14, 1.14)
    ax.set_ylim(-0.11, SQRT3_2 + 0.09)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_afm_base(ax, show_guides: bool, a_val=None, f_val=None, m_val=None):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=1.8, zorder=3)

    t_curve = np.linspace(0.0, 1.0, 60)
    cx = 0.08 + 0.65 * t_curve
    cy = SQRT3_2 * (0.12 + 0.58 * (t_curve**1.4) * (1.0 - 0.35 * t_curve))
    ax.plot(cx, cy, color="#444444", linewidth=1.2, linestyle="--", zorder=2)

    ax.text(0.5, SQRT3_2 + 0.032, "A (Na₂O + K₂O)", fontsize=11, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.04, -0.058, "F (FeOt)", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.04, -0.058, "M (MgO)", fontsize=11, fontweight="bold", ha="center", va="top")

    ax.text(0.28, SQRT3_2 * 0.20, "Tholeiitic", fontsize=9, fontweight="bold", ha="center", va="center")
    ax.text(0.62, SQRT3_2 * 0.38, "Calc-alkaline", fontsize=9, fontweight="bold", ha="center", va="center")

    if show_guides and a_val is not None and f_val is not None and m_val is not None:
        total = a_val + f_val + m_val
        if total > 0:
            an, fn, mn = a_val / total, f_val / total, m_val / total
            px, py = ternary_to_xy(fn, mn, an)
            ax.plot([0.5 * an, 1.0 - 0.5 * an], [py, py], color="#b22222", linewidth=1.5, zorder=4)
            ax.plot([0.5 + 0.5 * mn, mn], [SQRT3_2 * (1.0 - mn), 0.0], color="#b22222", linewidth=1.5, zorder=4)
            ax.plot([0.5 * (1.0 - fn), 1.0 - fn], [SQRT3_2 * (1.0 - fn), 0.0], color="#b22222", linewidth=1.5, zorder=4)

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

diagram_mode = st.selectbox(
    "Pilih Diagram Klasifikasi",
    options=[
        "QAPF Vulkanik (Q-A-P)",
        "QAPF Plutonik (Q-A-P)",
        "AFM (A-F-M)",
    ],
    key="rock_diagram_select",
)

if diagram_mode in ("QAPF Vulkanik (Q-A-P)", "QAPF Plutonik (Q-A-P)"):
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.3])
    with c1:
        v1 = st.number_input("Kuarsa (Q)", min_value=0, value=0, step=1, key="rock_q_cnt")
    with c2:
        v2 = st.number_input("Alkali Feldspar (A)", min_value=0, value=0, step=1, key="rock_a_cnt")
    with c3:
        v3 = st.number_input("Plagioklas (P)", min_value=0, value=0, step=1, key="rock_p_cnt")
    with c4:
        sample_label = st.text_input("Label Sampel (opsional)", value="", key="rock_sample_label")
        klasifikasi_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_klas_custom")

    labels = ("Kuarsa (Q)", "Alkali Feldspar (A)", "Plagioklas (P)")
else:
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.3])
    with c1:
        v1 = st.number_input("A (Na₂O + K₂O)", min_value=0, value=0, step=1, key="rock_afm_a")
    with c2:
        v2 = st.number_input("F (FeOt)", min_value=0, value=0, step=1, key="rock_afm_f")
    with c3:
        v3 = st.number_input("M (MgO)", min_value=0, value=0, step=1, key="rock_afm_m")
    with c4:
        sample_label = st.text_input("Label Sampel (opsional)", value="", key="rock_sample_label")
        klasifikasi_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_klas_custom")

    labels = ("A (Na₂O + K₂O)", "F (FeOt)", "M (MgO)")

opt1, opt2 = st.columns([1, 1])
with opt1:
    show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_show_guides")
with opt2:
    point_color = st.color_picker("Warna Titik Plot", value="#00ff00", key="rock_point_color")

total_cnt = v1 + v2 + v3
has_data = total_cnt > 0

if has_data:
    p1 = (v1 / total_cnt) * 100.0
    p2 = (v2 / total_cnt) * 100.0
    p3 = (v3 / total_cnt) * 100.0
    if diagram_mode == "QAPF Vulkanik (Q-A-P)":
        auto_class = classify_qap_volcanic(p1, p2, p3)
    elif diagram_mode == "QAPF Plutonik (Q-A-P)":
        auto_class = classify_qap_plutonic(p1, p2, p3)
    else:
        auto_class = "Afinitas Magma AFM (cek kurva referensi)"
    klasifikasi_hasil = klasifikasi_custom.strip() or auto_class
else:
    p1 = p2 = p3 = 0.0
    klasifikasi_hasil = klasifikasi_custom.strip() or "Belum ada data (0)"

rows = [
    (labels[0], v1, p1),
    (labels[1], v2, p2),
    (labels[2], v3, p3),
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
    f"<tr><td colspan='2' class='qap-header'>Klasifikasi: {klasifikasi_hasil}</td></tr></table>",
    unsafe_allow_html=True,
)

col_plot, col_meta = st.columns([1.4, 0.8])

with col_plot:
    fig, ax = plt.subplots(figsize=(7.5, 7.2), facecolor="white")

    if diagram_mode in ("QAPF Vulkanik (Q-A-P)", "QAPF Plutonik (Q-A-P)"):
        draw_qapf_base(
            ax,
            mode=diagram_mode,
            show_guides=show_guides and has_data,
            q_val=p1 if has_data else None,
            af_val=p2 if has_data else None,
            p_val=p3 if has_data else None,
        )
        px, py = ternary_to_xy(p2, p3, p1)
    else:
        draw_afm_base(
            ax,
            show_guides=show_guides and has_data,
            a_val=p1 if has_data else None,
            f_val=p2 if has_data else None,
            m_val=p3 if has_data else None,
        )
        px, py = ternary_to_xy(p2, p3, p1)

    if has_data:
        ax.scatter([px], [py], s=260, color=point_color, edgecolors="none", zorder=6)
        if sample_label.strip():
            ax.text(px, py + 0.032, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

    plt.tight_layout()
    st.pyplot(fig)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")
    file_suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "plot"
    mode_slug = diagram_mode.split(" ")[0].lower()
    st.download_button(
        "Unduh Diagram (PNG)",
        data=buf.getvalue(),
        file_name=f"{mode_slug}_{file_suffix}.png",
        mime="image/png",
        key="rock_diagram_png",
    )
    plt.close(fig)

with col_meta:
    st.subheader("Rekap Data")
    summary_df = pd.DataFrame(
        {
            "Komponen": list(labels),
            "Input": [v1, v2, v3],
            "Persentase (%)": [round(p1, 2), round(p2, 2), round(p3, 2)],
        }
    )
    st.dataframe(summary_df, width="stretch", key="rock_summary_table")
    st.metric("Total Input", f"{total_cnt}")
