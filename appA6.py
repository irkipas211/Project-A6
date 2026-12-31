import textwrap
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
import numpy as np
import pandas as pd
import streamlit as st

GRAIN_SCALE_COLS = [
    ("clay", 0.0, 1.0),
    ("silt", 1.0, 2.0),
    ("vf", 2.0, 3.0),
    ("f", 3.0, 4.0),
    ("m", 4.0, 5.0),
    ("c", 5.0, 6.0),
    ("vc", 6.0, 7.0),
    ("gran", 7.0, 8.0),
    ("pebb", 8.0, 9.0),
    ("cobb", 9.0, 10.0),
    ("boul", 10.0, 11.0),
]

GRAIN_WIDTH_MAP = {
    "clay": 1.0,
    "silt": 2.0,
    "vf": 3.0,
    "f": 4.0,
    "m": 5.0,
    "c": 6.0,
    "vc": 7.0,
    "gran": 8.0,
    "pebb": 9.0,
    "cobb": 10.0,
    "boul": 11.0,
}

LITH_STYLE = {
    "Batulempung": {"color": "#2f6b2f", "hatch": "--", "grain": "clay"},
    "Batulanau": {"color": "#6b9e4b", "hatch": "..", "grain": "silt"},
    "Batupasir Halus": {"color": "#d6cc4b", "hatch": "...", "grain": "f"},
    "Batupasir Sedang": {"color": "#e3d63c", "hatch": "..", "grain": "m"},
    "Batupasir Kasar": {"color": "#cbb62d", "hatch": "oo", "grain": "c"},
    "Breksi / Konglomerat": {"color": "#b88b3a", "hatch": "xx", "grain": "pebb"},
    "Tuff": {"color": "#e8df9a", "hatch": "//", "grain": "vf"},
}

DEFAULT_COMPOSITE_ROWS = pd.DataFrame(
    [
        {
            "Bottom_m": 85.0,
            "Top_m": 86.2,
            "Litologi": "Batupasir Sedang",
            "Grain": "m",
            "Struktur": "",
            "Callout_Simbol": "",
            "Station": "STS 101",
            "Notes": "Berdasarkan analisis petrografi batupasir sedang masuk Feldspathic Wackes (Pettijohn, 1975); kuarsa dan plagioklas.",
            "Age": "",
            "Unit": "",
        },
        {
            "Bottom_m": 86.2,
            "Top_m": 90.0,
            "Litologi": "Batupasir Halus",
            "Grain": "f",
            "Struktur": "Laminasi",
            "Callout_Simbol": "",
            "Station": "STS 102",
            "Notes": "Singkapan di jalan Desa Cipangeran; perselingan batupasir sedang dan halus, warna segar abu putih kehijauan.",
            "Age": "",
            "Unit": "",
        },
        {
            "Bottom_m": 90.0,
            "Top_m": 94.0,
            "Litologi": "Batupasir Sedang",
            "Grain": "m",
            "Struktur": "Parallel Lam",
            "Callout_Simbol": "A",
            "Station": "STS 100 / 36",
            "Notes": "Sungai Ci Barengkok; perselingan batulempung, batupasir sedang, halus, dan kasar; tidak karbonatan, getas.",
            "Age": "",
            "Unit": "",
        },
        {
            "Bottom_m": 94.0,
            "Top_m": 99.0,
            "Litologi": "Batulempung",
            "Grain": "clay",
            "Struktur": "Masif",
            "Callout_Simbol": "",
            "Station": "STS 17 / 29",
            "Notes": "Sungai Ci Lutung; perselingan batulempung dan batupasir kasar. Petrografi: Mudstone & Lithic Wackes.",
            "Age": "",
            "Unit": "",
        },
        {
            "Bottom_m": 99.0,
            "Top_m": 106.0,
            "Litologi": "Batupasir Kasar",
            "Grain": "c",
            "Struktur": "Cross-bed",
            "Callout_Simbol": "A",
            "Station": "STS 23",
            "Notes": "Dekat Sungai Jati; perselingan batupasir sedang dan halus, warna lapuk coklat kekuningan, getas.",
            "Age": "",
            "Unit": "",
        },
    ]
)


def _draw_callout_badge(ax, x_box: float, y_mid: float, symbol_code: str, y_min: float, y_max: float):
    if not symbol_code:
        return
    span = max(abs(y_max - y_min), 1e-6)
    box_h = min(span * 0.045, 1.35)
    y0 = y_mid - box_h * 0.5

    # Garis putus-putus + panah dari track struktur ke kotak simbol
    ax.annotate(
        "",
        xy=(x_box - 0.04, y_mid),
        xytext=(0.12, y_mid),
        arrowprops=dict(arrowstyle="-|>", linestyle="--", color="black", lw=1.1, mutation_scale=11),
        zorder=6,
    )
    badge = FancyBboxPatch(
        (x_box, y0),
        0.55,
        box_h,
        boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor="white",
        edgecolor="black",
        linewidth=1.1,
        zorder=7,
    )
    ax.add_patch(badge)

    if symbol_code.upper() == "A":
        # Simbol segitiga berbingkai seperti pada referensi
        tri = Polygon(
            [
                (x_box + 0.275, y0 + box_h * 0.82),
                (x_box + 0.11, y0 + box_h * 0.20),
                (x_box + 0.44, y0 + box_h * 0.20),
            ],
            closed=True,
            facecolor="white",
            edgecolor="black",
            linewidth=1.1,
            zorder=8,
        )
        ax.add_patch(tri)
        ax.text(x_box + 0.275, y0 + box_h * 0.36, "A", fontsize=6.5, fontweight="bold", ha="center", va="center", zorder=9)
    else:
        ax.text(x_box + 0.275, y_mid, symbol_code, fontsize=7.0, fontweight="bold", ha="center", va="center", zorder=8)


