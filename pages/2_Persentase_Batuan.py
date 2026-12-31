import io
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Persentase Batuan — Streckeisen", page_icon="🪨", layout="wide")
st.title("🪨 Persentase Batuan — Klasifikasi Litologi")
st.caption("Kelompokkan klasifikasi per litologi lewat tab; di dalam Batuan Beku tersedia QAPF, A-P-F, dan Michel-Lévy.")

BASE_DIR = Path(__file__).resolve().parent.parent
REF_IMAGE_PATH = BASE_DIR / "assets" / "wentworth_3d.jpg"

SQRT3_2 = np.sqrt(3.0) / 2.0

IGNEOUS_MODES = [
    "Streckeisen (1979) (Q-A-P)",
    "Streckeisen (1979) (A-P-F)",
    "Michel-Lévy — Plagioklas (%An)",
]

QAP_FIELD_OPTIONS = [
    "Tidak ada (Default)",
    "Otomatis (dari input Q, A, P)",
    "K-feldspar rhyolite",
    "Syeno-rhyolite",
    "Monzo-rhyolite",
    "Dacite",
    "K-Feldspar quartz trachyte",
    "Quartz trachyte",
    "Quartz latite",
    "Basalt/Andesite",
    "K-Feldspar trachyte",
    "Trachyte",
    "Latite",
]

APF_FIELD_OPTIONS = [
    "Tidak ada (Default)",
    "Otomatis (dari input A, P, F)",
    "foid-bearing alkali trachyte",
    "foid-bearing trachyte",
    "foid-bearing latite",
    "foid-bearing andesite/basalt",
    "phonolite",
    "tephritic phonolite",
    "phonolitic tephrite",
    "tephrite, basanite",
    "phonolitic foidite",
    "tephritic foidite",
    "foidite",
]

ML_AN_PTS = np.array(
    [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 98, 100],
    dtype=float,
)
ML_EXT_PTS = np.array(
    [
        20.0, 16.0, 12.0, 6.0, 0.0, 6.5, 12.5, 17.5, 21.5, 25.0, 28.0,
        31.0, 34.0, 37.0, 39.5, 42.5, 45.0, 48.0, 51.5, 56.5, 63.0, 70.0,
    ],
    dtype=float,
)
PLAG_SERIES = [
    (0, 10, "Albite"),
    (10, 30, "Oligoclase"),
    (30, 50, "Andesine"),
    (50, 70, "Labradorite"),
    (70, 90, "Bytownite"),
    (90, 100, "Anorthite"),
]
PLAG_ROCK_MAP = {
    "Albite": "Granit, Riolit, Sienit, Trakit, Pegmatit",
    "Oligoclase": "Granit, Granodiorit, Riolit, Dasit",
    "Andesine": "Diorit, Andesit, Dasit, Monzonit",
    "Labradorite": "Gabro, Basal, Diabas, Andesit Basaltik, Anortosit",
    "Bytownite": "Gabro olivin, Norit, Basal primitif, Anortosit",
    "Anorthite": "Troktolit, Gabro sangat basa, Meteorit akondrit",
}
ROCK_ALIASES = {
    "quartzolite": "granit",
    "quartz-rich granitoid": "granit",
    "k-feldspar rhyolite": "riolit",
    "syeno-rhyolite": "riolit",
    "monzo-rhyolite": "riolit",
    "dacite": "dasit",
    "k-feldspar quartz trachyte": "trakit",
    "quartz trachyte": "trakit",
    "quartz latite": "andesit",
    "k-feldspar trachyte": "trakit",
    "trachyte": "trakit",
    "latite": "monzonit",
    "basalt/andesite": "andesit",
    "foid-bearing alkali trachyte": "trakit",
    "foid-bearing trachyte": "trakit",
    "foid-bearing latite": "andesit",
    "foid-bearing andesite/basalt": "andesit",
    "phonolite": "trakit",
    "tephritic phonolite": "andesit",
    "phonolitic tephrite": "basal",
    "tephrite, basanite": "basal",
    "phonolitic foidite": "gabro",
    "tephritic foidite": "gabro",
    "foidite": "gabro",
}
STRECKEISEN_PLAG_PICK = {
    "Basalt/Andesite": {
        "Albite": "Riolit",
        "Oligoclase": "Dasit",
        "Andesine": "Andesit",
        "Labradorite": "Basal",
        "Bytownite": "Basal primitif",
        "Anorthite": "Gabro sangat basa",
    },
    "foid-bearing andesite/basalt": {
        "Albite": "Trakit",
        "Oligoclase": "Dasit",
        "Andesine": "Andesit",
        "Labradorite": "Basal",
        "Bytownite": "Basal primitif",
        "Anorthite": "Gabro sangat basa",
    },
    "Quartz latite": {
        "Oligoclase": "Dasit",
        "Andesine": "Dasit",
    },
    "Monzo-rhyolite": {
        "Albite": "Riolit",
        "Oligoclase": "Riolit",
    },
    "Syeno-rhyolite": {
        "Albite": "Riolit",
        "Oligoclase": "Riolit",
    },
}

WENTWORTH_DATA = [
    ("Bongkah (Boulder)", "> 256 mm", "< -8", "Konglomerat / Breksi"),
    ("Berangkal (Cobble)", "64 – 256 mm", "-6 s.d. -8", "Konglomerat / Breksi"),
    ("Kerakal (Pebble)", "4 – 64 mm", "-2 s.d. -6", "Konglomerat / Breksi"),
    ("Kerikil (Granule)", "2 – 4 mm", "-1 s.d. -2", "Konglomerat / Breksi"),
    ("Pasir Sangat Kasar (Very Coarse Sand)", "1 – 2 mm", "0 s.d. -1", "Batupasir sangat kasar"),
    ("Pasir Kasar (Coarse Sand)", "0,5 – 1 mm (1/2 – 1 mm)", "1 s.d. 0", "Batupasir kasar"),
    ("Pasir Sedang (Medium Sand)", "0,25 – 0,5 mm (1/4 – 1/2 mm)", "2 s.d. 1", "Batupasir sedang"),
    ("Pasir Halus (Fine Sand)", "0,125 – 0,25 mm (1/8 – 1/4 mm)", "3 s.d. 2", "Batupasir halus"),
    ("Pasir Sangat Halus (Very Fine Sand)", "0,0625 – 0,125 mm (1/16 – 1/8 mm)", "4 s.d. 3", "Batupasir sangat halus"),
    ("Lanau (Silt)", "0,004 – 0,0625 mm (1/256 – 1/16 mm)", "8 s.d. 4", "Batulanau (Siltstone)"),
    ("Lempung (Clay)", "< 0,004 mm (< 1/256 mm)", "> 8", "Batulempung (Claystone)"),
]

def render_reference_image(upload_key: str):
    if REF_IMAGE_PATH.exists():
        st.image(
            str(REF_IMAGE_PATH),
            caption="Klasifikasi Batupasir berdasarkan Persen Matriks (< 0,03 mm) dan Q-F-R",
            use_container_width=True,
        )
        return

    st.warning(f"File `{REF_IMAGE_PATH.name}` belum ditemukan di folder `assets/`.")
    uploaded = st.file_uploader(
        "Unggah gambar referensi sementara",
        type=["jpg", "jpeg", "png"],
        key=upload_key,
    )
    if uploaded is not None:
        st.image(uploaded, caption="Diagram Referensi", use_container_width=True)


def fmt_id(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}".replace(".", ",")


def qap_to_xy(q_pct: float, a_pct: float, p_pct: float):
    total = q_pct + a_pct + p_pct
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    qn = q_pct / total
    pn = p_pct / total
    return pn + 0.5 * qn, SQRT3_2 * qn


def apf_to_xy(a_pct: float, p_pct: float, f_pct: float, flip_vertical: bool = False):
    total = a_pct + p_pct + f_pct
    if total <= 0:
        y0 = -SQRT3_2 / 3.0
        return 0.5, (-SQRT3_2 - y0) if flip_vertical else y0
    fn = f_pct / total
    pn = p_pct / total
    x = pn + 0.5 * fn
    y = -SQRT3_2 * fn
    if flip_vertical:
        y = -SQRT3_2 - y
    return x, y


def fisher_to_xy(ash_pct: float, lapilli_pct: float, block_pct: float):
    total = ash_pct + lapilli_pct + block_pct
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    an = ash_pct / total
    bn = block_pct / total
    x = an + 0.5 * bn
    y = SQRT3_2 * bn
    return x, y


def schmid_to_xy(vitric_pct: float, lithic_pct: float, crystal_pct: float):
    total = vitric_pct + lithic_pct + crystal_pct
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    vn = vitric_pct / total
    cn = crystal_pct / total
    x = cn + 0.5 * vn
    y = SQRT3_2 * vn
    return x, y


