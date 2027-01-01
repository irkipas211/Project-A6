import io
import re
import textwrap
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path
import numpy as np
import pandas as pd
from PIL import Image
import streamlit as st

st.set_page_config(
    page_title="Litologi Log / Composite — Project A6",
    page_icon="🧱",
    layout="wide",
)

st.title("🧱 Litologi Log / Stratigrafi Komposit")
st.caption("Pilih mode tampilan di paling awal: Kolom Ringkas atau Litologi Log Full (SedLog).")

INCH_PER_CM = 1.0 / 2.54

PAPER_SIZES_CM = {
    "A0": (84.1, 118.9),
    "A1": (59.4, 84.1),
    "A2": (42.0, 59.4),
    "A3": (29.7, 42.0),
    "A4": (21.0, 29.7),
}

GRAIN_POSITIONS = [
    ("clay", 1.0),
    ("silt", 2.0),
    ("vf", 3.3),
    ("f", 4.0),
    ("m", 4.7),
    ("c", 5.4),
    ("vc", 6.1),
    ("gran", 7.5),
    ("pebb", 8.4),
    ("cobb", 9.3),
    ("boul", 10.2),
]

GRAIN_WIDTH_MAP = {name: pos for name, pos in GRAIN_POSITIONS}

GRAIN_NUMERIC_FALLBACK = {
    "clay": 0.5,
    "silt": 1.5,
    "vf": 2.5,
    "f": 3.5,
    "m": 4.5,
    "c": 5.5,
    "vc": 6.0,
    "gran": 6.3,
    "pebb": 6.6,
    "cobb": 6.8,
    "boul": 7.0,
}

GRAIN_SCALE_MODES = {
    "wentworth_cat": "Kategori Wentworth (MUD/SAND/GRAVEL)",
    "numeric_scale": "Ukuran Butir Numerik (0, 2, 4, 6 + Tick)",
}

GRAIN_STYLE_MODES = {
    "hatch_and_color": "Opsi 1: Simbol (hatch) & warna litologi sampai Grain",
    "hatch_only_white": "Opsi 2: Simbol (hatch) saja sampai Grain (tanpa warna)",
    "lith_only_white_grain": "Opsi 3: Warna & hatch di Lithology; Grain blok putih",
}

HATCH_OPTIONS = ["", "none", "andesit_plus", "..", "oo", "//", "\\\\", "xx", "--", "++", "..//"]

DEFAULT_LITH_STYLE = {
    "Batulempung": {"color": "#0f541b", "hatch": "--", "grain": "silt"},
    "Batulanau": {"color": "#6b9e4b", "hatch": "..", "grain": "silt"},
    "Batupasir Halus": {"color": "#dcd64a", "hatch": "..", "grain": "f"},
    "Batupasir Sedang": {"color": "#dcd64a", "hatch": "..", "grain": "m"},
    "Batupasir Kasar": {"color": "#dcd64a", "hatch": "oo", "grain": "c"},
    "Breksi / Konglomerat": {"color": "#b88b3a", "hatch": "xx", "grain": "pebb"},
    "Tuff": {"color": "#e8df9a", "hatch": "//", "grain": "vf"},
    "Andesit": {"color": "#6c757d", "hatch": "andesit_plus", "grain": "cobb"},
}

REQUIRED_COLUMNS = [
    "Bottom_m",
    "Top_m",
    "Litologi",
    "Grain",
    "Grain_Num",
    "Warna_Hex",
    "Hatch",
    "Struktur",
    "Callout_Simbol",
    "Station",
    "Notes",
    "Age",
    "Unit",
]

COMPACT_COLUMNS = ["Bottom_m", "Top_m", "Station", "Litologi", "Warna_Hex", "Hatch", "Notes"]

COLUMN_ALIASES = {
    "bottom_m": "Bottom_m",
    "bottom": "Bottom_m",
    "kedalaman_awal": "Bottom_m",
    "top_m": "Top_m",
    "top": "Top_m",
    "kedalaman_akhir": "Top_m",
    "litologi": "Litologi",
    "lithology": "Litologi",
    "grain": "Grain",
    "grain_num": "Grain_Num",
    "ukuran_butir": "Grain_Num",
    "warna_hex": "Warna_Hex",
    "color": "Warna_Hex",
    "hatch": "Hatch",
    "struktur": "Struktur",
    "structures": "Struktur",
    "callout_simbol": "Callout_Simbol",
    "callout": "Callout_Simbol",
    "station": "Station",
    "station_code": "Station",
    "notes": "Notes",
    "deskripsi": "Notes",
    "age": "Age",
    "umur": "Age",
    "unit": "Unit",
    "geological_unit": "Unit",
}

