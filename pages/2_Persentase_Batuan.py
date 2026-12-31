import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Persentase Batuan — Streckeisen", page_icon="🪨", layout="wide")
st.title("🪨 Persentase Batuan — Streckeisen (QAPF & A-P-F)")
st.caption("Hitung persentase komposisi dan plot ke diagram ganda QAPF (atas) serta A-P-F (bawah).")

SQRT3_2 = np.sqrt(3.0) / 2.0

APF_FIELDS = [
    "Otomatis (dari input)",
    "phonolite",
    "tephritic phonolite",
    "phonolitic basanite",
    "phonolitic tephrite",
    "basanite tephrite",
    "phonolitic foidite",
    "tephritic foidite",
    "foidite",
]


def fmt_id(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def qap_to_xy(q_pct: float, a_pct: float, p_pct: float):
    total = q_pct + a_pct + p_pct
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    qn = q_pct / total
    pn = p_pct / total
    return pn + 0.5 * qn, SQRT3_2 * qn


def apf_to_xy(a_pct: float, p_pct: float, f_pct: float):
    """Koordinat segitiga terbalik (F di bawah [0.5, -SQRT3_2], A kiri [0,0], P kanan [1,0])."""
    total = a_pct + p_pct + f_pct
    if total <= 0:
        return 0.5, -SQRT3_2 / 3.0
    fn = f_pct / total
    pn = p_pct / total
    return pn + 0.5 * fn, -SQRT3_2 * fn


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
            return "alkali feldspar rhyolite"
        if p_ratio < 65:
            return "rhyolite"
        return "dacite"

    if q_pct >= 5:
        if p_ratio < 10:
            return "quartz alkali feldspar trachyte"
        if p_ratio < 35:
            return "quartz trachyte"
        if p_ratio < 65:
            return "quartz latite"
        return "basalt/andesite"

    if p_ratio < 10:
        return "alkali feldspar trachyte"
    if p_ratio < 35:
        return "trachyte"
    if p_ratio < 65:
        return "latite"
    return "basalt/andesite"


def classify_apf_field(a_pct: float, p_pct: float, f_pct: float) -> str:
    total = a_pct + p_pct + f_pct
    if total <= 0:
        return "Belum ada data (0)"
    f_share = (f_pct / total) * 100.0
    denom = a_pct + p_pct
    p_ratio = (p_pct / denom * 100.0) if denom > 0 else 50.0

    if f_share >= 90:
        return "foidite"
    if f_share >= 60:
        return "phonolitic foidite" if p_ratio < 50 else "tephritic foidite"
    if f_share >= 10:
        if p_ratio < 10:
            return "phonolite"
        if p_ratio < 50:
            return "tephritic phonolite"
        if p_ratio < 90:
            return "phonolitic basanite / phonolitic tephrite"
        return "basanite tephrite"
    return "foid-bearing trachyte / latite"


def draw_streckeisen_volcanic(ax, show_guides: bool = True, q_val=None, a_val=None, p_val=None):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="#4a4a4a", linewidth=1.6, zorder=3)

    # Highlight dacite sesuai rujukan
    dacite_poly_x = [
        _ratio_line_x(0.65, 0.60),
        1.0 - 0.5 * 0.60,
        1.0 - 0.5 * 0.20,
        _ratio_line_x(0.65, 0.20),
    ]
    dacite_poly_y = [SQRT3_2 * 0.60, SQRT3_2 * 0.60, SQRT3_2 * 0.20, SQRT3_2 * 0.20]
    ax.fill(dacite_poly_x, dacite_poly_y, color="#4cc9f0", alpha=0.85, zorder=1)

    for q_frac, lw in [(0.90, 1.1), (0.60, 1.4), (0.20, 1.3)]:
        ax.plot([0.5 * q_frac, 1.0 - 0.5 * q_frac], [SQRT3_2 * q_frac, SQRT3_2 * q_frac], color="#4a4a4a", linewidth=lw, zorder=2)

    for r in [0.10, 0.65]:
        ax.plot([r, 0.3 + 0.4 * r], [0.0, 0.6 * SQRT3_2], color="#4a4a4a", linewidth=1.2, zorder=2)
    for r in [0.35, 0.90]:
        ax.plot([r, 0.3 + 0.4 * r], [0.2 * SQRT3_2, 0.6 * SQRT3_2], color="#666666", linewidth=1.1, linestyle="--", zorder=2)

    for t in [60, 90]:
        f = t / 100.0
        xl, yl = 0.5 * f, SQRT3_2 * f
        xr, yr = 0.5 + 0.5 * f, SQRT3_2 * (1.0 - f)
        ax.text(xl - 0.018, yl, f"{t}", fontsize=8.5, fontweight="bold", color="#4a4a4a", ha="right", va="center")
        ax.text(xr + 0.018, yr, f"{t}", fontsize=8.5, fontweight="bold", color="#4a4a4a", ha="left", va="center")

    ax.text(1.018, SQRT3_2 * 0.20, "20", fontsize=8.5, fontweight="bold", color="#4a4a4a", ha="left", va="center")
    for r_lbl in [10, 35, 65, 90]:
        ax.text(_ratio_line_x(r_lbl / 100.0, 0.20), SQRT3_2 * 0.20 + 0.012, f"{r_lbl}", fontsize=8, color="#4a4a4a", ha="center", va="bottom")

    ax.text(0.5, SQRT3_2 + 0.032, "Q", fontsize=14, fontweight="bold", color="#4a4a4a", ha="center", va="bottom")
    ax.text(-0.06, 0.0, "A", fontsize=14, fontweight="bold", color="#4a4a4a", ha="right", va="center")
    ax.text(1.06, 0.0, "P", fontsize=14, fontweight="bold", color="#4a4a4a", ha="left", va="center")

    q_mid_rhy = 0.40
    ax.text(
        0.5 * (0.5 * q_mid_rhy + _ratio_line_x(0.10, q_mid_rhy)),
        SQRT3_2 * q_mid_rhy,
        "alkali feldspar rhyolite",
        fontsize=6.2,
        color="#333333",
        ha="center",
        va="center",
        rotation=60,
    )
    ax.text(0.41, SQRT3_2 * 0.40, "rhyolite", fontsize=10, color="#4a4a4a", ha="center", va="center")
    ax.text(0.70, SQRT3_2 * 0.40, "dacite", fontsize=10, color="#222222", ha="center", va="center")
    ax.text(0.24, SQRT3_2 * 0.125, "quartz\ntrachyte", fontsize=7.5, color="#4a4a4a", ha="center", va="center")
    ax.text(0.50, SQRT3_2 * 0.125, "quartz\nlatite", fontsize=7.5, color="#4a4a4a", ha="center", va="center")
    ax.text(0.81, SQRT3_2 * 0.11, "basalt\nandesite", fontsize=9.5, color="#4a4a4a", ha="center", va="center")

    if show_guides and q_val is not None and a_val is not None and p_val is not None:
        total = q_val + a_val + p_val
        if total > 0:
            qn, an, pn = q_val / total, a_val / total, p_val / total
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [SQRT3_2 * qn, SQRT3_2 * qn], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 + 0.5 * pn, pn], [SQRT3_2 * (1.0 - pn), 0.0], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 * (1.0 - an), 1.0 - an], [SQRT3_2 * (1.0 - an), 0.0], color="#b22222", linewidth=1.6, zorder=4)

    ax.set_xlim(-0.16, 1.16)
    ax.set_ylim(-0.04, SQRT3_2 + 0.10)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_apf_lower(ax, selected_field: str, show_guides: bool = True, a_val=None, p_val=None, f_val=None):
    """Segitiga bawah A-P-F sesuai rujukan[cite: 3] dengan highlight bidang dari selectbox."""
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, -SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="#4a4a4a", linewidth=1.6, zorder=3)

    polygons = {
        "phonolite": (
            [0.10, 0.50, 0.50 + 0.5 * 0.40, 0.10 + 0.5 * 0.40],
            [0.0, 0.0, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60],
        ),
        "tephritic phonolite": (
            [0.10, 0.50, 0.50, 0.10 + 0.5 * 0.40],
            [0.0, 0.0, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60],
        ),
        "phonolitic basanite": (
            [0.50, 0.90, 0.50 + 0.5 * 0.40, 0.50],
            [0.0, 0.0, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60],
        ),
        "phonolitic tephrite": (
            [0.50, 0.90, 0.50 + 0.5 * 0.40, 0.50],
            [0.0, 0.0, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60],
        ),
        "basanite tephrite": (
            [0.90, 1.0, 0.50 + 0.5 * 0.40, 0.50 + 0.5 * 0.40],
            [0.0, 0.0, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60],
        ),
        "phonolitic foidite": (
            [0.10 + 0.5 * 0.40, 0.50, 0.50, 0.5 * 0.90],
            [-SQRT3_2 * 0.60, -SQRT3_2 * 0.60, -SQRT3_2 * 0.90, -SQRT3_2 * 0.90],
        ),
        "tephritic foidite": (
            [0.50, 0.50 + 0.5 * 0.40, 1.0 - 0.5 * 0.90, 0.50],
            [-SQRT3_2 * 0.60, -SQRT3_2 * 0.60, -SQRT3_2 * 0.90, -SQRT3_2 * 0.90],
        ),
        "foidite": (
            [0.5 * 0.90, 1.0 - 0.5 * 0.90, 0.50],
            [-SQRT3_2 * 0.90, -SQRT3_2 * 0.90, -SQRT3_2],
        ),
    }

    if selected_field in polygons:
        px_poly, py_poly = polygons[selected_field]
        ax.fill(px_poly, py_poly, color="#4cc9f0", alpha=0.80, zorder=1)

    for f_frac, lw in [(0.60, 1.3), (0.90, 1.1)]:
        ax.plot([0.5 * f_frac, 1.0 - 0.5 * f_frac], [-SQRT3_2 * f_frac, -SQRT3_2 * f_frac], color="#4a4a4a", linewidth=lw, zorder=2)

    ax.plot([0.10, 0.10 + 0.5 * 0.60], [0.0, -SQRT3_2 * 0.60], color="#4a4a4a", linewidth=1.2, zorder=2)
    ax.plot([0.90, 1.0 - 0.5 * 0.60], [0.0, -SQRT3_2 * 0.60], color="#4a4a4a", linewidth=1.2, zorder=2)
    ax.plot([0.50, 0.50], [0.0, -SQRT3_2 * 0.90], color="#4a4a4a", linewidth=1.3, zorder=2)

    for t in [60, 90]:
        f = t / 100.0
        xl, yl = 0.5 * f, -SQRT3_2 * f
        xr, yr = 0.5 + 0.5 * f, -SQRT3_2 * f
        ax.text(xl - 0.018, yl, f"{t}", fontsize=8.5, fontweight="bold", color="#4a4a4a", ha="right", va="center")
        ax.text(xr + 0.018, yr, f"{t}", fontsize=8.5, fontweight="bold", color="#4a4a4a", ha="left", va="center")

    ax.text(0.10, 0.015, "10", fontsize=8, color="#4a4a4a", ha="center", va="bottom")
    ax.text(0.50, 0.015, "50", fontsize=8, color="#4a4a4a", ha="center", va="bottom")
    ax.text(0.90, 0.015, "90", fontsize=8, color="#4a4a4a", ha="center", va="bottom")
    ax.text(1.018, -0.02, "10", fontsize=8.5, fontweight="bold", color="#4a4a4a", ha="left", va="center")

    ax.text(0.5, -SQRT3_2 - 0.032, "F", fontsize=14, fontweight="bold", color="#4a4a4a", ha="center", va="top")
    ax.text(0.24, -SQRT3_2 * 0.34, "phonolite", fontsize=8.2, color="#333333", ha="center", va="center", rotation=-58)
    ax.text(0.37, -SQRT3_2 * 0.30, "tephritic\nphonolite", fontsize=8.5, color="#333333", ha="center", va="center")
    ax.text(0.66, -SQRT3_2 * 0.22, "phonolitic\nbasanite", fontsize=8.2, color="#333333", ha="center", va="center")
    ax.text(0.66, -SQRT3_2 * 0.44, "phonolitic\ntephrite", fontsize=8.2, color="#333333", ha="center", va="center")
    ax.text(0.84, -SQRT3_2 * 0.34, "basanite tephrite", fontsize=8.0, color="#333333", ha="center", va="center", rotation=58)
    ax.text(0.39, -SQRT3_2 * 0.74, "phonolitic\nfoidite", fontsize=7.5, color="#333333", ha="center", va="center")
    ax.text(0.61, -SQRT3_2 * 0.74, "tephritic\nfoidite", fontsize=7.5, color="#333333", ha="center", va="center")
    ax.text(0.50, -SQRT3_2 * 0.94, "foidite", fontsize=7.5, color="#333333", ha="center", va="center")

    if show_guides and a_val is not None and p_val is not None and f_val is not None:
        total = a_val + p_val + f_val
        if total > 0:
            an, pn, fn = a_val / total, p_val / total, f_val / total
            ax.plot([0.5 * fn, 1.0 - 0.5 * fn], [-SQRT3_2 * fn, -SQRT3_2 * fn], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 + 0.5 * pn, pn], [-SQRT3_2 * (1.0 - pn), 0.0], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 * (1.0 - an), 1.0 - an], [-SQRT3_2 * (1.0 - an), 0.0], color="#b22222", linewidth=1.6, zorder=4)

    ax.set_xlim(-0.16, 1.16)
    ax.set_ylim(-SQRT3_2 - 0.10, 0.05)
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
    st.subheader("Input Jumlah Titik / Cacahan (Q, A, P, F)")
    c1, c2, c3, c4, c5 = st.columns([1, 1, 1, 1, 1.3])
    with c1:
        q_cnt = st.number_input("Kuarsa (Q)", min_value=0, value=0, step=1, key="rock_q_cnt")
    with c2:
        a_cnt = st.number_input("Alkali Feldspar (A)", min_value=0, value=0, step=1, key="rock_a_cnt")
    with c3:
        p_cnt = st.number_input("Plagioklas (P)", min_value=0, value=0, step=1, key="rock_p_cnt")
    with c4:
        f_cnt = st.number_input("Feldspatoid (F)", min_value=0, value=0, step=1, key="rock_f_cnt")
    with c5:
        apf_select = st.selectbox("Bidang Segitiga A-P-F", options=APF_FIELDS, key="rock_apf_selectbox")
        sample_label = st.text_input("Label Sampel (opsional)", value="", key="rock_sample_label")

    o1, o2, o3 = st.columns([1, 1, 1.4])
    with o1:
        show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_show_guides")
    with o2:
        point_color = st.color_picker("Warna Titik Plot", value="#00ff00", key="rock_point_color")
    with o3:
        klas_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_klas_custom")