def sed_to_xy(q_pct: float, f_pct: float, r_pct: float):
    total = q_pct + f_pct + r_pct
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    qn = q_pct / total
    rn = r_pct / total
    x = rn + 0.5 * qn
    y = SQRT3_2 * qn
    return x, y


def _ratio_line_x(r: float, q_frac: float) -> float:
    t = q_frac / 0.60
    return (1.0 - t) * r + t * (0.3 + 0.4 * r)


def _apf_edge_x(f_frac: float, side: str) -> float:
    return 0.5 * f_frac if side == "left" else 1.0 - 0.5 * f_frac


def _apf_line_x(r: float, f_frac: float) -> float:
    xl = _apf_edge_x(f_frac, "left")
    xr = _apf_edge_x(f_frac, "right")
    return xl + r * (xr - xl)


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
            return "phonolitic tephrite"
        return "tephrite, basanite"
    if p_ratio < 10:
        return "foid-bearing alkali trachyte"
    if p_ratio < 35:
        return "foid-bearing trachyte"
    if p_ratio < 65:
        return "foid-bearing latite"
    return "foid-bearing andesite/basalt"


def classify_plagioclase(an_pct: float) -> str:
    if an_pct < 10:
        return "Albite"
    if an_pct < 30:
        return "Oligoclase"
    if an_pct < 50:
        return "Andesine"
    if an_pct < 70:
        return "Labradorite"
    if an_pct < 90:
        return "Bytownite"
    return "Anorthite"


def classify_fisher_1984(ash_pct: float, lapilli_pct: float, block_pct: float) -> str:
    total = ash_pct + lapilli_pct + block_pct
    if total <= 0:
        return "Belum ada data (0)"
    bn = (block_pct / total) * 100.0
    an = (ash_pct / total) * 100.0
    ln = (lapilli_pct / total) * 100.0

    if bn >= 70.0:
        return "Agglomerate (Pyroclastic Breccia)"
    if bn >= 30.0:
        return "Tuff Breccia"
    denom = an + ln
    lap_ratio = (ln / denom * 100.0) if denom > 0 else 50.0
    if lap_ratio >= 70.0:
        return "Lapilli-Stone"
    if lap_ratio <= 30.0:
        return "Tuff"
    return "Lapilli Tuff"


def classify_schmid_1981(vitric_pct: float, lithic_pct: float, crystal_pct: float) -> str:
    total = vitric_pct + lithic_pct + crystal_pct
    if total <= 0:
        return "Belum ada data (0)"
    vn = (vitric_pct / total) * 100.0
    ln = (lithic_pct / total) * 100.0
    cn = (crystal_pct / total) * 100.0

    if vn >= 50.0:
        return "Tuf Vitrik"
    if ln >= 50.0:
        return "Tuf Lithik"
    if cn >= 50.0:
        return "Tuf Kristal"
    return "Tuf Campuran"


def classify_arenite(q_pct: float, f_pct: float, r_pct: float) -> str:
    total = q_pct + f_pct + r_pct
    if total <= 0:
        return "Belum ada data (0)"
    qn = (q_pct / total) * 100.0
    fn = (f_pct / total) * 100.0
    rn = (r_pct / total) * 100.0
    if qn >= 95.0:
        return "Quartz Arenite"
    if qn >= 75.0:
        return "Sub-Arkose" if fn >= rn else "Sub-lithic Arenite"
    return "Arkosic Arenite" if fn >= rn else "Lithic Arenite"


def classify_wacke(q_pct: float, f_pct: float, r_pct: float) -> str:
    total = q_pct + f_pct + r_pct
    if total <= 0:
        return "Belum ada data (0)"
    qn = (q_pct / total) * 100.0
    fn = (f_pct / total) * 100.0
    rn = (r_pct / total) * 100.0
    if qn >= 95.0:
        return "Quartz Wacke"
    return "Feldspathic Greywacke" if fn >= rn else "Lithic Greywacke"


def ext_to_an_candidates(ext_angle: float) -> list[float]:
    results = []
    if 0.0 <= ext_angle <= 20.0:
        an_left = float(np.interp(ext_angle, ML_EXT_PTS[:5][::-1], ML_AN_PTS[:5][::-1]))
        results.append(an_left)
    if 0.0 <= ext_angle <= 70.0:
        an_right = float(np.interp(ext_angle, ML_EXT_PTS[4:], ML_AN_PTS[4:]))
        if not results or abs(an_right - results[0]) > 0.5:
            results.append(an_right)
    return results


def draw_streckeisen_volcanic(
    ax,
    selected_field: str = "Tidak ada (Default)",
    show_guides: bool = True,
    q_val=None,
    a_val=None,
    p_val=None,
):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=1.8, zorder=3)

    qap_polygons = {
        "K-feldspar rhyolite": (
            [0.5 * 0.20, _ratio_line_x(0.10, 0.20), _ratio_line_x(0.10, 0.60), 0.5 * 0.60],
            [SQRT3_2 * 0.20, SQRT3_2 * 0.20, SQRT3_2 * 0.60, SQRT3_2 * 0.60],
        ),
        "Syeno-rhyolite": (
            [_ratio_line_x(0.10, 0.20), _ratio_line_x(0.35, 0.20), _ratio_line_x(0.35, 0.60), _ratio_line_x(0.10, 0.60)],
            [SQRT3_2 * 0.20, SQRT3_2 * 0.20, SQRT3_2 * 0.60, SQRT3_2 * 0.60],
        ),
        "Monzo-rhyolite": (
            [_ratio_line_x(0.35, 0.20), _ratio_line_x(0.65, 0.20), _ratio_line_x(0.65, 0.60), _ratio_line_x(0.35, 0.60)],
            [SQRT3_2 * 0.20, SQRT3_2 * 0.20, SQRT3_2 * 0.60, SQRT3_2 * 0.60],
        ),
        "Dacite": (
            [_ratio_line_x(0.65, 0.20), 1.0 - 0.5 * 0.20, 1.0 - 0.5 * 0.60, _ratio_line_x(0.65, 0.60)],
            [SQRT3_2 * 0.20, SQRT3_2 * 0.20, SQRT3_2 * 0.60, SQRT3_2 * 0.60],
        ),
        "K-Feldspar quartz trachyte": (
            [0.5 * 0.05, _ratio_line_x(0.10, 0.05), _ratio_line_x(0.10, 0.20), 0.5 * 0.20],
            [SQRT3_2 * 0.05, SQRT3_2 * 0.05, SQRT3_2 * 0.20, SQRT3_2 * 0.20],
        ),
        "Quartz trachyte": (
            [_ratio_line_x(0.10, 0.05), _ratio_line_x(0.35, 0.05), _ratio_line_x(0.35, 0.20), _ratio_line_x(0.10, 0.20)],
            [SQRT3_2 * 0.05, SQRT3_2 * 0.05, SQRT3_2 * 0.20, SQRT3_2 * 0.20],
        ),
        "Quartz latite": (
            [_ratio_line_x(0.35, 0.05), _ratio_line_x(0.65, 0.05), _ratio_line_x(0.65, 0.20), _ratio_line_x(0.35, 0.20)],
            [SQRT3_2 * 0.05, SQRT3_2 * 0.05, SQRT3_2 * 0.20, SQRT3_2 * 0.20],
        ),
        "Basalt/Andesite": (
            [_ratio_line_x(0.65, 0.0), 1.0, 1.0 - 0.5 * 0.20, _ratio_line_x(0.65, 0.20)],
            [0.0, 0.0, SQRT3_2 * 0.20, SQRT3_2 * 0.20],
        ),
        "K-Feldspar trachyte": (
            [0.0, 0.10, _ratio_line_x(0.10, 0.05), 0.5 * 0.05],
            [0.0, 0.0, SQRT3_2 * 0.05, SQRT3_2 * 0.05],
        ),
        "Trachyte": (
            [0.10, 0.35, _ratio_line_x(0.35, 0.05), _ratio_line_x(0.10, 0.05)],
            [0.0, 0.0, SQRT3_2 * 0.05, SQRT3_2 * 0.05],
        ),
        "Latite": (
            [0.35, 0.65, _ratio_line_x(0.65, 0.05), _ratio_line_x(0.35, 0.05)],
            [0.0, 0.0, SQRT3_2 * 0.05, SQRT3_2 * 0.05],
        ),
    }
    if selected_field in qap_polygons:
        px_poly, py_poly = qap_polygons[selected_field]
        ax.fill(px_poly, py_poly, color="#4cc9f0", alpha=0.50, zorder=1)

    for q_frac, lw in [(0.90, 1.3), (0.60, 1.5), (0.20, 1.4)]:
        ax.plot(
            [0.5 * q_frac, 1.0 - 0.5 * q_frac],
            [SQRT3_2 * q_frac, SQRT3_2 * q_frac],
            color="black",
            linewidth=lw,
            zorder=2,
        )

    for r in [0.10, 0.35, 0.65]:
        ax.plot([r, 0.3 + 0.4 * r], [0.0, 0.6 * SQRT3_2], color="black", linewidth=1.3, zorder=2)

    q5 = 0.05
    ax.plot([0.5 * q5, _ratio_line_x(0.65, q5)], [SQRT3_2 * q5, SQRT3_2 * q5], color="black", linewidth=1.2, zorder=2)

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