DEFAULT_COMPOSITE_ROWS = pd.DataFrame(
    [
        {"Bottom_m": 99.0, "Top_m": 100.0, "Litologi": "Batupasir Sedang", "Grain": "m", "Grain_Num": 4.5, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "S", "Station": "STS 29", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 100.0, "Top_m": 100.6, "Litologi": "Batulempung", "Grain": "silt", "Grain_Num": 1.5, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "F", "Station": "STS 29", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 100.6, "Top_m": 101.6, "Litologi": "Batupasir Sedang", "Grain": "m", "Grain_Num": 4.5, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "A", "Station": "STS 19-20", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 101.6, "Top_m": 102.8, "Litologi": "Batupasir Kasar", "Grain": "c", "Grain_Num": 6.0, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "B", "Station": "STS 19-20", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 102.8, "Top_m": 103.8, "Litologi": "Andesit", "Grain": "cobb", "Grain_Num": 6.8, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "", "Station": "STS 19-20", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 103.8, "Top_m": 104.5, "Litologi": "Batupasir Halus", "Grain": "f", "Grain_Num": 3.5, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "", "Station": "STS 23", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 104.5, "Top_m": 105.4, "Litologi": "Batupasir Sedang", "Grain": "m", "Grain_Num": 5.0, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "", "Station": "STS 23", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 105.4, "Top_m": 105.9, "Litologi": "Batupasir Halus", "Grain": "f", "Grain_Num": 3.0, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "", "Station": "STS 23", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
        {"Bottom_m": 105.9, "Top_m": 106.7, "Litologi": "Batupasir Sedang", "Grain": "m", "Grain_Num": 6.5, "Warna_Hex": "", "Hatch": "", "Struktur": "", "Callout_Simbol": "", "Station": "STS 23", "Notes": "", "Age": "Miosen Tengah", "Unit": "Formasi Komposit"},
    ]
)

_HEX6_RE = re.compile(r"^#?[0-9A-Fa-f]{6}$")


def _to_hex6(val: object, fallback: str = "#dcd64a") -> str:
    s = str(val or "").strip()
    if _HEX6_RE.match(s):
        return (s if s.startswith("#") else f"#{s}").upper()
    fb = str(fallback or "#dcd64a").strip()
    if _HEX6_RE.match(fb):
        return (fb if fb.startswith("#") else f"#{fb}").upper()
    return "#DCD64A"


def _callout_ink_color(hex_color: str) -> str:
    try:
        r, g, b = mcolors.to_rgb(hex_color)
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if lum > 0.62:
            factor = 0.48
            return mcolors.to_hex((r * factor, g * factor, b * factor))
        return hex_color
    except Exception:
        return "#222222"


def normalize_layers_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    rename_map = {}
    for col in out.columns:
        key = str(col).strip().lower().replace(" ", "_")
        if key in COLUMN_ALIASES:
            rename_map[col] = COLUMN_ALIASES[key]
    if rename_map:
        out = out.rename(columns=rename_map)

    for col in REQUIRED_COLUMNS:
        if col not in out.columns:
            if col in ("Bottom_m", "Top_m"):
                out[col] = 0.0
            elif col == "Grain_Num":
                out[col] = np.nan
            else:
                out[col] = ""

    out["Bottom_m"] = pd.to_numeric(out["Bottom_m"], errors="coerce").fillna(0.0)
    out["Top_m"] = pd.to_numeric(out["Top_m"], errors="coerce").fillna(0.0)
    out["Grain_Num"] = pd.to_numeric(out["Grain_Num"], errors="coerce")

    for col in (
        "Litologi",
        "Grain",
        "Warna_Hex",
        "Hatch",
        "Struktur",
        "Callout_Simbol",
        "Station",
        "Notes",
        "Age",
        "Unit",
    ):
        out[col] = out[col].fillna("").astype(str)

    out.loc[out["Litologi"].str.strip() == "", "Litologi"] = "Batupasir Sedang"
    out.loc[out["Grain"].str.strip() == "", "Grain"] = "m"

    missing_num = out["Grain_Num"].isna()
    if missing_num.any():
        out.loc[missing_num, "Grain_Num"] = (
            out.loc[missing_num, "Grain"]
            .str.strip()
            .str.lower()
            .map(GRAIN_NUMERIC_FALLBACK)
            .fillna(4.0)
        )
    return out[REQUIRED_COLUMNS]


def merge_compact_edits(base_df: pd.DataFrame, edited_compact_df: pd.DataFrame) -> pd.DataFrame:
    merged = base_df.reindex(range(len(edited_compact_df))).copy()
    for col in REQUIRED_COLUMNS:
        if col not in merged.columns:
            merged[col] = 0.0 if col in ("Bottom_m", "Top_m") else (np.nan if col == "Grain_Num" else "")
    for col in COMPACT_COLUMNS:
        if col in edited_compact_df.columns:
            merged[col] = edited_compact_df[col].values
    merged["Grain"] = merged["Grain"].replace("", np.nan).fillna("m")
    merged["Age"] = merged["Age"].replace("", np.nan).fillna("Miosen Tengah")
    merged["Unit"] = merged["Unit"].replace("", np.nan).fillna("Formasi Komposit")
    return normalize_layers_df(merged)


def get_paper_dims_cm(paper: str, orientation: str) -> tuple[float, float]:
    w_cm, h_cm = PAPER_SIZES_CM[paper]
    return (h_cm, w_cm) if orientation == "Landscape" else (w_cm, h_cm)


def calc_locked_log_heights_cm(total_m: float, ratio_n: int, track_hdr_cm: float) -> tuple[float, float]:
    plot_h_cm = max((max(total_m, 0.0) * 100.0) / max(ratio_n, 1), 0.5)
    body_h_cm = track_hdr_cm + plot_h_cm
    return plot_h_cm, body_h_cm


def group_contiguous_spans(df: pd.DataFrame, col: str) -> list[tuple[float, float, str]]:
    spans: list[tuple[float, float, str]] = []
    cur_val: str | None = None
    cur_y0: float | None = None
    cur_y1: float | None = None

    for _, r in df.iterrows():
        b_m = float(r.get("Bottom_m", 0.0) or 0.0)
        t_m = float(r.get("Top_m", b_m) or b_m)
        if t_m <= b_m:
            continue

        val = str(r.get(col, "") or "").strip()
        if not val:
            if cur_val is not None and cur_y0 is not None and cur_y1 is not None:
                spans.append((cur_y0, cur_y1, cur_val))
                cur_val = cur_y0 = cur_y1 = None
            continue

        if cur_val == val and cur_y1 is not None and abs(b_m - cur_y1) <= 1e-6:
            cur_y1 = t_m
        else:
            if cur_val is not None and cur_y0 is not None and cur_y1 is not None:
                spans.append((cur_y0, cur_y1, cur_val))
            cur_val = val
            cur_y0 = b_m
            cur_y1 = t_m

    if cur_val is not None and cur_y0 is not None and cur_y1 is not None:
        spans.append((cur_y0, cur_y1, cur_val))

    return spans


def _get_ax_data_per_inch(ax, x_span: float, y_span: float) -> tuple[float, float]:
    fig = ax.figure
    bbox = ax.get_position()
    fig_w_in, fig_h_in = fig.get_size_inches()
    ax_w_in = max(bbox.width * fig_w_in, 0.1)
    ax_h_in = max(bbox.height * fig_h_in, 0.1)
    return x_span / ax_w_in, y_span / ax_h_in


def _choose_plus_row_count(height_in: float) -> int:
    if height_in < 0.24:
        return 2
    if height_in < 0.48:
        return 3
    return 4


def _draw_plus_grid_overlay(
    ax,
    x0: float,
    x1: float,
    y_bot: float,
    y_top: float,
    x_xlim_span: float,
    y_ylim_span: float,
    cols_target: int = 4,
    edge_color: str = "#111111",
    zorder: float = 2.5,
):
    width = x1 - x0
    height = abs(y_top - y_bot)
    if width <= 0 or height <= 0:
        return

    y_lo = min(y_bot, y_top)
    data_per_in_x, data_per_in_y = _get_ax_data_per_inch(ax, x_xlim_span, y_ylim_span)
    height_in = height / max(data_per_in_y, 1e-6)

    n_rows = _choose_plus_row_count(height_in)
    dy = height / n_rows
    cell_h_in = dy / max(data_per_in_y, 1e-6)

    frac_w = width / max(x_xlim_span, 1e-6)
    n_cols = max(1, min(cols_target, int(np.ceil(frac_w * cols_target))))
    dx = width / n_cols
    cell_w_in = dx / max(data_per_in_x, 1e-6)

    cell_min_in = min(cell_h_in, cell_w_in)
    arm_in = np.clip(cell_min_in * 0.56, 0.018, 0.14)
    thick_in = arm_in * 0.36

    arm_x = arm_in * data_per_in_x
    arm_y = arm_in * data_per_in_y
    thick_x = thick_in * data_per_in_x
    thick_y = thick_in * data_per_in_y

    rows = [y_lo + (i + 0.5) * dy for i in range(n_rows)]
    cols = [x0 + (j + 0.5) * dx for j in range(n_cols)]

    verts = []
    codes = []
    for cy in rows:
        for cx in cols:
            h_rect = [
                (cx - arm_x * 0.5, cy - thick_y * 0.5),
                (cx + arm_x * 0.5, cy - thick_y * 0.5),
                (cx + arm_x * 0.5, cy + thick_y * 0.5),
                (cx - arm_x * 0.5, cy + thick_y * 0.5),
                (cx - arm_x * 0.5, cy - thick_y * 0.5),
            ]
            v_rect = [
                (cx - thick_x * 0.5, cy - arm_y * 0.5),
                (cx + thick_x * 0.5, cy - arm_y * 0.5),
                (cx + thick_x * 0.5, cy + arm_y * 0.5),
                (cx - thick_x * 0.5, cy + arm_y * 0.5),
                (cx - thick_x * 0.5, cy - arm_y * 0.5),
            ]
            for poly in (h_rect, v_rect):
                verts.extend(poly)
                codes.extend([Path.MOVETO] + [Path.LINETO] * 3 + [Path.CLOSEPOLY])

    if verts:
        patch = PathPatch(Path(verts, codes), facecolor=edge_color, edgecolor="none", zorder=zorder, clip_on=True)
        ax.add_patch(patch)


def _draw_callout_badge(
    ax,
    x_box: float,
    y_mid: float,
    symbol_code: str,
    y_min: float,
    y_max: float,
    box_w: float = 0.55,
    facecolor: str = "white",
    text_color: str = "black",
    custom_img: Image.Image | None = None,
):
    if not symbol_code and custom_img is None:
        return
    span = max(abs(y_max - y_min), 1e-6)
    box_h = min(span * 0.045, 1.35)
    y0 = y_mid - box_h * 0.5

    badge = FancyBboxPatch(
        (x_box, y0),
        box_w,
        box_h,
        boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor=facecolor,
        edgecolor="black",
        linewidth=1.1,
        zorder=7,
    )
    ax.add_patch(badge)

    cx = x_box + box_w * 0.5
    if custom_img is not None:
        img_box = OffsetImage(np.asarray(custom_img), zoom=0.14)
        ab = AnnotationBbox(img_box, (cx, y_mid), frameon=False, zorder=9)
        ax.add_artist(ab)
        return

    code_u = symbol_code.strip().upper()
    if code_u == "A":
        tri = Polygon(
            [
                (cx, y0 + box_h * 0.82),
                (x_box + box_w * 0.20, y0 + box_h * 0.20),
                (x_box + box_w * 0.80, y0 + box_h * 0.20),
            ],
            closed=True,
            facecolor=facecolor,
            edgecolor="black",
            linewidth=1.1,
            zorder=8,
        )
        ax.add_patch(tri)
        ax.text(cx, y0 + box_h * 0.36, "A", fontsize=6.5, fontweight="bold", color=text_color, ha="center", va="center", zorder=9)
    else:
        ax.text(cx, y_mid, symbol_code.strip(), fontsize=7.0, fontweight="bold", color=text_color, ha="center", va="center", zorder=8)


def draw_header_panel(ax_hdr, header_cfg: dict, paper: str, orientation: str, scale_text: str, total_m: float):
    ax_hdr.set_xlim(0, 100)
    ax_hdr.set_ylim(0, 10)
    ax_hdr.axis("off")
    ax_hdr.add_patch(Rectangle((0.0, 0.0), 100.0, 10.0, fill=True, facecolor="white", edgecolor="black", linewidth=1.6))
    ax_hdr.plot([0.0, 100.0], [6.4, 6.4], color="black", linewidth=1.2)
    ax_hdr.plot([72.0, 72.0], [0.0, 10.0], color="black", linewidth=1.1)

    ax_hdr.text(2.0, 8.15, header_cfg["judul"], fontsize=12.5, fontweight="bold", va="center")
    ax_hdr.text(
        2.0,
        3.25,
        f"Lokasi   : {header_cfg['lokasi']}\n"
        f"Koordinat: {header_cfg['koordinat']}\n"
        f"Catatan  : {header_cfg['catatan']}",
        fontsize=8.5,
        va="center",
        linespacing=1.35,
    )
    ax_hdr.text(
        73.8,
        5.0,
        f"Kertas   : {paper} ({orientation})\n"
        f"Skala    : {scale_text}\n"
        f"Total    : {total_m:.2f} m\n"
        f"Tanggal  : {header_cfg['tanggal']}\n"
        f"Penyusun : {header_cfg['penyusun']}",
        fontsize=8.2,
        va="center",
        linespacing=1.3,
    )


def draw_footer_panel(ax_ftr, footer_cfg: dict):
    ax_ftr.set_xlim(0, 100)
    ax_ftr.set_ylim(0, 10)
    ax_ftr.axis("off")
    ax_ftr.add_patch(Rectangle((0.0, 0.0), 100.0, 10.0, fill=True, facecolor="white", edgecolor="black", linewidth=1.4))

    mdpl_txt = footer_cfg.get("mdpl_bawah", "").strip()
    catatan_line = footer_cfg["catatan_footer"]
    if mdpl_txt:
        catatan_line = f"{catatan_line} | Elevasi dasar: {mdpl_txt} mdpl"

    ax_ftr.text(2.0, 6.5, f"Keterangan / Footer: {catatan_line}", fontsize=8.5, va="center")
    ax_ftr.text(2.0, 2.7, footer_cfg["kredit_footer"], fontsize=8.0, color="#444444", va="center")


def _build_compact_lines(r: pd.Series, idx: int, b_m: float, t_m: float, show_thickness: bool) -> list[str]:
    thick = t_m - b_m
    lith_name = str(r.get("Litologi", "Batupasir Sedang")).strip()
    st_code = str(r.get("Station", "") or "").strip() or f"ST-{idx + 1}"
    elev_txt = f"{t_m:.0f} mdpl" if float(t_m).is_integer() else f"{t_m:.2f} mdpl"
    lines = [f"{st_code} ({elev_txt})", f"Litologi {lith_name}"]
    if show_thickness:
        lines.append(f"ketebalan ± {thick:.2f} m")
    notes_txt = str(r.get("Notes", "") or "").strip()
    if notes_txt:
        lines.extend(textwrap.wrap(notes_txt, width=42))
    return lines


def render_compact_callout_log(
    df: pd.DataFrame,
    lith_style_map: dict,
    w_cm: float,
    h_cm: float,
    tick_step: float = 1.0,
    invert_y: bool = False,
    show_cross_gaps: bool = True,
    show_thickness: bool = True,
) -> plt.Figure:
    plt.rcParams["hatch.linewidth"] = 0.65

    rows = []
    for _, r in df.iterrows():
        b_m = float(r.get("Bottom_m", 0.0) or 0.0)
        t_m = float(r.get("Top_m", b_m) or b_m)
        if t_m <= b_m:
            continue
        rows.append((b_m, t_m, r))

    if not rows:
        fig, ax = plt.subplots(figsize=(w_cm * INCH_PER_CM, h_cm * INCH_PER_CM))
        ax.text(0.5, 0.5, "Tidak ada data lapisan valid", ha="center", va="center")
        ax.axis("off")
        return fig

    y_min = min(x[0] for x in rows)
    y_max = max(x[1] for x in rows)
    y_span = max(y_max - y_min, 1e-6)

    ordered = sorted(rows, key=lambda x: x[0], reverse=invert_y)

    fontsize = 8.0
    linespacing = 1.22
    fig_h_in = max(min(h_cm * INCH_PER_CM, 22.0), max(len(ordered) * 1.15, 8.5))
    fig_w_in = max(min(w_cm * INCH_PER_CM, 12.0), 8.6)
    ax_h_in = fig_h_in * 0.93

    # Perkiraan tinggi tiap blok deskripsi dalam satuan data (meter)
    line_h_data = (fontsize * linespacing / 72.0) * (y_span / max(ax_h_in, 1.0)) * 1.15
    block_heights = []
    built_lines = []
    for idx, (b_m, t_m, r) in enumerate(ordered):
        lines = _build_compact_lines(r, idx, b_m, t_m, show_thickness)
        built_lines.append(lines)
        block_heights.append(max(len(lines) * line_h_data, line_h_data * 2.2))

    raw_centers = [0.5 * (b_m + t_m) for b_m, t_m, _ in ordered]
    pad_data = line_h_data * 0.35

    label_y = list(raw_centers)
    # Forward pass: cegah tumpang tindih batas atas-bawah antar blok deskripsi
    for i in range(1, len(label_y)):
        req_gap = 0.5 * (block_heights[i - 1] + block_heights[i]) + pad_data
        if not invert_y:
            label_y[i] = max(label_y[i], label_y[i - 1] + req_gap)
        else:
            label_y[i] = min(label_y[i], label_y[i - 1] - req_gap)

    # Backward pass: tarik balik bila blok terakhir melewati batas kolom
    if not invert_y:
        max_end = y_max + 0.5 * block_heights[-1]
        if label_y[-1] + 0.5 * block_heights[-1] > max_end:
            label_y[-1] = max_end - 0.5 * block_heights[-1]
            for i in range(len(label_y) - 2, -1, -1):
                req_gap = 0.5 * (block_heights[i] + block_heights[i + 1]) + pad_data
                label_y[i] = min(label_y[i], label_y[i + 1] - req_gap)
    else:
        min_end = y_min - 0.5 * block_heights[-1]
        if label_y[-1] - 0.5 * block_heights[-1] < min_end:
            label_y[-1] = min_end + 0.5 * block_heights[-1]
            for i in range(len(label_y) - 2, -1, -1):
                req_gap = 0.5 * (block_heights[i] + block_heights[i + 1]) + pad_data
                label_y[i] = max(label_y[i], label_y[i + 1] + req_gap)

    desc_tops = [cy - 0.5 * h for cy, h in zip(label_y, block_heights)]
    desc_bots = [cy + 0.5 * h for cy, h in zip(label_y, block_heights)]

    y_lo_lim = min(y_min, min(desc_tops)) - y_span * 0.04
    y_hi_lim = max(y_max, max(desc_bots)) + y_span * 0.04

    fig, ax = plt.subplots(figsize=(fig_w_in, fig_h_in), facecolor="white")
    scale_x = 1.15
    col_x0 = 1.45
    col_w = 1.35
    col_x1 = col_x0 + col_w
    elbow_x = col_x1 + 0.42
    text_x = col_x1 + 0.72

    ax.set_xlim(0.0, 10.2)
    ax.set_ylim(y_lo_lim, y_hi_lim)
    if not invert_y:
        ax.invert_yaxis()

    # Kolom SCALE (m)
    ax.plot([scale_x, scale_x], [y_min, y_max], color="black", lw=1.4, zorder=4)
    ax.text(scale_x * 0.52, y_min - y_span * 0.02, "SCALE (m)", fontsize=7.8, fontweight="bold", ha="center", va="bottom")

    major_ticks = np.arange(np.floor(y_min), np.ceil(y_max) + tick_step * 0.5, tick_step)
    minor_step = max(tick_step * 0.5, 0.25)
    minor_ticks = np.arange(np.floor(y_min), np.ceil(y_max) + minor_step * 0.5, minor_step)

    for mt in minor_ticks:
        if y_min - 1e-6 <= mt <= y_max + 1e-6:
            ax.plot([scale_x - 0.14, scale_x], [mt, mt], color="black", lw=0.75, zorder=4)
    for t in major_ticks:
        if y_min - 1e-6 <= t <= y_max + 1e-6:
            ax.plot([scale_x - 0.26, scale_x], [t, t], color="black", lw=1.05, zorder=4)
            lbl = f"{int(t)}" if float(t).is_integer() else f"{t:.1f}"
            ax.text(scale_x - 0.32, t, lbl, fontsize=7.8, ha="right", va="center", zorder=5)

    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])

    prev_top_edge = None
    for idx, (b_m, t_m, r) in enumerate(ordered):
        thick = t_m - b_m
        lith_name = str(r.get("Litologi", "Batupasir Sedang"))
        style = lith_style_map.get(lith_name, DEFAULT_LITH_STYLE["Batupasir Sedang"])

        color = _to_hex6(r.get("Warna_Hex") or "", fallback=style["color"])
        ink_color = _callout_ink_color(color)
        hatch_raw = str(r.get("Hatch") or "").strip()
        hatch = style["hatch"] if hatch_raw == "" else ("" if hatch_raw.lower() == "none" else hatch_raw)
        use_custom_plus = hatch == "andesit_plus"
        mpl_hatch = "" if use_custom_plus else hatch

        if show_cross_gaps and prev_top_edge is not None:
            gap = abs(b_m - prev_top_edge) if invert_y else abs(prev_top_edge - b_m)
            if gap > 0.02:
                gy0, gy1 = min(prev_top_edge, b_m), max(prev_top_edge, b_m)
                ax.plot([col_x0, col_x1], [gy0, gy1], color="#666666", lw=0.9)
                ax.plot([col_x0, col_x1], [gy1, gy0], color="#666666", lw=0.9)

        ax.add_patch(
            Rectangle((col_x0, b_m), col_w, thick, facecolor=color, edgecolor="black", lw=0.9, hatch=mpl_hatch, zorder=2)
        )
        if use_custom_plus:
            _draw_plus_grid_overlay(
                ax,
                col_x0,
                col_x1,
                b_m,
                t_m,
                x_xlim_span=10.2,
                y_ylim_span=max(abs(y_hi_lim - y_lo_lim), 1e-6),
                cols_target=3,
                zorder=3,
            )

        # Garis penghubung dari batas atas & bawah litologi ke batas atas & bawah blok deskripsi
        d_top = desc_tops[idx]
        d_bot = desc_bots[idx]
        ax.plot([col_x1, elbow_x], [b_m, d_top], color=ink_color, lw=1.0, zorder=4)
        ax.plot([col_x1, elbow_x], [t_m, d_bot], color=ink_color, lw=1.0, zorder=4)
        ax.plot([elbow_x, elbow_x], [d_top, d_bot], color=ink_color, lw=1.15, zorder=4)
        ax.plot([elbow_x, text_x - 0.06], [d_top, d_top], color=ink_color, lw=0.85, zorder=4)
        ax.plot([elbow_x, text_x - 0.06], [d_bot, d_bot], color=ink_color, lw=0.85, zorder=4)

        ax.text(
            text_x,
            label_y[idx],
            "\n".join(built_lines[idx]),
            fontsize=fontsize,
            color=ink_color,
            va="center",
            ha="left",
            linespacing=linespacing,
            zorder=5,
        )

        prev_top_edge = b_m if not invert_y else t_m

    fig.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.03)
    return fig