def render_strat_body_into_gridspec(
    fig,
    gs_slot,
    df: pd.DataFrame,
    y_min: float,
    y_max: float,
    tick_step: float = 1.0,
    invert_y: bool = False,
):
    sub_gs = GridSpec(
        2,
        8,
        figure=fig,
        height_ratios=[0.18, 0.82],
        width_ratios=[0.55, 0.85, 2.15, 0.95, 0.45, 4.35, 0.45, 0.55],
        hspace=0.0,
        wspace=0.0,
    )
    # Pindahkan subplot ke dalam slot GridSpec induk
    bbox = gs_slot.get_position(fig)
    sub_gs.update(left=bbox.x0, right=bbox.x1, bottom=bbox.y0, top=bbox.y1)

    # Header sub-skala grain size di atas track MUD / SAND / GRAVEL
    ax_grain_hdr = fig.add_subplot(sub_gs[0, 2])
    ax_grain_hdr.set_xlim(0, 11)
    ax_grain_hdr.set_ylim(0, 2.2)
    ax_grain_hdr.spines["top"].set_visible(True)
    ax_grain_hdr.spines["right"].set_visible(True)
    ax_grain_hdr.spines["left"].set_visible(True)
    ax_grain_hdr.spines["bottom"].set_linewidth(1.2)
    ax_grain_hdr.set_yticks([])
    ax_grain_hdr.set_xticks([])

    # Garis pemisah MUD | SAND | GRAVEL
    ax_grain_hdr.plot([2, 2], [1.0, 2.2], color="black", lw=1.0)
    ax_grain_hdr.plot([7, 7], [1.0, 2.2], color="black", lw=1.0)
    ax_grain_hdr.plot([0, 11], [1.0, 1.0], color="black", lw=1.0)
    ax_grain_hdr.text(1.0, 1.55, "MUD", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax_grain_hdr.text(4.5, 1.55, "SAND", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax_grain_hdr.text(9.0, 1.55, "GRAVEL", fontsize=7.5, fontweight="bold", ha="center", va="center")

    for label, x0, x1 in GRAIN_SCALE_COLS:
        xm = 0.5 * (x0 + x1)
        ax_grain_hdr.plot([xm, xm], [0.0, 0.35], color="black", lw=0.8)
        ax_grain_hdr.text(xm, 0.42, label, fontsize=6.2, rotation=90, ha="center", va="bottom")

    titles = [
        (0, "SCALE (m)"),
        (1, "LITHOLOGY"),
        (3, "STRUCTURES /\nFOSSILS"),
        (4, "STATION\nCODE"),
        (5, "NOTES"),
        (6, "AGE"),
        (7, "GEOLOGICAL\nUNIT"),
    ]
    axes_tracks = {}
    for col_idx, title in titles:
        ax_t = fig.add_subplot(sub_gs[0, col_idx])
        ax_t.set_xlim(0, 1)
        ax_t.set_ylim(0, 1)
        ax_t.set_xticks([])
        ax_t.set_yticks([])
        ax_t.text(0.5, 0.5, title, fontsize=7.2, fontweight="bold", ha="center", va="center")
        for sp in ax_t.spines.values():
            sp.set_linewidth(1.1)

    # Track utama (baris 1)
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
        ax.set_yticks([])
        ax.set_xticks([])
        for sp in ax.spines.values():
            sp.set_linewidth(1.0)

    # Tick skala meter di sebelah kiri
    ticks = np.arange(np.floor(y_min), np.ceil(y_max) + tick_step * 0.5, tick_step)
    ax_scale.set_xlim(0, 1)
    ax_scale.set_yticks(ticks)
    ax_scale.set_yticklabels([f"{int(t)}" if float(t).is_integer() else f"{t:.1f}" for t in ticks], fontsize=7.2)
    ax_scale.tick_params(axis="y", length=4, width=0.9, pad=2)

    # Grid vertikal referensi ukuran butir
    ax_grain.set_xlim(0, 11)
    for _, x0, _ in GRAIN_SCALE_COLS:
        ax_grain.axvline(x0, color="#999999", lw=0.45, ls=":", zorder=1)

    ax_struct.set_xlim(0, 2.0)
    ax_station.set_xlim(0, 1.0)
    ax_notes.set_xlim(0, 10.0)
    ax_age.set_xlim(0, 1.0)
    ax_unit.set_xlim(0, 1.0)

    # Plot setiap interval litologi
    for _, r in df.iterrows():
        b_m = float(r.get("Bottom_m", 0.0) or 0.0)
        t_m = float(r.get("Top_m", b_m) or b_m)
        if t_m <= b_m:
            continue
        thick = t_m - b_m
        lith_name = str(r.get("Litologi", "Batupasir Sedang"))
        style = LITH_STYLE.get(lith_name, LITH_STYLE["Batupasir Sedang"])

        grain_key = str(r.get("Grain", style["grain"])).strip().lower()
        gw = GRAIN_WIDTH_MAP.get(grain_key, 5.0)

        # Kolom LITHOLOGY (strip penuh)
        ax_lith_bar.add_patch(
            Rectangle((0, b_m), 1.0, thick, facecolor=style["color"], edgecolor="black", lw=0.7, hatch=style["hatch"], zorder=2)
        )
        # Kolom Grain Size (lebar sesuai fraksi)
        ax_grain.add_patch(
            Rectangle((0, b_m), gw, thick, facecolor=style["color"], edgecolor="black", lw=0.8, hatch=style["hatch"], zorder=2)
        )
        ax_grain.plot([0, 11], [t_m, t_m], color="black", lw=0.8, zorder=3)

        # Track STRUCTURES / FOSSILS + callout simbol
        struct_txt = str(r.get("Struktur", "") or "").strip()
        callout_code = str(r.get("Callout_Simbol", "") or "").strip()
        y_mid = 0.5 * (b_m + t_m)
        if struct_txt:
            ax_struct.text(0.45, y_mid, struct_txt, fontsize=6.5, ha="center", va="center")
        _draw_callout_badge(ax_struct, x_box=1.25, y_mid=y_mid, symbol_code=callout_code, y_min=y_min, y_max=y_max)

        # Track STATION CODE (vertikal)
        station_txt = str(r.get("Station", "") or "").strip()
        if station_txt:
            ax_station.plot([0, 1], [b_m, b_m], color="#777777", lw=0.6, ls=":")
            ax_station.text(0.5, y_mid, station_txt, fontsize=6.8, rotation=90, ha="center", va="center")

        # Track NOTES (wrap paragraf rapi)
        notes_txt = str(r.get("Notes", "") or "").strip()
        ax_notes.add_patch(Rectangle((0, b_m), 10.0, thick, fill=False, edgecolor="#888888", lw=0.6))
        if notes_txt:
            wrapped = "\n".join(textwrap.wrap(notes_txt, width=92))
            ax_notes.text(0.2, y_mid, wrapped, fontsize=6.7, ha="left", va="center", linespacing=1.25)

        # Track AGE & GEOLOGICAL UNIT
        age_txt = str(r.get("Age", "") or "").strip()
        unit_txt = str(r.get("Unit", "") or "").strip()
        if age_txt:
            ax_age.text(0.5, y_mid, age_txt, fontsize=6.8, rotation=90, ha="center", va="center")
        if unit_txt:
            ax_unit.text(0.5, y_mid, unit_txt, fontsize=6.8, rotation=90, ha="center", va="center")

    axes_tracks["scale"] = ax_scale
    return axes_tracks


def build_body_only_figure(df: pd.DataFrame, width_in: float = 13.5, height_in: float = 16.0, invert_y: bool = False):
    y_min = float(df["Bottom_m"].min()) if len(df) else 0.0
    y_max = float(df["Top_m"].max()) if len(df) else 10.0
    fig = plt.figure(figsize=(width_in, height_in), facecolor="white")
    gs = GridSpec(1, 1, figure=fig, left=0.06, right=0.98, top=0.95, bottom=0.04)
    render_strat_body_into_gridspec(fig, gs[0, 0], df=df, y_min=y_min, y_max=y_max, tick_step=1.0, invert_y=invert_y)
    return fig


# --- UI Bagian Isi ---
st.subheader("Isi Kolom Stratigrafi (Format Referensi)")
if "strat_body_df" not in st.session_state:
    st.session_state["strat_body_df"] = DEFAULT_COMPOSITE_ROWS.copy()

edited_body = st.data_editor(
    st.session_state["strat_body_df"],
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "Litologi": st.column_config.SelectboxColumn("Litologi", options=list(LITH_STYLE.keys())),
        "Grain": st.column_config.SelectboxColumn("Grain", options=list(GRAIN_WIDTH_MAP.keys())),
        "Callout_Simbol": st.column_config.SelectboxColumn("Callout", options=["", "A", "B", "F", "S"]),
    },
    key="strat_body_editor",
)
st.session_state["strat_body_df"] = edited_body

invert_axis = st.checkbox("Balik sumbu (0 m di atas untuk log pemboran)", value=False, key="strat_invert_y")
fig_body = build_body_only_figure(edited_body, invert_y=invert_axis)
st.pyplot(fig_body, use_container_width=True)
plt.close(fig_body)