def draw_apf_lower(
    ax,
    selected_field: str,
    show_guides: bool = True,
    a_val=None,
    p_val=None,
    f_val=None,
    flip_vertical: bool = False,
):
    def fy(y: float) -> float:
        return (-SQRT3_2 - y) if flip_vertical else y

    def fpoly(xs, ys):
        return xs, [fy(v) for v in ys]

    ax.plot([0.0, 1.0, 0.5, 0.0], [fy(0.0), fy(0.0), fy(-SQRT3_2), fy(0.0)], color="black", linewidth=1.8, zorder=3)

    for f_frac, lw in [(0.10, 1.3), (0.60, 1.4), (0.90, 1.3)]:
        y_line = fy(-SQRT3_2 * f_frac)
        ax.plot([_apf_edge_x(f_frac, "left"), _apf_edge_x(f_frac, "right")], [y_line, y_line], color="black", linewidth=lw, zorder=2)

    for r in [0.10, 0.35, 0.65]:
        ax.plot([r, _apf_line_x(r, 0.10)], [fy(0.0), fy(-SQRT3_2 * 0.10)], color="black", linewidth=1.2, zorder=2)

    ax.plot([_apf_line_x(0.10, 0.10), _apf_line_x(0.10, 0.60)], [fy(-SQRT3_2 * 0.10), fy(-SQRT3_2 * 0.60)], color="black", linewidth=1.3, zorder=2)
    ax.plot([_apf_line_x(0.90, 0.10), _apf_line_x(0.90, 0.60)], [fy(-SQRT3_2 * 0.10), fy(-SQRT3_2 * 0.60)], color="black", linewidth=1.3, zorder=2)
    ax.plot([0.50, 0.50], [fy(-SQRT3_2 * 0.10), fy(-SQRT3_2 * 0.90)], color="black", linewidth=1.3, zorder=2)

    polygons = {
        "foid-bearing alkali trachyte": ([0.0, 0.10, _apf_line_x(0.10, 0.10), _apf_edge_x(0.10, "left")], [0.0, 0.0, -SQRT3_2 * 0.10, -SQRT3_2 * 0.10]),
        "foid-bearing trachyte": ([0.10, 0.35, _apf_line_x(0.35, 0.10), _apf_line_x(0.10, 0.10)], [0.0, 0.0, -SQRT3_2 * 0.10, -SQRT3_2 * 0.10]),
        "foid-bearing latite": ([0.35, 0.65, _apf_line_x(0.65, 0.10), _apf_line_x(0.35, 0.10)], [0.0, 0.0, -SQRT3_2 * 0.10, -SQRT3_2 * 0.10]),
        "foid-bearing andesite/basalt": ([0.65, 1.0, _apf_edge_x(0.10, "right"), _apf_line_x(0.65, 0.10)], [0.0, 0.0, -SQRT3_2 * 0.10, -SQRT3_2 * 0.10]),
        "phonolite": ([_apf_edge_x(0.10, "left"), _apf_line_x(0.10, 0.10), _apf_line_x(0.10, 0.60), _apf_edge_x(0.60, "left")], [-SQRT3_2 * 0.10, -SQRT3_2 * 0.10, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60]),
        "tephritic phonolite": ([_apf_line_x(0.10, 0.10), 0.50, 0.50, _apf_line_x(0.10, 0.60)], [-SQRT3_2 * 0.10, -SQRT3_2 * 0.10, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60]),
        "phonolitic tephrite": ([0.50, _apf_line_x(0.90, 0.10), _apf_line_x(0.90, 0.60), 0.50], [-SQRT3_2 * 0.10, -SQRT3_2 * 0.10, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60]),
        "tephrite, basanite": ([_apf_line_x(0.90, 0.10), _apf_edge_x(0.10, "right"), _apf_edge_x(0.60, "right"), _apf_line_x(0.90, 0.60)], [-SQRT3_2 * 0.10, -SQRT3_2 * 0.10, -SQRT3_2 * 0.60, -SQRT3_2 * 0.60]),
        "phonolitic foidite": ([_apf_edge_x(0.60, "left"), 0.50, 0.50, _apf_edge_x(0.90, "left")], [-SQRT3_2 * 0.60, -SQRT3_2 * 0.60, -SQRT3_2 * 0.90, -SQRT3_2 * 0.90]),
        "tephritic foidite": ([0.50, _apf_edge_x(0.60, "right"), _apf_edge_x(0.90, "right"), 0.50], [-SQRT3_2 * 0.60, -SQRT3_2 * 0.60, -SQRT3_2 * 0.90, -SQRT3_2 * 0.90]),
        "foidite": ([_apf_edge_x(0.90, "left"), _apf_edge_x(0.90, "right"), 0.50], [-SQRT3_2 * 0.90, -SQRT3_2 * 0.90, -SQRT3_2]),
    }
    if selected_field in polygons:
        px_poly, py_poly = polygons[selected_field]
        px_f, py_f = fpoly(px_poly, py_poly)
        ax.fill(px_f, py_f, color="#4cc9f0", alpha=0.50, zorder=1)

    tick_dir = -1.0 if flip_vertical else 1.0
    va_base = "top" if flip_vertical else "bottom"

    for t in range(0, 110, 10):
        f = t / 100.0
        xl, yl = _apf_edge_x(f, "left"), fy(-SQRT3_2 * f)
        ax.plot([xl, xl - 0.010], [yl, yl], color="black", linewidth=1.0, zorder=3)
        ax.text(xl - 0.018, yl, f"{t}", fontsize=8.5, fontweight="bold", ha="right", va="center")

        xr, yr = _apf_edge_x(f, "right"), fy(-SQRT3_2 * f)
        ax.plot([xr, xr + 0.010], [yr, yr], color="black", linewidth=1.0, zorder=3)
        ax.text(xr + 0.018, yr, f"{t}", fontsize=8.5, fontweight="bold", ha="left", va="center")

        xb = f
        ax.plot([xb, xb], [fy(0.0), fy(0.0) + 0.012 * tick_dir], color="black", linewidth=1.0, zorder=3)
        ax.text(xb, fy(0.0) + 0.022 * tick_dir, f"{100 - t}", fontsize=8.5, fontweight="bold", ha="center", va=va_base)

    ax.text(-0.04, fy(0.075), "alkali\nfeldspar", fontsize=10.5, fontweight="bold", ha="right", va="center", linespacing=1.05)
    ax.text(1.04, fy(0.075), "plagioclase", fontsize=10.5, fontweight="bold", ha="left", va="center")
    ax.text(0.50, fy(-SQRT3_2) - 0.036 * tick_dir, "foid minerals", fontsize=10.5, fontweight="bold", ha="center", va="bottom" if flip_vertical else "top")

    ax.text(0.078, fy(-SQRT3_2 * 0.050), "foid-bearing\nalkali\ntrachyte", fontsize=3.8, fontweight="bold", ha="center", va="center", linespacing=0.9, zorder=5)
    ax.text(0.225, fy(-SQRT3_2 * 0.048), "foid-bearing\ntrachyte", fontsize=7.4, ha="center", va="center", linespacing=1.05)
    ax.text(0.500, fy(-SQRT3_2 * 0.048), "foid-bearing\nlatite", fontsize=7.4, ha="center", va="center", linespacing=1.05)
    ax.text(0.835, fy(-SQRT3_2 * 0.048), "foid-bearing\nandesite/basalt", fontsize=6.6, ha="center", va="center", linespacing=1.05)

    rot_l = 60 if flip_vertical else -60
    rot_r = -60 if flip_vertical else 60
    ax.text(0.205, fy(-SQRT3_2 * 0.35), "phonolite", fontsize=8.6, ha="center", va="center", rotation=rot_l)
    ax.text(0.375, fy(-SQRT3_2 * 0.30), "tephritic\nphonolite", fontsize=9.0, ha="center", va="center")
    ax.text(0.640, fy(-SQRT3_2 * 0.30), "phonolitic\ntephrite", fontsize=9.0, ha="center", va="center")
    ax.text(0.815, fy(-SQRT3_2 * 0.32), "tephrite, basanite", fontsize=8.4, ha="center", va="center", rotation=rot_r)

    ax.text(0.415, fy(-SQRT3_2 * 0.72), "phonolitic\nfoidite", fontsize=8.2, ha="center", va="center")
    ax.text(0.585, fy(-SQRT3_2 * 0.72), "tephritic\nfoidite", fontsize=8.2, ha="center", va="center")
    ax.text(0.50, fy(-SQRT3_2 * 0.935), "foidite", fontsize=7.6, ha="center", va="center")

    if show_guides and a_val is not None and p_val is not None and f_val is not None:
        total = a_val + p_val + f_val
        if total > 0:
            an, pn, fn = a_val / total, p_val / total, f_val / total
            ax.plot([0.5 * fn, 1.0 - 0.5 * fn], [fy(-SQRT3_2 * fn), fy(-SQRT3_2 * fn)], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 + 0.5 * pn, pn], [fy(-SQRT3_2 * (1.0 - pn)), fy(0.0)], color="#b22222", linewidth=1.6, zorder=4)
            ax.plot([0.5 * (1.0 - an), 1.0 - an], [fy(-SQRT3_2 * (1.0 - an)), fy(0.0)], color="#b22222", linewidth=1.6, zorder=4)

    ax.set_xlim(-0.28, 1.26)
    ax.set_ylim(-SQRT3_2 - 0.14, 0.14)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_michel_levy(ax, ext_angle: float | None = None, branch: str = "Kanan (≥20% An)"):
    for x in range(0, 101, 2):
        ax.axvline(x, color="#444444", linewidth=0.55, zorder=1)
    for y in range(0, 71, 2):
        ax.axhline(y, color="#444444", linewidth=0.55, zorder=1)

    for x in range(10, 100, 10):
        ax.axvline(x, color="#c62828", linewidth=1.45, zorder=2)
    for y in range(10, 70, 10):
        ax.axhline(y, color="#c62828", linewidth=1.45, zorder=2)

    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("black")
        spine.set_linewidth(1.5)

    ax.plot(ML_AN_PTS, ML_EXT_PTS, color="black", linewidth=2.0, zorder=4)

    ax.set_xlim(0, 100)
    ax.set_ylim(0, 70)
    ax.set_xticks([0, 10, 30, 50, 70, 90, 100])
    ax.set_xticklabels(["0", "10", "30", "50", "70", "90", "An 100"], fontsize=8.5, fontweight="bold")
    ax.set_yticks([10, 20, 30, 40, 50, 60])
    ax.set_yticklabels(["10", "20", "30", "40", "50", "60"], fontsize=8.5, fontweight="bold")
    ax.tick_params(axis="both", length=0, pad=3)

    y_top_box = -3.8
    y_bot_box = -10.5
    for x0, x1, label in PLAG_SERIES:
        ax.plot([x0, x0], [y_top_box, y_bot_box], color="black", linewidth=1.0, clip_on=False)
        ax.text((x0 + x1) / 2.0, (y_top_box + y_bot_box) / 2.0, label, fontsize=8.2, ha="center", va="center", clip_on=False)
    ax.plot([100, 100], [y_top_box, y_bot_box], color="black", linewidth=1.0, clip_on=False)
    ax.plot([0, 100], [y_bot_box, y_bot_box], color="black", linewidth=1.0, clip_on=False)

    if ext_angle is not None:
        cands = ext_to_an_candidates(ext_angle)
        if cands:
            an_plot = cands[0] if (len(cands) == 2 and branch.startswith("Kiri")) else cands[-1] if len(cands) == 2 else cands[0]
            ax.plot([0, an_plot], [ext_angle, ext_angle], color="#00b4d8", linewidth=2.0, linestyle="--", zorder=5)
            ax.plot([an_plot, an_plot], [0, ext_angle], color="#00b4d8", linewidth=2.0, linestyle="--", zorder=5)
            ax.scatter([an_plot], [ext_angle], s=90, color="#00e676", edgecolors="black", linewidth=1.0, zorder=6)
            ax.text(
                an_plot,
                ext_angle + 2.0,
                f"An {an_plot:.1f}% ({classify_plagioclase(an_plot)})",
                fontsize=8.0,
                fontweight="bold",
                ha="center",
                va="bottom",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="black", alpha=0.85),
                zorder=7,
            )

    ax.set_ylabel("Sudut Pemadaman Maksimum (°)", fontsize=9.5, fontweight="bold")