def render_strat_body_into_bbox(
    fig,
    bbox,
    df: pd.DataFrame,
    lith_style_map: dict,
    y_min: float,
    y_max: float,
    track_hdr_cm: float,
    plot_h_cm: float,
    tick_step: float = 1.0,
    invert_y: bool = False,
    notes_wrap_width: int = 88,
    mdpl_bawah: str = "",
    grain_style_mode: str = "hatch_and_color",
    grain_scale_mode: str = "wentworth_cat",
    grain_max_num: float = 7.0,
    grain_major_step: float = 2.0,
    custom_struct_img: Image.Image | None = None,
):
    plt.rcParams["hatch.linewidth"] = 0.7

    sub_gs = GridSpec(
        2,
        8,
        figure=fig,
        height_ratios=[track_hdr_cm, plot_h_cm],
        width_ratios=[1.55, 1.35, 2.55, 0.95, 0.55, 4.35, 0.45, 0.55],
        hspace=0.0,
        wspace=0.0,
        left=bbox.x0,
        right=bbox.x1,
        bottom=bbox.y0,
        top=bbox.y1,
    )

    vert_titles = [
        (0, "SCALE (m)"),
        (1, "LITHOLOGY"),
        (3, "STRUCTURES / FOSSILS"),
        (4, "STATION CODE"),
        (6, "AGE"),
        (7, "GEOLOGICAL UNIT"),
    ]
    for col_idx, title in vert_titles:
        ax_t = fig.add_subplot(sub_gs[0, col_idx])
        ax_t.set_xlim(0, 1)
        ax_t.set_ylim(0, 1)
        ax_t.set_xticks([])
        ax_t.set_yticks([])
        ax_t.text(0.5, 0.5, title, fontsize=8.0, rotation=90, ha="center", va="center")
        for sp in ax_t.spines.values():
            sp.set_linewidth(1.1)

    ax_notes_hdr = fig.add_subplot(sub_gs[0, 5])
    ax_notes_hdr.set_xlim(0, 1)
    ax_notes_hdr.set_ylim(0, 1)
    ax_notes_hdr.set_xticks([])
    ax_notes_hdr.set_yticks([])
    ax_notes_hdr.text(0.5, 0.5, "NOTES", fontsize=8.0, ha="center", va="center")
    for sp in ax_notes_hdr.spines.values():
        sp.set_linewidth(1.1)

    ax_grain_hdr = fig.add_subplot(sub_gs[0, 2])
    ax_grain_hdr.set_xticks([])
    ax_grain_hdr.set_yticks([])
    for sp in ax_grain_hdr.spines.values():
        sp.set_linewidth(1.1)

    is_numeric_grain = grain_scale_mode == "numeric_scale"
    grain_x_max = max(float(grain_max_num), 2.0) if is_numeric_grain else 11.0

    ax_grain_hdr.set_xlim(0, grain_x_max)
    ax_grain_hdr.set_ylim(0, 10.0)

    if is_numeric_grain:
        ax_grain_hdr.text(grain_x_max * 0.5, 8.3, "Ukuran Butir", fontsize=8.4, ha="center", va="center")
        major_step = max(float(grain_major_step), 0.5)
        minor_step = major_step * 0.25
        major_g = np.arange(0.0, grain_x_max + major_step * 0.01, major_step)
        minor_g = np.arange(0.0, grain_x_max + minor_step * 0.01, minor_step)

        for gx in minor_g:
            ax_grain_hdr.plot([gx, gx], [0.0, 2.2], color="black", lw=0.7)
        for gx in major_g:
            ax_grain_hdr.plot([gx, gx], [0.0, 3.6], color="black", lw=1.1)
            lbl = f"{int(gx)}" if float(gx).is_integer() else f"{gx:.1f}"
            ax_grain_hdr.text(gx, 4.0, lbl, fontsize=7.6, rotation=90, ha="center", va="bottom")
    else:
        ax_grain_hdr.text(1.5, 6.8, "MUD", fontsize=8.2, ha="center", va="center")
        ax_grain_hdr.text(4.7, 6.8, "SAND", fontsize=8.2, ha="center", va="center")
        ax_grain_hdr.text(8.85, 6.8, "GRAVEL", fontsize=8.2, ha="center", va="center")

        for label, x_pos in GRAIN_POSITIONS:
            ax_grain_hdr.plot([x_pos, x_pos], [0.0, 1.3], color="black", lw=0.85)
            ax_grain_hdr.text(x_pos, 1.6, label, fontsize=6.8, rotation=90, ha="center", va="bottom")

    ax_scale = fig.add_subplot(sub_gs[1, 0])
    ax_lith_bar = fig.add_subplot(sub_gs[1, 1])
    ax_grain = fig.add_subplot(sub_gs[1, 2])
    ax_struct = fig.add_subplot(sub_gs[1, 3])
    ax_station = fig.add_subplot(sub_gs[1, 4])
    ax_notes = fig.add_subplot(sub_gs[1, 5])
    ax_age = fig.add_subplot(sub_gs[1, 6])
    ax_unit = fig.add_subplot(sub_gs[1, 7])

    all_ax = [ax_scale, ax_lith_bar, ax_grain, ax_struct, ax_station, ax_notes, ax_age, ax_unit]
    for ax in all_ax:
        ax.set_ylim(y_min, y_max)
        if invert_y:
            ax.invert_yaxis()
        ax.set_xticks([])
        for sp in ax.spines.values():
            sp.set_linewidth(1.1)

    major_ticks = np.arange(np.floor(y_min), np.ceil(y_max) + tick_step * 0.5, tick_step)
    minor_step = max(tick_step * 0.5, 0.25)
    minor_ticks = np.arange(np.floor(y_min), np.ceil(y_max) + minor_step * 0.5, minor_step)
    ax_scale.set_xlim(-1.4, 1.0)
    ax_scale.set_yticks(major_ticks)
    ax_scale.set_yticks(minor_ticks, minor=True)
    ax_scale.set_yticklabels(
        [f"{int(t)}" if float(t).is_integer() else f"{t:.1f}" for t in major_ticks],
        fontsize=7.6,
        clip_on=True,
    )
    ax_scale.tick_params(
        axis="y",
        which="major",
        direction="out",
        length=6,
        width=1.0,
        pad=3,
        left=True,
        labelleft=True,
        right=False,
        labelright=False,
    )
    ax_scale.tick_params(axis="y", which="minor", direction="out", length=3.5, width=0.8, left=True, right=False)
    ax_scale.spines["left"].set_visible(True)
    ax_scale.spines["left"].set_linewidth(1.6)
    ax_scale.spines["left"].set_color("black")
    ax_scale.patch.set_facecolor("white")
    ax_scale.set_zorder(1)

    if mdpl_bawah.strip():
        y_bottom_anchor = y_max if not invert_y else y_min
        ax_scale.text(
            0.05,
            y_bottom_anchor,
            f" {mdpl_bawah.strip()} mdpl",
            fontsize=6.5,
            fontweight="bold",
            ha="center",
            va="bottom" if not invert_y else "top",
            bbox=dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="black", lw=0.7),
            zorder=10,
            clip_on=True,
        )

    ax_grain.set_xlim(0, grain_x_max)
    ax_lith_bar.set_xlim(0, 1)
    ax_lith_bar.set_yticks([])
    ax_lith_bar.tick_params(left=False, labelleft=False)
    ax_lith_bar.patch.set_facecolor("white")
    ax_lith_bar.set_zorder(2)

    ax_struct.set_xlim(0, 2.0)
    ax_struct.set_yticks([])
    ax_station.set_xlim(0, 1.0)
    ax_station.set_yticks([])
    ax_notes.set_xlim(0, 10.0)
    ax_notes.set_yticks([])
    ax_age.set_xlim(0, 1.0)
    ax_age.set_yticks([])
    ax_unit.set_xlim(0, 1.0)
    ax_unit.set_yticks([])

    y_ylim_span = max(abs(y_max - y_min), 1e-6)

    station_spans = group_contiguous_spans(df, "Station")
    for y0, y1, st_code in station_spans:
        ax_station.plot([0, 1], [y0, y0], color="black", lw=0.9, ls=":")
        ax_station.plot([0, 1], [y1, y1], color="black", lw=0.9, ls=":")
        ax_station.text(0.5, 0.5 * (y0 + y1), st_code, fontsize=7.0, rotation=90, ha="center", va="center")

    prev_gw: float | None = None
    prev_y_edge: float | None = None

    for _, r in df.iterrows():
        b_m = float(r.get("Bottom_m", 0.0) or 0.0)
        t_m = float(r.get("Top_m", b_m) or b_m)
        if t_m <= b_m:
            continue
        thick = t_m - b_m
        lith_name = str(r.get("Litologi", "Batupasir Sedang"))
        style = lith_style_map.get(lith_name, DEFAULT_LITH_STYLE["Batupasir Sedang"])

        color = str(r.get("Warna_Hex") or "").strip() or style["color"]
        hatch_raw = str(r.get("Hatch") or "").strip()
        hatch = style["hatch"] if hatch_raw == "" else ("" if hatch_raw.lower() == "none" else hatch_raw)

        if is_numeric_grain:
            raw_num = r.get("Grain_Num", np.nan)
            if pd.notna(raw_num):
                gw = float(np.clip(float(raw_num), 0.0, grain_x_max))
            else:
                g_key = str(r.get("Grain", style["grain"])).strip().lower()
                gw = float(np.clip(GRAIN_NUMERIC_FALLBACK.get(g_key, 4.0), 0.0, grain_x_max))
        else:
            gw = GRAIN_WIDTH_MAP.get(str(r.get("Grain", style["grain"])).strip().lower(), 4.7)

        use_custom_plus = hatch == "andesit_plus"
        mpl_hatch = "" if use_custom_plus else hatch

        ax_lith_bar.add_patch(
            Rectangle((0, b_m), 1.0, thick, facecolor=color, edgecolor="black", lw=0.8, hatch=mpl_hatch, zorder=2, clip_on=True)
        )
        if use_custom_plus:
            _draw_plus_grid_overlay(
                ax_lith_bar,
                0.0,
                1.0,
                b_m,
                t_m,
                x_xlim_span=1.0,
                y_ylim_span=y_ylim_span,
                cols_target=3,
                zorder=2.5,
            )

        if grain_style_mode == "hatch_and_color":
            grain_face = color
            grain_hatch = mpl_hatch
            draw_grain_plus = use_custom_plus
        elif grain_style_mode == "hatch_only_white":
            grain_face = "white"
            grain_hatch = mpl_hatch
            draw_grain_plus = use_custom_plus
        else:
            grain_face = "white"
            grain_hatch = ""
            draw_grain_plus = False

        ax_grain.add_patch(
            Rectangle((0, b_m), gw, thick, facecolor=grain_face, edgecolor="black", lw=1.0, hatch=grain_hatch, zorder=2, clip_on=True)
        )
        if draw_grain_plus:
            _draw_plus_grid_overlay(
                ax_grain,
                0.0,
                gw,
                b_m,
                t_m,
                x_xlim_span=grain_x_max,
                y_ylim_span=y_ylim_span,
                cols_target=4,
                zorder=2.5,
            )

        ax_grain.plot([0, grain_x_max], [t_m, t_m], color="black", lw=0.85, zorder=3, clip_on=True)

        if prev_gw is not None and prev_y_edge is not None:
            if abs(prev_y_edge - b_m) <= 1e-6 and abs(prev_gw - gw) > 1e-6:
                ax_grain.plot([prev_gw, gw], [b_m, b_m], color="black", lw=1.05, zorder=4)
        prev_gw = gw
        prev_y_edge = t_m

        y_mid = 0.5 * (b_m + t_m)
        struct_txt = str(r.get("Struktur", "") or "").strip()
        callout_code = str(r.get("Callout_Simbol", "") or "").strip()

        if struct_txt and callout_code:
            ax_struct.text(0.32, y_mid, struct_txt, fontsize=6.5, ha="center", va="center")
            _draw_callout_badge(
                ax_struct,
                x_box=1.18,
                y_mid=y_mid,
                symbol_code=callout_code,
                y_min=y_min,
                y_max=y_max,
                box_w=0.55,
                facecolor="white",
                text_color="black",
                custom_img=custom_struct_img,
            )
        elif struct_txt:
            ax_struct.text(1.0, y_mid, struct_txt, fontsize=6.5, ha="center", va="center")
        elif callout_code:
            _draw_callout_badge(
                ax_struct,
                x_box=0.725,
                y_mid=y_mid,
                symbol_code=callout_code,
                y_min=y_min,
                y_max=y_max,
                box_w=0.55,
                facecolor="white",
                text_color="black",
                custom_img=custom_struct_img,
            )

        notes_txt = str(r.get("Notes", "") or "").strip()
        ax_notes.add_patch(Rectangle((0, b_m), 10.0, thick, fill=False, edgecolor="#999999", lw=0.6))
        if notes_txt:
            wrapped = "\n".join(textwrap.wrap(notes_txt, width=notes_wrap_width))
            ax_notes.text(0.2, y_mid, wrapped, fontsize=6.8, ha="left", va="center", linespacing=1.25)

    for col_name, ax_target, draw_divider in [("Age", ax_age, False), ("Unit", ax_unit, True)]:
        for y0, y1, text_val in group_contiguous_spans(df, col_name):
            if draw_divider:
                ax_target.plot([0, 1], [y0, y0], color="#888888", lw=0.6, ls=":")
            ax_target.text(0.5, 0.5 * (y0 + y1), text_val, fontsize=7.2, fontweight="bold", rotation=90, ha="center", va="center")