total_qap = q_cnt + a_cnt + p_cnt
has_qap = total_qap > 0
q_pct = (q_cnt / total_qap * 100.0) if has_qap else 0.0
a_qap_pct = (a_cnt / total_qap * 100.0) if has_qap else 0.0
p_qap_pct = (p_cnt / total_qap * 100.0) if has_qap else 0.0

total_apf = a_cnt + p_cnt + f_cnt
has_apf = total_apf > 0
a_apf_pct = (a_cnt / total_apf * 100.0) if has_apf else 0.0
p_apf_pct = (p_cnt / total_apf * 100.0) if has_apf else 0.0
f_apf_pct = (f_cnt / total_apf * 100.0) if has_apf else 0.0

active_apf_field = classify_apf_field(a_cnt, p_cnt, f_cnt) if apf_select == "Otomatis (dari input)" else apf_select
klas_qap = klas_custom.strip() or (classify_streckeisen_volcanic(q_pct, a_qap_pct, p_qap_pct) if has_qap else "Belum ada data (0)")
klas_apf = klas_custom.strip() or (active_apf_field if (has_apf or apf_select != "Otomatis (dari input)") else "Belum ada data (0)")

rows_qap = [
    ("Kuarsa (Q)", q_cnt, q_pct),
    ("Alkali Feldspar (A)", a_cnt, a_qap_pct),
    ("Plagioklas (P)", p_cnt, p_qap_pct),
]
body_qap = "".join(
    f"<tr><td class='qap-label'>{lbl}</td><td class='qap-calc'>"
    f"<span class='qap-frac'><span class='qap-num'>{cnt}</span><span class='qap-den'>{total_qap}</span></span>"
    f"&times; 100% = {fmt_id(pct) + ' %' if has_qap else '0,00 %'}</td></tr>"
    for lbl, cnt, pct in rows_qap
)
st.markdown(
    f"<table class='qap-table'><tr><th colspan='2' class='qap-header'>Perhitungan QAP</th></tr>"
    f"{body_qap}"
    f"<tr><td colspan='2' class='qap-header'>Klasifikasi: {klas_qap}</td></tr></table>",
    unsafe_allow_html=True,
)