def draw_fisher_1984(ax, show_guides: bool = True, ash_val=None, lap_val=None, blk_val=None):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=2.0, zorder=3)

    for b_frac in [0.30, 0.70]:
        xl = 0.5 * b_frac
        xr = 1.0 - 0.5 * b_frac
        y_line = SQRT3_2 * b_frac
        ax.plot([xl, xr], [y_line, y_line], color="black", linewidth=1.6, zorder=2)

    ax.plot([0.30, 0.30 * 0.70 + 0.5 * 0.30], [0.0, SQRT3_2 * 0.30], color="black", linewidth=1.6, zorder=2)
    ax.plot([0.70, 0.70 * 0.70 + 0.5 * 0.30], [0.0, SQRT3_2 * 0.30], color="black", linewidth=1.6, zorder=2)

    ax.text(0.5 * 0.30 - 0.025, SQRT3_2 * 0.30, "30", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(0.5 * 0.70 - 0.025, SQRT3_2 * 0.70, "70", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(1.0 - 0.5 * 0.30 + 0.025, SQRT3_2 * 0.30, "30", fontsize=10, fontweight="bold", ha="left", va="center")
    ax.text(1.0 - 0.5 * 0.70 + 0.025, SQRT3_2 * 0.70, "70", fontsize=10, fontweight="bold", ha="left", va="center")
    ax.text(0.30, -0.025, "70", fontsize=10, fontweight="bold", ha="center", va="top")
    ax.text(0.70, -0.025, "30", fontsize=10, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 + 0.035, "Blocks And Bombs\n> 64 mm", fontsize=11.5, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.04, -0.055, "Lapilli 2 - 64 mm", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.04, -0.055, "Ash < 2 mm", fontsize=11, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 * 0.80, "Agglomerate\n(Pyroclastic\nBreccia)", fontsize=8.8, fontweight="bold", ha="center", va="center", linespacing=1.05)
    ax.text(0.50, SQRT3_2 * 0.50, "Tuff Breccia", fontsize=10.5, fontweight="bold", ha="center", va="center")
    ax.text(0.19, SQRT3_2 * 0.13, "Lapilli-\nStone", fontsize=9.2, fontweight="bold", ha="center", va="center", linespacing=1.05)
    ax.text(0.50, SQRT3_2 * 0.15, "Lapilli Tuff", fontsize=10.0, fontweight="bold", ha="center", va="center")
    ax.text(0.81, SQRT3_2 * 0.13, "Tuff", fontsize=9.8, fontweight="bold", ha="center", va="center")

    if show_guides and ash_val is not None and lap_val is not None and blk_val is not None:
        total = ash_val + lap_val + blk_val
        if total > 0:
            an, ln, bn = ash_val / total, lap_val / total, blk_val / total
            ax.plot([0.5 * bn, 1.0 - 0.5 * bn], [SQRT3_2 * bn, SQRT3_2 * bn], color="#b22222", linewidth=1.5, zorder=4)
            ax.plot([0.5 + 0.5 * an, an], [SQRT3_2 * (1.0 - an), 0.0], color="#b22222", linewidth=1.5, zorder=4)
            ax.plot([0.5 * (1.0 - ln), 1.0 - ln], [SQRT3_2 * (1.0 - ln), 0.0], color="#b22222", linewidth=1.5, zorder=4)

    ax.set_xlim(-0.18, 1.18)
    ax.set_ylim(-0.12, SQRT3_2 + 0.14)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_schmid_1981(ax, show_guides: bool = True, v_val=None, l_val=None, c_val=None):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=2.0, zorder=3)

    cx, cy = 0.5, SQRT3_2 / 3.0
    mid_left = (0.25, 0.5 * SQRT3_2)
    mid_right = (0.75, 0.5 * SQRT3_2)
    mid_bottom = (0.5, 0.0)

    ax.plot([cx, mid_left[0]], [cy, mid_left[1]], color="black", linewidth=1.6, zorder=2)
    ax.plot([cx, mid_right[0]], [cy, mid_right[1]], color="black", linewidth=1.6, zorder=2)
    ax.plot([cx, mid_bottom[0]], [cy, mid_bottom[1]], color="black", linewidth=1.6, zorder=2)

    ax.text(mid_left[0] - 0.03, mid_left[1], "50", fontsize=10.5, fontweight="bold", ha="right", va="center")
    ax.text(mid_right[0] + 0.03, mid_right[1], "50", fontsize=10.5, fontweight="bold", ha="left", va="center")
    ax.text(mid_bottom[0], mid_bottom[1] - 0.025, "50", fontsize=10.5, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 + 0.035, "Pumis, Fragmen Gelas", fontsize=11.5, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.02, -0.055, "Fragmen Batuan", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.02, -0.055, "Fragmen Kristal", fontsize=11, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 * 0.62, "Tuf Vitrik", fontsize=10.5, fontweight="bold", ha="center", va="center")
    ax.text(0.27, SQRT3_2 * 0.22, "Tuf Lithik", fontsize=10.5, fontweight="bold", ha="center", va="center")
    ax.text(0.73, SQRT3_2 * 0.22, "Tuf Kristal", fontsize=10.5, fontweight="bold", ha="center", va="center")

    if show_guides and v_val is not None and l_val is not None and c_val is not None:
        total = v_val + l_val + c_val
        if total > 0:
            vn, ln, cn = v_val / total, l_val / total, c_val / total
            ax.plot([0.5 * vn, 1.0 - 0.5 * vn], [SQRT3_2 * vn, SQRT3_2 * vn], color="#b22222", linewidth=1.5, zorder=4)
            ax.plot([0.5 + 0.5 * cn, cn], [SQRT3_2 * (1.0 - cn), 0.0], color="#b22222", linewidth=1.5, zorder=4)
            ax.plot([0.5 * (1.0 - ln), 1.0 - ln], [SQRT3_2 * (1.0 - ln), 0.0], color="#b22222", linewidth=1.5, zorder=4)

    ax.set_xlim(-0.20, 1.20)
    ax.set_ylim(-0.12, SQRT3_2 + 0.14)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_arenite_triangle(ax, show_guides: bool = True, q_val=None, f_val=None, r_val=None):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=2.0, zorder=3)

    ax.plot([0.5, 0.5], [0.0, SQRT3_2 * 0.90], color="black", linewidth=1.6, zorder=2)

    for q_frac, lw in [(0.95, 1.4), (0.75, 1.6)]:
        y_side = SQRT3_2 * q_frac
        xl = 0.5 * q_frac
        xr = 1.0 - 0.5 * q_frac
        y_mid = SQRT3_2 * (2.0 * q_frac - 1.0)
        ax.plot([xl, 0.5], [y_side, y_mid], color="black", linewidth=lw, zorder=2)
        ax.plot([xr, 0.5], [y_side, y_mid], color="black", linewidth=lw, zorder=2)

    ax.text(0.5 * 0.95 - 0.02, SQRT3_2 * 0.95, "5", fontsize=9.5, fontweight="bold", ha="right", va="center")
    ax.text(1.0 - 0.5 * 0.95 + 0.02, SQRT3_2 * 0.95, "5", fontsize=9.5, fontweight="bold", ha="left", va="center")
    ax.text(0.5 * 0.75 - 0.025, SQRT3_2 * 0.75, "25", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(1.0 - 0.5 * 0.75 + 0.025, SQRT3_2 * 0.75, "25", fontsize=10, fontweight="bold", ha="left", va="center")
    ax.text(0.5, -0.025, "50", fontsize=10, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 + 0.03, "Quartz", fontsize=11.5, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.02, -0.045, "Feldspar", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.02, -0.045, "Rock Fragments", fontsize=11, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 * 0.87, "Quartz\nArenite", fontsize=7.0, fontweight="bold", ha="center", va="center", linespacing=0.95)
    ax.text(0.425, SQRT3_2 * 0.74, "Sub-\nArkose", fontsize=8.0, fontweight="bold", ha="center", va="center", linespacing=1.0)
    ax.text(0.575, SQRT3_2 * 0.74, "Sub-lithic\nArenite", fontsize=7.6, fontweight="bold", ha="center", va="center", linespacing=1.0)
    ax.text(0.28, SQRT3_2 * 0.19, "Arkosic Arenite", fontsize=9.5, fontweight="bold", ha="center", va="center")
    ax.text(0.72, SQRT3_2 * 0.19, "Lithic Arenite", fontsize=9.5, fontweight="bold", ha="center", va="center")
    ax.text(0.24, SQRT3_2 * 0.45, "Arkose", fontsize=9.5, fontweight="bold", ha="center", va="center", rotation=60)

    if show_guides and q_val is not None and f_val is not None and r_val is not None:
        total = q_val + f_val + r_val
        if total > 0:
            qn, fn, rn = q_val / total, f_val / total, r_val / total
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [SQRT3_2 * qn, SQRT3_2 * qn], color="#00e600", linewidth=1.8, zorder=4)
            ax.plot([0.5 + 0.5 * rn, rn], [SQRT3_2 * (1.0 - rn), 0.0], color="#00e600", linewidth=1.8, zorder=4)
            ax.plot([0.5 * (1.0 - fn), 1.0 - fn], [SQRT3_2 * (1.0 - fn), 0.0], color="#00e600", linewidth=1.8, zorder=4)

    ax.set_xlim(-0.16, 1.16)
    ax.set_ylim(-0.11, SQRT3_2 + 0.12)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_wacke_triangle(ax, show_guides: bool = True, q_val=None, f_val=None, r_val=None):
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=2.0, zorder=3)

    q_frac = 0.95
    ax.plot([0.5 * q_frac, 0.5], [SQRT3_2 * q_frac, SQRT3_2 * (2.0 * q_frac - 1.0)], color="black", linewidth=1.4, zorder=2)
    ax.plot([1.0 - 0.5 * q_frac, 0.5], [SQRT3_2 * q_frac, SQRT3_2 * (2.0 * q_frac - 1.0)], color="black", linewidth=1.4, zorder=2)
    ax.plot([0.5, 0.5], [0.0, SQRT3_2 * 0.90], color="black", linewidth=1.6, zorder=2)

    ax.text(0.5 * 0.95 - 0.02, SQRT3_2 * 0.95, "5", fontsize=9.5, fontweight="bold", ha="right", va="center")
    ax.text(1.0 - 0.5 * 0.95 + 0.02, SQRT3_2 * 0.95, "5", fontsize=9.5, fontweight="bold", ha="left", va="center")
    ax.text(0.5, -0.025, "50", fontsize=10, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 + 0.03, "Quartz", fontsize=11.5, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.02, -0.045, "Feldspar", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.02, -0.045, "Rock Fragments", fontsize=11, fontweight="bold", ha="center", va="top")

    ax.text(0.50, SQRT3_2 * 0.87, "Quartz\nWacke", fontsize=7.5, fontweight="bold", ha="center", va="center", linespacing=0.95)
    ax.text(0.28, SQRT3_2 * 0.24, "Feldspathic\nGreywacke", fontsize=9.5, fontweight="bold", ha="center", va="center")
    ax.text(0.72, SQRT3_2 * 0.24, "Lithic\nGreywacke", fontsize=9.5, fontweight="bold", ha="center", va="center")

    if show_guides and q_val is not None and f_val is not None and r_val is not None:
        total = q_val + f_val + r_val
        if total > 0:
            qn, fn, rn = q_val / total, f_val / total, r_val / total
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [SQRT3_2 * qn, SQRT3_2 * qn], color="#00e600", linewidth=1.8, zorder=4)
            ax.plot([0.5 + 0.5 * rn, rn], [SQRT3_2 * (1.0 - rn), 0.0], color="#00e600", linewidth=1.8, zorder=4)
            ax.plot([0.5 * (1.0 - fn), 1.0 - fn], [SQRT3_2 * (1.0 - fn), 0.0], color="#00e600", linewidth=1.8, zorder=4)

    ax.set_xlim(-0.16, 1.16)
    ax.set_ylim(-0.11, SQRT3_2 + 0.12)
    ax.set_aspect("equal")
    ax.axis("off")