def fig_to_bytes(fig, fmt: str = "pdf", dpi: int = 300) -> bytes:
    buf = io.BytesIO()
    if fmt == "pdf":
        fig.savefig(buf, format="pdf", facecolor="white")
    else:
        fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
    buf.seek(0)
    return buf.getvalue()


# --- STATE ---
if "log_layers_df" not in st.session_state:
    st.session_state["log_layers_df"] = DEFAULT_COMPOSITE_ROWS.copy()
else:
    st.session_state["log_layers_df"] = normalize_layers_df(st.session_state["log_layers_df"])

if "log_lith_style_map" not in st.session_state:
    st.session_state["log_lith_style_map"] = {k: dict(v) for k, v in DEFAULT_LITH_STYLE.items()}

# --- PILIH MODE DI PALING AWAL ---
view_mode = st.radio(
    "Mode Tampilan",
    options=["compact_callout", "full"],
    format_func=lambda k: "Kolom Ringkas" if k == "compact_callout" else "Litologi Log Full (SedLog)",
    horizontal=True,
    key="log_view_mode",
)

active_lith_map = st.session_state["log_lith_style_map"]

if view_mode == "compact_callout":
    c1, c2, c3, c4, c5, c6 = st.columns([1.2, 1.4, 1.2, 1.2, 1.2, 1.2])
    with c1:
        paper_size = st.selectbox("Kertas", options=["A4", "A3", "A2", "A1", "A0"], index=1, key="cmp_paper")
    with c2:
        orientation = st.radio("Orientasi", options=["Portrait", "Landscape"], horizontal=True, key="cmp_orient")
    with c3:
        tick_step = float(st.number_input("Interval (m)", min_value=0.5, max_value=25.0, value=1.0, step=0.5, key="cmp_tick"))
    with c4:
        invert_axis = st.checkbox("0 m di atas", value=False, key="cmp_inv")
    with c5:
        show_cross_gaps = st.checkbox("Jeda (X)", value=True, key="cmp_gaps")
    with c6:
        show_thickness = st.checkbox("Tebal (±m)", value=True, key="cmp_thick")

    u1, u2 = st.columns([4, 1])
    with u1:
        up_csv = st.file_uploader("Unggah CSV (opsional)", type=["csv"], key="cmp_csv")
    with u2:
        st.write("")
        if st.button("Reset", key="cmp_reset", use_container_width=True):
            st.session_state["log_layers_df"] = DEFAULT_COMPOSITE_ROWS.copy()
            st.session_state.pop("cmp_csv_sig", None)
            st.rerun()

    if up_csv is not None:
        sig = (up_csv.name, up_csv.size)
        if st.session_state.get("cmp_csv_sig") != sig:
            try:
                st.session_state["log_layers_df"] = normalize_layers_df(pd.read_csv(up_csv))
                st.session_state["cmp_csv_sig"] = sig
            except Exception as exc:
                st.error(f"Gagal membaca CSV: {exc}")

    compact_editor = st.data_editor(
        st.session_state["log_layers_df"][COMPACT_COLUMNS],
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Litologi": st.column_config.SelectboxColumn("Litologi", options=list(DEFAULT_LITH_STYLE.keys()), required=True),
            "Warna_Hex": st.column_config.TextColumn("HEX", help="Kosong = ikut preset"),
            "Hatch": st.column_config.SelectboxColumn("Hatch", options=HATCH_OPTIONS),
        },
        key="cmp_editor",
    )
    valid_df = merge_compact_edits(st.session_state["log_layers_df"], compact_editor)
    st.session_state["log_layers_df"] = valid_df

    w_cm, h_cm = get_paper_dims_cm(paper_size, orientation)
    fig_compact = render_compact_callout_log(
        df=valid_df,
        lith_style_map=active_lith_map,
        w_cm=w_cm,
        h_cm=h_cm,
        tick_step=tick_step,
        invert_y=invert_axis,
        show_cross_gaps=show_cross_gaps,
        show_thickness=show_thickness,
    )
    st.pyplot(fig_compact, use_container_width=True)

    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            "Unduh PDF",
            data=fig_to_bytes(fig_compact, "pdf"),
            file_name=f"kolom_ringkas_{paper_size}.pdf",
            mime="application/pdf",
            key="cmp_dl_pdf",
            use_container_width=True,
        )
    with d2:
        if paper_size not in ("A0", "A1"):
            st.download_button(
                "Unduh PNG",
                data=fig_to_bytes(fig_compact, "png", dpi=300),
                file_name=f"kolom_ringkas_{paper_size}.png",
                mime="image/png",
                key="cmp_dl_png",
                use_container_width=True,
            )
    with d3:
        st.download_button(
            "Unduh CSV",
            data=valid_df[COMPACT_COLUMNS].to_csv(index=False).encode("utf-8"),
            file_name="kolom_ringkas.csv",
            mime="text/csv",
            key="cmp_dl_csv",
            use_container_width=True,
        )
    plt.close(fig_compact)