with st.container(border=True):
    col_plot, col_meta = st.columns([1.4, 0.8])
    with col_plot:
        fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=(7.5, 11.2), facecolor="white", gridspec_kw={"hspace": 0.04})

        draw_streckeisen_volcanic(
            ax_top,
            show_guides=show_guides and has_qap,
            q_val=q_pct if has_qap else None,
            a_val=a_qap_pct if has_qap else None,
            p_val=p_qap_pct if has_qap else None,
        )
        if has_qap:
            px, py = qap_to_xy(q_pct, a_qap_pct, p_qap_pct)
            ax_top.scatter([px], [py], s=220, color=point_color, edgecolors="none", zorder=6)
            if sample_label.strip():
                ax_top.text(px, py + 0.03, sample_label.strip(), fontsize=9, fontweight="bold", ha="center", va="bottom", zorder=7)

        draw_apf_lower(
            ax_bot,
            selected_field=active_apf_field,
            show_guides=show_guides and has_apf,
            a_val=a_apf_pct if has_apf else None,
            p_val=p_apf_pct if has_apf else None,
            f_val=f_apf_pct if has_apf else None,
        )
        if has_apf:
            fx, fy = apf_to_xy(a_apf_pct, p_apf_pct, f_apf_pct)
            ax_bot.scatter([fx], [fy], s=220, color=point_color, edgecolors="none", zorder=6)

        plt.tight_layout()
        st.pyplot(fig)

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")
        suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "plot"
        st.download_button(
            "Unduh Diagram QAPF–APF (PNG)",
            data=buf.getvalue(),
            file_name=f"qapf_apf_{suffix}.png",
            mime="image/png",
            key="rock_qapf_apf_png",
        )
        plt.close(fig)

    with col_meta:
        st.subheader("Rekap QAP")
        df_qap = pd.DataFrame(
            {
                "Komponen": ["Kuarsa (Q)", "Alkali Feldspar (A)", "Plagioklas (P)"],
                "Cacahan": [q_cnt, a_cnt, p_cnt],
                "Persentase (%)": [round(q_pct, 2), round(a_qap_pct, 2), round(p_qap_pct, 2)],
            }
        )
        st.dataframe(df_qap, width="stretch", key="rock_qap_table")
        st.metric("Total QAP", f"{total_qap}")

        st.subheader("Rekap A-P-F")
        df_apf = pd.DataFrame(
            {
                "Komponen": ["Alkali Feldspar (A)", "Plagioklas (P)", "Feldspatoid (F)"],
                "Cacahan": [a_cnt, p_cnt, f_cnt],
                "Persentase (%)": [round(a_apf_pct, 2), round(p_apf_pct, 2), round(f_apf_pct, 2)],
            }
        )
        st.dataframe(df_apf, width="stretch", key="rock_apf_table")
        st.metric("Total A-P-F", f"{total_apf}")

rows_apf = [
    ("Alkali Feldspar (A)", a_cnt, a_apf_pct),
    ("Plagioklas (P)", p_cnt, p_apf_pct),
    ("Feldspatoid (F)", f_cnt, f_apf_pct),
]
body_apf = "".join(
    f"<tr><td class='qap-label'>{lbl}</td><td class='qap-calc'>"
    f"<span class='qap-frac'><span class='qap-num'>{cnt}</span><span class='qap-den'>{total_apf}</span></span>"
    f"&times; 100% = {fmt_id(pct) + ' %' if has_apf else '0,00 %'}</td></tr>"
    for lbl, cnt, pct in rows_apf
)
st.markdown(
    f"<table class='qap-table'><tr><th colspan='2' class='qap-header'>Perhitungan A-P-F</th></tr>"
    f"{body_apf}"
    f"<tr><td colspan='2' class='qap-header'>Klasifikasi: {klas_apf}</td></tr></table>",
    unsafe_allow_html=True,
)