def render_calc_table(title: str, rows: list[tuple[str, int, float]], total_cnt: int, has_data: bool, footer_text: str):
    body_rows = "".join(
        f"<tr><td class='qap-label'>{lbl}</td><td class='qap-calc'>"
        f"<span class='qap-frac'><span class='qap-num'>{cnt}</span><span class='qap-den'>{total_cnt}</span></span>"
        f"&times; 100% = {fmt_id(pct) + ' %' if has_data else '0,00 %'}</td></tr>"
        for lbl, cnt, pct in rows
    )
    st.markdown(
        f"<table class='qap-table'><tr><th colspan='2' class='qap-header'>{title}</th></tr>"
        f"{body_rows}"
        f"<tr><td colspan='2' class='qap-header'>{footer_text}</td></tr></table>",
        unsafe_allow_html=True,
    )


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

sample_label = st.text_input("Label Sampel (dipakai bersama antar tab)", value="", key="rock_sample_label")

tab_beku, tab_sedimen, tab_piro = st.tabs(["Batuan Beku", "Batuan Sedimen", "Batuan Piroklastik"])

with tab_beku:
    with st.container(border=True):
        st.subheader("Pilih Diagram Batuan Beku")
        diagram_mode = st.radio(
            "Diagram yang ditampilkan",
            options=IGNEOUS_MODES,
            horizontal=True,
            key="rock_diagram_mode_select",
        )

    if diagram_mode == IGNEOUS_MODES[0]:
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
                qap_field_override = st.selectbox("Highlight Bidang QAPF", options=QAP_FIELD_OPTIONS, key="rock_qap_field_select")

            o1, o2, o3 = st.columns([1, 1, 1.2])
            with o1:
                show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_show_guides")
            with o2:
                point_color = st.color_picker("Warna Titik Plot", value="#00ff00", key="rock_point_color")
            with o3:
                klas_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_klas_custom")

        total_qap = q_cnt + a_cnt + p_cnt
        has_qap = total_qap > 0
        q_pct = (q_cnt / total_qap * 100.0) if has_qap else 0.0
        a_pct = (a_cnt / total_qap * 100.0) if has_qap else 0.0
        p_pct = (p_cnt / total_qap * 100.0) if has_qap else 0.0
        klas_hasil = klas_custom.strip() or (classify_streckeisen_volcanic(q_pct, a_pct, p_pct) if has_qap else "Belum ada data (0)")
        if has_qap:
            st.session_state["ig_qapf"] = klas_hasil
            st.session_state["ig_streckeisen_source"] = "QAPF (segitiga atas)"
            st.session_state["ig_streckeisen_rock"] = klas_hasil

        if qap_field_override == "Tidak ada (Default)":
            active_qap_field = "Tidak ada (Default)"
        elif qap_field_override == "Otomatis (dari input Q, A, P)":
            active_qap_field = classify_streckeisen_volcanic(q_pct, a_pct, p_pct) if has_qap else "Tidak ada (Default)"
        else:
            active_qap_field = qap_field_override

        render_calc_table(
            "Perhitungan QAP",
            [("Kuarsa (Q)", q_cnt, q_pct), ("Alkali Feldspar (A)", a_cnt, a_pct), ("Plagioklas (P)", p_cnt, p_pct)],
            total_qap,
            has_qap,
            f"Klasifikasi QAPF: {klas_hasil}",
        )

        with st.container(border=True):
            col_plot, col_meta = st.columns([1.4, 0.8])
            with col_plot:
                fig, ax = plt.subplots(figsize=(7.5, 7.2), facecolor="white")
                draw_streckeisen_volcanic(
                    ax,
                    selected_field=active_qap_field,
                    show_guides=show_guides and has_qap,
                    q_val=q_pct if has_qap else None,
                    a_val=a_pct if has_qap else None,
                    p_val=p_pct if has_qap else None,
                )
                if has_qap:
                    px, py = qap_to_xy(q_pct, a_pct, p_pct)
                    ax.scatter([px], [py], s=260, color=point_color, edgecolors="none", zorder=6)
                    if sample_label.strip():
                        ax.text(px, py + 0.032, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

                plt.tight_layout()
                st.pyplot(fig)

                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")
                suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "plot"
                st.download_button("Unduh Diagram Streckeisen (PNG)", data=buf.getvalue(), file_name=f"streckeisen_{suffix}.png", mime="image/png", key="rock_streckeisen_png")
                plt.close(fig)

            with col_meta:
                st.subheader("Rekap Data QAP")
                summary_df = pd.DataFrame(
                    {"Komponen": ["Kuarsa (Q)", "Alkali Feldspar (A)", "Plagioklas (P)"], "Cacahan": [q_cnt, a_cnt, p_cnt], "Persentase (%)": [round(q_pct, 2), round(a_pct, 2), round(p_pct, 2)]}
                )
                st.dataframe(summary_df, use_container_width=True, key="rock_streckeisen_table")
                st.metric("Total Cacahan QAP", f"{total_qap}")

    elif diagram_mode == IGNEOUS_MODES[1]:
        with st.container(border=True):
            st.subheader("Input Jumlah Titik / Cacahan (A, P, F)")
            c1, c2, c3, c4 = st.columns([1, 1, 1, 1.3])
            with c1:
                a_cnt = st.number_input("Alkali Feldspar (A)", min_value=0, value=0, step=1, key="rock_apf_a_cnt")
            with c2:
                p_cnt = st.number_input("Plagioklas (P)", min_value=0, value=0, step=1, key="rock_apf_p_cnt")
            with c3:
                f_cnt = st.number_input("Feldspatoid (F)", min_value=0, value=0, step=1, key="rock_apf_f_cnt")
            with c4:
                field_override = st.selectbox("Highlight Bidang A-P-F", options=APF_FIELD_OPTIONS, key="rock_apf_field_select")

            o1, o2, o3, o4 = st.columns([1, 1, 1, 1.2])
            with o1:
                show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_apf_show_guides")
            with o2:
                flip_apf = st.checkbox("Balik posisi segitiga (runcing di atas)", value=False, key="rock_apf_flip_vertical")
            with o3:
                point_color = st.color_picker("Warna Titik Plot", value="#00ff00", key="rock_apf_point_color")
            with o4:
                klas_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="rock_apf_klas_custom")

        total_apf = a_cnt + p_cnt + f_cnt
        has_apf = total_apf > 0
        a_pct = (a_cnt / total_apf * 100.0) if has_apf else 0.0
        p_pct = (p_cnt / total_apf * 100.0) if has_apf else 0.0
        f_pct = (f_cnt / total_apf * 100.0) if has_apf else 0.0

        if field_override == "Tidak ada (Default)":
            active_field = "Tidak ada (Default)"
        elif field_override == "Otomatis (dari input A, P, F)":
            active_field = classify_apf_field(a_cnt, p_cnt, f_cnt) if has_apf else "Tidak ada (Default)"
        else:
            active_field = field_override

        klas_apf = klas_custom.strip() or (
            classify_apf_field(a_cnt, p_cnt, f_cnt) if has_apf else (active_field if active_field != "Tidak ada (Default)" else "Belum ada data (0)")
        )
        if has_apf:
            st.session_state["ig_apf"] = klas_apf
            st.session_state["ig_streckeisen_source"] = "A-P-F (segitiga bawah)"
            st.session_state["ig_streckeisen_rock"] = klas_apf

        render_calc_table(
            "Perhitungan A-P-F",
            [("Alkali Feldspar (A)", a_cnt, a_pct), ("Plagioklas (P)", p_cnt, p_pct), ("Feldspatoid (F)", f_cnt, f_pct)],
            total_apf,
            has_apf,
            f"Klasifikasi A-P-F: {klas_apf}",
        )

        with st.container(border=True):
            col_plot, col_meta = st.columns([1.4, 0.8])
            with col_plot:
                fig_low, ax_low = plt.subplots(figsize=(7.8, 7.0), facecolor="white")
                draw_apf_lower(
                    ax_low,
                    selected_field=active_field,
                    show_guides=show_guides and has_apf,
                    a_val=a_pct if has_apf else None,
                    p_val=p_pct if has_apf else None,
                    f_val=f_pct if has_apf else None,
                    flip_vertical=flip_apf,
                )
                if has_apf:
                    fx, fy = apf_to_xy(a_pct, p_pct, f_pct, flip_vertical=flip_apf)
                    ax_low.scatter([fx], [fy], s=240, color=point_color, edgecolors="none", zorder=6)
                    if sample_label.strip():
                        dy = 0.032 if flip_apf else -0.032
                        va_lbl = "bottom" if flip_apf else "top"
                        ax_low.text(fx, fy + dy, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va=va_lbl, zorder=7)

                plt.tight_layout()
                st.pyplot(fig_low)

                buf_low = io.BytesIO()
                fig_low.savefig(buf_low, format="png", dpi=300, bbox_inches="tight", facecolor="white")
                suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "plot"
                st.download_button("Unduh Segitiga A-P-F (PNG)", data=buf_low.getvalue(), file_name=f"apf_{suffix}.png", mime="image/png", key="rock_apf_lower_png")
                plt.close(fig_low)

            with col_meta:
                st.subheader("Rekap Data A-P-F")
                df_apf = pd.DataFrame(
                    {"Komponen": ["Alkali Feldspar (A)", "Plagioklas (P)", "Feldspatoid (F)"], "Cacahan": [a_cnt, p_cnt, f_cnt], "Persentase (%)": [round(a_pct, 2), round(p_pct, 2), round(f_pct, 2)]}
                )
                st.dataframe(df_apf, use_container_width=True, key="rock_apf_lower_table")
                st.metric("Total Cacahan A-P-F", f"{total_apf}")

    else:
        with st.container(border=True):
            st.subheader("Input Michel-Lévy (Kembaran Albite)")
            m1, m2 = st.columns([1, 1.4])
            with m1:
                ext_angle = st.number_input("Sudut Pemadaman Maksimum (°)", min_value=0.0, max_value=70.0, value=24.0, step=0.5, key="ml_ext_angle")
            with m2:
                ml_branch = st.radio(
                    "Jika sudut 0°–20° (dua kemungkinan kurva):",
                    ["Kanan (≥20% An)", "Kiri (<20% An)"],
                    horizontal=True,
                    key="ml_branch",
                )

        cands = ext_to_an_candidates(ext_angle)
        an_res = cands[0] if (len(cands) == 2 and ml_branch.startswith("Kiri")) else cands[-1] if len(cands) == 2 else cands[0]
        plag_name = classify_plagioclase(an_res)
        st.session_state["ig_an"] = f"An {an_res:.1f}% ({plag_name})"

        with st.container(border=True):
            col_plot, col_meta = st.columns([1.5, 0.7])
            with col_plot:
                fig_ml, ax_ml = plt.subplots(figsize=(9.5, 5.8), facecolor="white")
                draw_michel_levy(ax_ml, ext_angle=ext_angle, branch=ml_branch)
                plt.subplots_adjust(bottom=0.16)
                st.pyplot(fig_ml)

                buf_ml = io.BytesIO()
                fig_ml.savefig(buf_ml, format="png", dpi=300, bbox_inches="tight", facecolor="white")
                suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "michel_levy"
                st.download_button("Unduh Kurva Michel-Lévy (PNG)", data=buf_ml.getvalue(), file_name=f"michel_levy_{suffix}.png", mime="image/png", key="rock_ml_png")
                plt.close(fig_ml)

            with col_meta:
                st.subheader("Hasil Plagioklas")
                st.metric("Sudut Pemadaman", f"{ext_angle:.1f}°")
                st.metric("Estimasi Anorthite", f"{an_res:.1f}%")
                st.metric("Seri Plagioklas", plag_name)

        batuan_plag_list = [
            item.strip()
            for item in PLAG_ROCK_MAP.get(plag_name, "").split(",")
            if item.strip()
        ]
        batuan_plag_str = ", ".join(batuan_plag_list) if batuan_plag_list else "-"

        nama_st = st.session_state.get("ig_streckeisen_rock")
        kesimpulan_batuan = batuan_plag_str

        if nama_st and nama_st != "Belum ada data (0)":
            explicit_pick = STRECKEISEN_PLAG_PICK.get(nama_st, {}).get(plag_name)
            if explicit_pick:
                kesimpulan_batuan = explicit_pick
            else:
                st_lower = nama_st.lower().strip()
                mapped_st = ROCK_ALIASES.get(st_lower, st_lower)
                matched = [
                    b for b in batuan_plag_list
                    if b.lower() in mapped_st or mapped_st in b.lower()
                ]
                if matched:
                    kesimpulan_batuan = matched[0]

        sudut_teks = f"{ext_angle:g}"
        kalimat_ml = (
            f"Setelah melakukan analisa dengan diagram Michel Levy, ditemukan sudut pemadaman "
            f"mineral plagioklas yaitu {sudut_teks} derajat, sehingga masuk ke dalam jenis plagioklas "
            f"{plag_name}. Maka dapat disimpulkan batuan merupakan {kesimpulan_batuan}."
        )
        st.info(kalimat_ml)

    with st.container(border=True):
        st.caption(f"Ringkasan Penamaan Sampel — **{sample_label.strip() or 'Tanpa Label'}**")
        r1, r2, r3 = st.columns(3)
        r1.metric("QAPF (Q-A-P)", st.session_state.get("ig_qapf", "—"))
        r2.metric("A-P-F", st.session_state.get("ig_apf", "—"))
        r3.metric("Michel-Lévy (%An)", st.session_state.get("ig_an", "—"))