else:
    with st.container(border=True):
        st.subheader("Pengaturan Kertas & Skala")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            paper_size = st.selectbox("Ukuran Kertas", options=["A0", "A1", "A2", "A3", "A4"], index=3, key="log_paper")
        with c2:
            orientation = st.radio("Orientasi", options=["Portrait", "Landscape"], horizontal=True, key="log_orient")
        with c3:
            invert_axis = st.checkbox("0 m di atas (Well Log)", value=False, key="log_invert_y")
        with c4:
            tick_step = st.number_input("Interval Skala (m)", min_value=0.5, max_value=25.0, value=1.0, step=0.5, key="log_tick")
        with c5:
            scale_mode = st.selectbox("Skala", options=["Skala Terkunci", "Otomatis Pas 1 Lembar"], key="log_scale_mode")

        g1, g2 = st.columns([2, 3])
        with g1:
            grain_scale_mode = st.radio(
                "Model Skala Grain",
                options=list(GRAIN_SCALE_MODES.keys()),
                format_func=lambda k: GRAIN_SCALE_MODES[k],
                key="log_grain_scale_mode",
            )
        with g2:
            grain_style_mode = st.radio(
                "Opsi Simbol & Warna Litologi di Grain",
                options=list(GRAIN_STYLE_MODES.keys()),
                format_func=lambda k: GRAIN_STYLE_MODES[k],
                key="log_grain_style_mode_v1",
            )

        grain_max_num = 7.0
        grain_major_step = 2.0
        if grain_scale_mode == "numeric_scale":
            gn1, gn2 = st.columns(2)
            with gn1:
                grain_max_num = float(st.number_input("Maks Skala Ukuran Butir", min_value=2.0, max_value=20.0, value=7.0, step=1.0, key="log_grain_max_num"))
            with gn2:
                grain_major_step = float(st.number_input("Interval Angka Butir", min_value=0.5, max_value=5.0, value=2.0, step=0.5, key="log_grain_major_step"))

        fixed_ratio = 100
        track_hdr_cm = 4.2
        if scale_mode == "Skala Terkunci":
            sc1, sc2, sc3 = st.columns([2, 2, 2])
            with sc1:
                preset_choice = st.selectbox(
                    "Pilih Skala (1 : N)",
                    options=["1 : 25", "1 : 50", "1 : 100", "1 : 200", "1 : 250", "1 : 500", "Custom"],
                    index=2,
                    key="log_scale_preset",
                )
            with sc2:
                fixed_ratio = (
                    int(st.number_input("Nilai N Custom (1 : N)", min_value=1, max_value=100000, value=100, step=5, key="log_ratio"))
                    if preset_choice == "Custom"
                    else int(preset_choice.split(":")[1].strip())
                )
            with sc3:
                track_hdr_cm = float(st.number_input("Tinggi Header Kolom (cm)", min_value=2.0, max_value=8.0, value=4.2, step=0.5, key="log_track_hdr_cm"))

    with st.expander("🎨 Atur Warna & Pola (Hatch) Litologi Bawaan", expanded=False):
        lith_names = list(DEFAULT_LITH_STYLE.keys())
        for row_start in range(0, len(lith_names), 4):
            cols = st.columns(4)
            for idx, lname in enumerate(lith_names[row_start:row_start + 4]):
                cur = st.session_state["log_lith_style_map"][lname]
                with cols[idx]:
                    st.markdown(f"**{lname}**")
                    picked_color = st.color_picker("Warna (HSV / HEX)", value=_to_hex6(cur["color"]), key=f"cp_{lname}")
                    picked_hatch = st.selectbox(
                        "Hatch",
                        options=HATCH_OPTIONS,
                        index=HATCH_OPTIONS.index(cur["hatch"]) if cur["hatch"] in HATCH_OPTIONS else 0,
                        key=f"hs_{lname}",
                    )
                    st.session_state["log_lith_style_map"][lname]["color"] = picked_color
                    st.session_state["log_lith_style_map"][lname]["hatch"] = picked_hatch

    tab_hdr, tab_body, tab_ftr = st.tabs(["📝 Header", "🧱 Isi (Lapisan)", "🧾 Footer"])

    with tab_hdr:
        h1, h2 = st.columns(2)
        with h1:
            hdr_judul = st.text_input("Judul Log", value="Kolom Stratigrafi Komposit — Gunung Manglayang", key="log_hdr_judul")
            hdr_lokasi = st.text_input("Lokasi", value="Sindangsari / Sukasari, Sumedang & Bandung", key="log_hdr_lokasi")
            hdr_koordinat = st.text_input("Koordinat / Datum", value="WGS 1984 UTM Zone 48S", key="log_hdr_coord")
        with h2:
            hdr_penyusun = st.text_input("Penyusun / Tim", value="Kelompok A6 TIMD 2025 — Irfan HMG 23", key="log_hdr_author")
            hdr_tanggal = st.text_input("Tanggal", value="2027-01-01", key="log_hdr_date")
            hdr_catatan = st.text_input("Catatan Header", value="Rekonstruksi urutan satuan lapangan", key="log_hdr_notes")

    with tab_body:
        col_u, col_img, col_r = st.columns([3, 2, 1])
        with col_u:
            up_csv = st.file_uploader("Unggah CSV lapisan (opsional)", type=["csv"], key="log_csv_up")
        with col_img:
            up_struct_img = st.file_uploader("Gambar simbol struktur/fosil (opsional)", type=["png", "jpg", "jpeg"], key="log_struct_img")
        with col_r:
            st.write("")
            if st.button("Reset Default", key="log_reset_df"):
                st.session_state["log_layers_df"] = DEFAULT_COMPOSITE_ROWS.copy()
                st.session_state.pop("log_csv_sig", None)
                st.rerun()

        custom_struct_img = Image.open(up_struct_img).convert("RGBA") if up_struct_img is not None else None

        if up_csv is not None:
            upload_sig = (up_csv.name, up_csv.size)
            if st.session_state.get("log_csv_sig") != upload_sig:
                try:
                    st.session_state["log_layers_df"] = normalize_layers_df(pd.read_csv(up_csv))
                    st.session_state["log_csv_sig"] = upload_sig
                except Exception as exc:
                    st.error(f"Gagal membaca CSV: {exc}")

        edited_df = st.data_editor(
            st.session_state["log_layers_df"],
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Litologi": st.column_config.SelectboxColumn("Litologi", options=list(DEFAULT_LITH_STYLE.keys()), required=True),
                "Grain": st.column_config.SelectboxColumn("Grain", options=list(GRAIN_WIDTH_MAP.keys()), required=True),
                "Hatch": st.column_config.SelectboxColumn("Hatch", options=HATCH_OPTIONS),
            },
            key="log_layers_editor",
        )
        st.session_state["log_layers_df"] = normalize_layers_df(edited_df)

    with tab_ftr:
        f1, f2, f3 = st.columns([2, 2, 1])
        with f1:
            ftr_catatan = st.text_input("Catatan / Legenda Footer", value="Lebar blok mengikuti skala Wentworth; cetak skala 100% (Actual Size).", key="log_ftr_notes")
        with f2:
            ftr_kredit = st.text_input("Kredit Footer", value="App ini dibuat Oleh Kelompok A6 TIMD 2025 - Modify & ditambahkan by Irfan HMG 23", key="log_ftr_credit")
        with f3:
            ftr_mdpl_bawah = st.text_input("Elevasi Dasar (mdpl)", value="", placeholder="mis. 650", key="log_ftr_mdpl")

    valid_df = st.session_state["log_layers_df"]
    b_series = pd.to_numeric(valid_df["Bottom_m"], errors="coerce").dropna()
    t_series = pd.to_numeric(valid_df["Top_m"], errors="coerce").dropna()
    y_min, y_max = (float(b_series.min()), float(t_series.max())) if len(b_series) and len(t_series) else (0.0, 10.0)
    if y_max <= y_min:
        y_min, y_max = 0.0, 10.0

    total_m = max(y_max - y_min, 0.1)
    w_cm, h_cm = get_paper_dims_cm(paper_size, orientation)
    header_h_cm, footer_h_cm = h_cm * 0.14, h_cm * 0.12

    if scale_mode == "Otomatis Pas 1 Lembar":
        body_h_cm = max(h_cm - header_h_cm - footer_h_cm, 5.0)
        plot_h_cm = max(body_h_cm - track_hdr_cm, 1.0)
        scale_text = f"1 : {(total_m * 100.0) / plot_h_cm:,.0f}".replace(",", ".")
        export_h_cm = h_cm
    else:
        scale_text = f"1 : {fixed_ratio:,.0f}".replace(",", ".")
        plot_h_cm, body_h_cm = calc_locked_log_heights_cm(total_m, int(fixed_ratio), track_hdr_cm)
        export_h_cm = header_h_cm + body_h_cm + footer_h_cm

    notes_wrap = {"A0": 135, "A1": 115, "A2": 98, "A3": 82, "A4": 64}[paper_size]
    fig_merged = plt.figure(figsize=(w_cm * INCH_PER_CM, export_h_cm * INCH_PER_CM), facecolor="white")
    gs_m = GridSpec(3, 1, figure=fig_merged, height_ratios=[header_h_cm, body_h_cm, footer_h_cm], hspace=0.0, left=0.11, right=0.995, top=0.995, bottom=0.005)
    ax_h = fig_merged.add_subplot(gs_m[0, 0])
    draw_header_panel(
        ax_h,
        {"judul": hdr_judul, "lokasi": hdr_lokasi, "koordinat": hdr_koordinat, "penyusun": hdr_penyusun, "tanggal": hdr_tanggal, "catatan": hdr_catatan},
        paper_size,
        orientation,
        scale_text,
        total_m,
    )
    fig_merged.canvas.draw()
    render_strat_body_into_bbox(
        fig_merged,
        gs_m[1, 0].get_position(fig_merged),
        df=valid_df,
        lith_style_map=active_lith_map,
        y_min=y_min,
        y_max=y_max,
        track_hdr_cm=track_hdr_cm,
        plot_h_cm=plot_h_cm,
        tick_step=float(tick_step),
        invert_y=invert_axis,
        notes_wrap_width=notes_wrap,
        mdpl_bawah=ftr_mdpl_bawah,
        grain_style_mode=grain_style_mode,
        grain_scale_mode=grain_scale_mode,
        grain_max_num=grain_max_num,
        grain_major_step=grain_major_step,
        custom_struct_img=custom_struct_img,
    )
    ax_f = fig_merged.add_subplot(gs_m[2, 0])
    draw_footer_panel(ax_f, {"catatan_footer": ftr_catatan, "kredit_footer": ftr_kredit, "mdpl_bawah": ftr_mdpl_bawah})

    st.pyplot(fig_merged, use_container_width=True)
    d1, d2 = st.columns(2)
    with d1:
        st.download_button(f"Unduh {paper_size} Gabungan (PDF)", data=fig_to_bytes(fig_merged, "pdf"), file_name=f"litologi_log_{paper_size}_merged.pdf", mime="application/pdf", key="dl_merged_pdf", use_container_width=True)
    with d2:
        if paper_size not in ("A0", "A1"):
            st.download_button(f"Unduh {paper_size} Gabungan (PNG 300 DPI)", data=fig_to_bytes(fig_merged, "png", dpi=300), file_name=f"litologi_log_{paper_size}_merged.png", mime="image/png", key="dl_merged_png", use_container_width=True)
    plt.close(fig_merged)