with tab_sedimen:
    sed_page = st.radio(
        "Halaman Sedimen",
        options=[
            "Skala Wentworth (1922)",
            "Arenite (Matriks < 15%)",
            "Wacke (Matriks 15–75%)",
        ],
        horizontal=True,
        key="sed_page_select",
    )

    if sed_page == "Skala Wentworth (1922)":
        with st.container(border=True):
            st.subheader("Tabel Diagram Skala Wentworth (1922)")
            df_wentworth = pd.DataFrame(
                WENTWORTH_DATA,
                columns=["Nama Besar Butir", "Ukuran (mm)", "Skala Phi (φ)", "Nama Batuan Sedimen"],
            )
            st.dataframe(df_wentworth, use_container_width=True, hide_index=True, key="sed_wentworth_table")

    else:
        is_wacke = sed_page == "Wacke (Matriks 15–75%)"
        prefix = "wacke" if is_wacke else "arenite"

        with st.container(border=True):
            st.subheader("Diagram Klasifikasi Batupasir (Arenites – Wackes – Mudstones)")
            render_reference_image(upload_key=f"sed_{prefix}_ref_upload")

        with st.container(border=True):
            st.subheader(f"Input Persentase / Cacahan — {sed_page}")
            sd1, sd2, sd3 = st.columns(3)
            with sd1:
                sq_cnt = st.number_input("Quartz (Q)", min_value=0, value=0, step=1, key=f"sed_{prefix}_q_cnt")
            with sd2:
                sf_cnt = st.number_input("Feldspar (F)", min_value=0, value=0, step=1, key=f"sed_{prefix}_f_cnt")
            with sd3:
                sr_cnt = st.number_input("Rock Fragments (R)", min_value=0, value=0, step=1, key=f"sed_{prefix}_r_cnt")

            sdo1, sdo2, sdo3 = st.columns([1, 1, 1.2])
            with sdo1:
                show_sed_guides = st.checkbox("Tampilkan garis proyeksi hijau", value=True, key=f"sed_{prefix}_show_guides")
            with sdo2:
                sed_point_color = st.color_picker("Warna Titik Plot", value="#ff0000", key=f"sed_{prefix}_point_color")
            with sdo3:
                sed_custom = st.text_input("Override Klasifikasi (opsional)", value="", key=f"sed_{prefix}_klas_custom")

        total_sed = sq_cnt + sf_cnt + sr_cnt
        has_sed = total_sed > 0
        sq_pct = (sq_cnt / total_sed * 100.0) if has_sed else 0.0
        sf_pct = (sf_cnt / total_sed * 100.0) if has_sed else 0.0
        sr_pct = (sr_cnt / total_sed * 100.0) if has_sed else 0.0

        classifier_sed = classify_wacke if is_wacke else classify_arenite
        klas_sed = sed_custom.strip() or (classifier_sed(sq_pct, sf_pct, sr_pct) if has_sed else "Belum ada data (0)")

        render_calc_table(
            f"Perhitungan {sed_page}",
            [
                ("Quartz (Q)", sq_cnt, sq_pct),
                ("Feldspar (F)", sf_cnt, sf_pct),
                ("Rock Fragments (R)", sr_cnt, sr_pct),
            ],
            total_sed,
            has_sed,
            f"Klasifikasi Sedimen: {klas_sed}",
        )

        with st.container(border=True):
            col_plot, col_meta = st.columns([1.4, 0.8])
            with col_plot:
                fig_sed, ax_sed = plt.subplots(figsize=(7.6, 7.0), facecolor="white")
                drawer_sed = draw_wacke_triangle if is_wacke else draw_arenite_triangle
                drawer_sed(
                    ax_sed,
                    show_guides=show_sed_guides and has_sed,
                    q_val=sq_pct if has_sed else None,
                    f_val=sf_pct if has_sed else None,
                    r_val=sr_pct if has_sed else None,
                )
                if has_sed:
                    px, py = sed_to_xy(sq_pct, sf_pct, sr_pct)
                    ax_sed.scatter([px], [py], s=240, color=sed_point_color, edgecolors="black", linewidth=0.8, zorder=6)
                    if sample_label.strip():
                        ax_sed.text(px, py + 0.032, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

                plt.tight_layout()
                st.pyplot(fig_sed)

                buf_sed = io.BytesIO()
                fig_sed.savefig(buf_sed, format="png", dpi=300, bbox_inches="tight", facecolor="white")
                suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else prefix
                st.download_button(
                    f"Unduh Diagram {sed_page} (PNG)",
                    data=buf_sed.getvalue(),
                    file_name=f"sedimen_{prefix}_{suffix}.png",
                    mime="image/png",
                    key=f"sed_{prefix}_png",
                )
                plt.close(fig_sed)

            with col_meta:
                st.subheader(f"Rekap Data {prefix.capitalize()}")
                df_sed = pd.DataFrame(
                    {
                        "Komponen": ["Quartz (Q)", "Feldspar (F)", "Rock Fragments (R)"],
                        "Cacahan": [sq_cnt, sf_cnt, sr_cnt],
                        "Persentase (%)": [round(sq_pct, 2), round(sf_pct, 2), round(sr_pct, 2)],
                    }
                )
                st.dataframe(df_sed, use_container_width=True, key=f"sed_{prefix}_table")
                st.metric("Total Cacahan", f"{total_sed}")

with tab_piro:
    piro_page = st.radio(
        "Halaman Piroklastik",
        options=["Fisher & Schmincke (1984)", "Schmid (1981)"],
        horizontal=True,
        key="piro_page_select",
    )

    if piro_page == "Fisher & Schmincke (1984)":
        with st.container(border=True):
            st.subheader("Input Persentase / Cacahan — Fisher & Schmincke (1984)")
            p1, p2, p3 = st.columns(3)
            with p1:
                lap_cnt = st.number_input("Lapilli (2–64 mm)", min_value=0, value=0, step=1, key="piro_fisher_lap_cnt")
            with p2:
                ash_cnt = st.number_input("Ash (< 2 mm)", min_value=0, value=0, step=1, key="piro_fisher_ash_cnt")
            with p3:
                blk_cnt = st.number_input("Blocks & Bombs (> 64 mm)", min_value=0, value=0, step=1, key="piro_fisher_blk_cnt")

            po1, po2, po3 = st.columns([1, 1, 1.2])
            with po1:
                show_piro_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="piro_fisher_show_guides")
            with po2:
                piro_point_color = st.color_picker("Warna Titik Plot", value="#ff0000", key="piro_fisher_point_color")
            with po3:
                piro_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="piro_fisher_klas_custom")

        total_piro = ash_cnt + lap_cnt + blk_cnt
        has_piro = total_piro > 0
        ash_pct = (ash_cnt / total_piro * 100.0) if has_piro else 0.0
        lap_pct = (lap_cnt / total_piro * 100.0) if has_piro else 0.0
        blk_pct = (blk_cnt / total_piro * 100.0) if has_piro else 0.0
        klas_piro = piro_custom.strip() or (classify_fisher_1984(ash_pct, lap_pct, blk_pct) if has_piro else "Belum ada data (0)")

        render_calc_table(
            "Perhitungan Fisher & Schmincke (1984)",
            [
                ("Lapilli (2–64 mm)", lap_cnt, lap_pct),
                ("Ash (< 2 mm)", ash_cnt, ash_pct),
                ("Blocks & Bombs (> 64 mm)", blk_cnt, blk_pct),
            ],
            total_piro,
            has_piro,
            f"Klasifikasi Piroklastik: {klas_piro}",
        )

        with st.container(border=True):
            col_plot, col_meta = st.columns([1.4, 0.8])
            with col_plot:
                fig_piro, ax_piro = plt.subplots(figsize=(7.6, 7.0), facecolor="white")
                draw_fisher_1984(
                    ax_piro,
                    show_guides=show_piro_guides and has_piro,
                    ash_val=ash_pct if has_piro else None,
                    lap_val=lap_pct if has_piro else None,
                    blk_val=blk_pct if has_piro else None,
                )
                if has_piro:
                    px, py = fisher_to_xy(ash_pct, lap_pct, blk_pct)
                    ax_piro.scatter([px], [py], s=240, color=piro_point_color, edgecolors="black", linewidth=0.8, zorder=6)
                    if sample_label.strip():
                        ax_piro.text(px, py + 0.032, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

                plt.tight_layout()
                st.pyplot(fig_piro)

                buf_piro = io.BytesIO()
                fig_piro.savefig(buf_piro, format="png", dpi=300, bbox_inches="tight", facecolor="white")
                suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "fisher_1984"
                st.download_button(
                    "Unduh Diagram Fisher & Schmincke (PNG)",
                    data=buf_piro.getvalue(),
                    file_name=f"piroklastik_{suffix}.png",
                    mime="image/png",
                    key="rock_piro_fisher_png",
                )
                plt.close(fig_piro)

            with col_meta:
                st.subheader("Rekap Data Piroklastik")
                df_piro = pd.DataFrame(
                    {
                        "Fraksi": ["Lapilli (2–64 mm)", "Ash (< 2 mm)", "Blocks & Bombs (> 64 mm)"],
                        "Cacahan": [lap_cnt, ash_cnt, blk_cnt],
                        "Persentase (%)": [round(lap_pct, 2), round(ash_pct, 2), round(blk_pct, 2)],
                    }
                )
                st.dataframe(df_piro, use_container_width=True, key="rock_piro_fisher_table")
                st.metric("Total Cacahan", f"{total_piro}")

    else:
        with st.container(border=True):
            st.subheader("Input Persentase / Cacahan — Schmid (1981)")
            s1, s2, s3 = st.columns(3)
            with s1:
                lith_cnt = st.number_input("Fragmen Batuan", min_value=0, value=0, step=1, key="piro_schmid_lith_cnt")
            with s2:
                crys_cnt = st.number_input("Fragmen Kristal", min_value=0, value=0, step=1, key="piro_schmid_crys_cnt")
            with s3:
                vitr_cnt = st.number_input("Pumis, Fragmen Gelas", min_value=0, value=0, step=1, key="piro_schmid_vitr_cnt")

            so1, so2, so3 = st.columns([1, 1, 1.2])
            with so1:
                show_schmid_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="piro_schmid_show_guides")
            with so2:
                schmid_point_color = st.color_picker("Warna Titik Plot", value="#ff0000", key="piro_schmid_point_color")
            with so3:
                schmid_custom = st.text_input("Override Klasifikasi (opsional)", value="", key="piro_schmid_klas_custom")

        total_schmid = lith_cnt + crys_cnt + vitr_cnt
        has_schmid = total_schmid > 0
        lith_pct = (lith_cnt / total_schmid * 100.0) if has_schmid else 0.0
        crys_pct = (crys_cnt / total_schmid * 100.0) if has_schmid else 0.0
        vitr_pct = (vitr_cnt / total_schmid * 100.0) if has_schmid else 0.0
        klas_schmid = schmid_custom.strip() or (
            classify_schmid_1981(vitr_pct, lith_pct, crys_pct) if has_schmid else "Belum ada data (0)"
        )

        render_calc_table(
            "Perhitungan Schmid (1981)",
            [
                ("Fragmen Batuan", lith_cnt, lith_pct),
                ("Fragmen Kristal", crys_cnt, crys_pct),
                ("Pumis, Fragmen Gelas", vitr_cnt, vitr_pct),
            ],
            total_schmid,
            has_schmid,
            f"Klasifikasi Piroklastik: {klas_schmid}",
        )

        with st.container(border=True):
            col_plot, col_meta = st.columns([1.4, 0.8])
            with col_plot:
                fig_sch, ax_sch = plt.subplots(figsize=(7.6, 7.0), facecolor="white")
                draw_schmid_1981(
                    ax_sch,
                    show_guides=show_schmid_guides and has_schmid,
                    v_val=vitr_pct if has_schmid else None,
                    l_val=lith_pct if has_schmid else None,
                    c_val=crys_pct if has_schmid else None,
                )
                if has_schmid:
                    px, py = schmid_to_xy(vitr_pct, lith_pct, crys_pct)
                    ax_sch.scatter([px], [py], s=240, color=schmid_point_color, edgecolors="black", linewidth=0.8, zorder=6)
                    if sample_label.strip():
                        ax_sch.text(px, py + 0.032, sample_label.strip(), fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

                plt.tight_layout()
                st.pyplot(fig_sch)

                buf_sch = io.BytesIO()
                fig_sch.savefig(buf_sch, format="png", dpi=300, bbox_inches="tight", facecolor="white")
                suffix = sample_label.strip().replace(" ", "_") if sample_label.strip() else "schmid_1981"
                st.download_button(
                    "Unduh Diagram Schmid (PNG)",
                    data=buf_sch.getvalue(),
                    file_name=f"piroklastik_{suffix}.png",
                    mime="image/png",
                    key="rock_piro_schmid_png",
                )
                plt.close(fig_sch)

            with col_meta:
                st.subheader("Rekap Data Schmid")
                df_sch = pd.DataFrame(
                    {
                        "Komponen": ["Fragmen Batuan", "Fragmen Kristal", "Pumis, Fragmen Gelas"],
                        "Cacahan": [lith_cnt, crys_cnt, vitr_cnt],
                        "Persentase (%)": [round(lith_pct, 2), round(crys_pct, 2), round(vitr_pct, 2)],
                    }
                )
                st.dataframe(df_sch, use_container_width=True, key="rock_piro_schmid_table")
                st.metric("Total Cacahan", f"{total_schmid}")
