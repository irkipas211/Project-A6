import io
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Litologi Log / Composite — Project A6",
    page_icon="🧱",
    layout="wide",
)

st.title("🧱 Litologi Log / Stratigrafi Komposit")
st.caption("Edit Header, Isi lapisan, dan Footer secara langsung; atur kertas A0–A4 dan ekspor PDF/PNG.")

INCH_PER_CM = 1.0 / 2.54

PAPER_SIZES_CM = {
    "A0": (84.1, 118.9),
    "A1": (59.4, 84.1),
    "A2": (42.0, 59.4),
    "A3": (29.7, 42.0),
    "A4": (21.0, 29.7),
}

LITHOLOGY_PRESETS = {
    "Batupasir": {"color": "#f4d35e", "hatch": "..", "grain": 5},
    "Batulanau": {"color": "#d8e2dc", "hatch": "--", "grain": 2},
    "Batulempung": {"color": "#9db4c0", "hatch": "==", "grain": 1},
    "Breksi Vulkanik": {"color": "#e07a5f", "hatch": "xx", "grain": 8},
    "Tuff Lapili": {"color": "#f2cc8f", "hatch": "//", "grain": 6},
    "Andesit / Beku": {"color": "#6c757d", "hatch": "++", "grain": 7},
    "Batugamping": {"color": "#a8dadc", "hatch": "oo", "grain": 4},
}

GRAIN_LABELS = {
    1: "Clay",
    2: "Silt",
    3: "VF Sand",
    4: "F Sand",
    5: "M Sand",
    6: "C Sand",
    7: "VC Sand",
    8: "Gravel/Breccia",
}

DEFAULT_LAYERS = pd.DataFrame(
    [
        {
            "Satuan": "Tuff Lapili",
            "Litologi": "Tuff Lapili",
            "Tebal": 2.5,
            "Satuan_Tebal": "m",
            "Kontak": "Tajam",
            "Deskripsi": "Abu-abu terang, fragmen litik andesit 0,5–2 cm, terpilah buruk.",
        },
        {
            "Satuan": "Breksi Vulkanik",
            "Litologi": "Breksi Vulkanik",
            "Tebal": 4.0,
            "Satuan_Tebal": "m",
            "Kontak": "Tidak Selaras",
            "Deskripsi": "Matriks tufaan, klastik menyudut-tanggung, kompak.",
        },
        {
            "Satuan": "Batupasir Tufaan",
            "Litologi": "Batupasir",
            "Tebal": 150.0,
            "Satuan_Tebal": "cm",
            "Kontak": "Berangsur",
            "Deskripsi": "Butir halus–sedang, laminasi sejajar tipis.",
        },
        {
            "Satuan": "Lava Andesit",
            "Litologi": "Andesit / Beku",
            "Tebal": 3.5,
            "Satuan_Tebal": "m",
            "Kontak": "Tajam",
            "Deskripsi": "Porfiritik, fenokris plagioklas, kekar kolom lemah.",
        },
    ]
)


def to_meters(value: float, unit: str) -> float:
    val = float(value or 0.0)
    return val / 100.0 if unit == "cm" else val


def get_paper_dims_cm(paper: str, orientation: str) -> tuple[float, float]:
    w_cm, h_cm = PAPER_SIZES_CM[paper]
    return (h_cm, w_cm) if orientation == "Landscape" else (w_cm, h_cm)


def calc_fit_scale_ratio(total_m: float, usable_h_cm: float) -> float:
    total_cm = max(total_m, 0.0) * 100.0
    return total_cm / max(usable_h_cm, 1.0)


def draw_contact_line(ax, x0: float, x1: float, y: float, contact_type: str):
    if contact_type == "Berangsur":
        ax.plot([x0, x1], [y, y], color="black", linestyle="--", linewidth=1.3, zorder=5)
    elif contact_type == "Tidak Selaras":
        xs = np.linspace(x0, x1, 80)
        amp = 0.08
        ys = y + amp * np.sin(2.0 * np.pi * (xs - x0) / max((x1 - x0) / 4.0, 1e-6))
        ax.plot(xs, ys, color="black", linestyle="-", linewidth=1.6, zorder=5)
    else:
        ax.plot([x0, x1], [y, y], color="black", linestyle="-", linewidth=1.4, zorder=5)


def build_composite_figure(
    df_layers: pd.DataFrame,
    header_cfg: dict,
    footer_cfg: dict,
    paper: str,
    orientation: str,
    mode: str,
    scale_mode: str,
    fixed_ratio: int,
    for_export: bool,
):
    w_cm, h_cm = get_paper_dims_cm(paper, orientation)
    fig_w = w_cm * INCH_PER_CM
    fig_h = h_cm * INCH_PER_CM

    if not for_export:
        max_preview_h = 24.0
        if fig_h > max_preview_h:
            ratio = max_preview_h / fig_h
            fig_w *= ratio
            fig_h = max_preview_h

    # Siapkan interval lapisan
    rows = []
    cum_m = 0.0
    for _, r in df_layers.iterrows():
        thick_m = max(to_meters(r.get("Tebal", 0.0), str(r.get("Satuan_Tebal", "m"))), 0.0)
        if thick_m <= 0:
            continue
        lith = str(r.get("Litologi", "Batupasir"))
        preset = LITHOLOGY_PRESETS.get(lith, LITHOLOGY_PRESETS["Batupasir"])
        y0 = cum_m
        y1 = cum_m + thick_m
        rows.append(
            {
                "satuan": str(r.get("Satuan", lith)),
                "lith": lith,
                "thick_m": thick_m,
                "y0": y0,
                "y1": y1,
                "contact": str(r.get("Kontak", "Tajam")),
                "desc": str(r.get("Deskripsi", "")),
                "color": preset["color"],
                "hatch": preset["hatch"],
                "grain": preset["grain"],
            }
        )
        cum_m = y1

    total_m = max(cum_m, 1.0)
    usable_h_cm = max(h_cm * 0.66, 5.0)

    if scale_mode == "Otomatis Pas 1 Lembar":
        eff_ratio = calc_fit_scale_ratio(total_m, usable_h_cm)
        scale_text = f"1 : {eff_ratio:,.0f}".replace(",", ".")
        y_top_limit = total_m
        overflow_note = ""
    else:
        eff_ratio = float(fixed_ratio)
        scale_text = f"1 : {fixed_ratio:,.0f}".replace(",", ".")
        capacity_m = (usable_h_cm * eff_ratio) / 100.0
        y_top_limit = max(total_m, capacity_m)
        if total_m > capacity_m:
            overflow_note = (
                f"Catatan: Total {total_m:.2f} m melebihi kapasitas 1 lembar {paper} "
                f"({capacity_m:.2f} m) pada skala {scale_text}."
            )
        else:
            overflow_note = ""

    fig = plt.figure(figsize=(fig_w, fig_h), facecolor="white")
    gs = GridSpec(
        3,
        4,
        figure=fig,
        height_ratios=[1.35, 7.65, 1.0],
        width_ratios=[0.9, 1.8, 1.2, 3.6],
        hspace=0.14,
        wspace=0.08,
    )

    # 1. HEADER (dapat diedit penuh)
    ax_hdr = fig.add_subplot(gs[0, :])
    ax_hdr.set_xlim(0, 100)
    ax_hdr.set_ylim(0, 10)
    ax_hdr.axis("off")
    ax_hdr.add_patch(Rectangle((0.5, 0.5), 99, 9, fill=False, edgecolor="black", linewidth=1.6))
    ax_hdr.plot([0.5, 99.5], [6.4, 6.4], color="black", linewidth=1.2)
    ax_hdr.plot([72, 72], [0.5, 9.5], color="black", linewidth=1.1)

    ax_hdr.text(2.0, 7.95, header_cfg["judul"], fontsize=12.5, fontweight="bold", va="center")
    ax_hdr.text(
        2.0,
        3.45,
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

    # 2. ISI (Tracks: Skala, Litologi & Grain Size, Kontak, Deskripsi)
    ax_scale = fig.add_subplot(gs[1, 0])
    ax_lith = fig.add_subplot(gs[1, 1])
    ax_contact = fig.add_subplot(gs[1, 2])
    ax_desc = fig.add_subplot(gs[1, 3])

    is_well_log = mode == "Log Pemboran (0 m ke bawah)"

    for ax in (ax_scale, ax_lith, ax_contact, ax_desc):
        ax.set_ylim(0, y_top_limit)
        if is_well_log:
            ax.invert_yaxis()

    ax_scale.set_xlim(0, 1)
    ax_scale.set_xticks([])
    ax_scale.set_ylabel("Kedalaman / Ketinggian (m)", fontsize=9.5, fontweight="bold")
    step_tick = max(round(y_top_limit / 10, 1), 0.5)
    ticks = np.arange(0, y_top_limit + step_tick * 0.5, step_tick)
    ax_scale.set_yticks(ticks)
    ax_scale.set_yticklabels([f"{t:.1f}" for t in ticks], fontsize=8)
    ax_scale.grid(axis="y", linestyle=":", alpha=0.5)

    ax_lith.set_xlim(0, 8.5)
    ax_lith.set_xticks([1, 3, 5, 7, 8])
    ax_lith.set_xticklabels(["Clay", "Silt", "Sand", "And", "Brx"], fontsize=7.5, fontweight="bold")
    ax_lith.set_yticks([])
    ax_lith.set_title("Litologi & Butir", fontsize=9.5, fontweight="bold")

    ax_contact.set_xlim(0, 1)
    ax_contact.set_xticks([])
    ax_contact.set_yticks([])
    ax_contact.set_title("Kontak", fontsize=9.5, fontweight="bold")

    ax_desc.set_xlim(0, 10)
    ax_desc.set_xticks([])
    ax_desc.set_yticks([])
    ax_desc.set_title("Deskripsi Satuan", fontsize=9.5, fontweight="bold")

    for item in rows:
        y0, y1 = item["y0"], item["y1"]
        h = y1 - y0
        y_low = min(y0, y1)

        # Blok litologi selebar ukuran butir
        rect = Rectangle(
            (0.0, y_low),
            item["grain"],
            h,
            facecolor=item["color"],
            edgecolor="black",
            linewidth=1.0,
            hatch=item["hatch"],
            zorder=2,
        )
        ax_lith.add_patch(rect)

        # Garis kontak di track kontak & batas bawah blok
        draw_contact_line(ax_lith, 0.0, item["grain"], y0, item["contact"])
        draw_contact_line(ax_contact, 0.05, 0.95, y0, item["contact"])
        ax_contact.text(0.5, y0 + h * 0.5, item["contact"], fontsize=7.2, ha="center", va="center", rotation=0)

        # Kotak & teks deskripsi
        ax_desc.add_patch(
            Rectangle((0.0, y_low), 10.0, h, fill=False, edgecolor="#888888", linewidth=0.7)
        )
        label_txt = f"{item['satuan']} ({item['thick_m']:.2f} m) — {item['desc']}"
        ax_desc.text(
            0.35,
            y0 + h * 0.5,
            label_txt,
            fontsize=8.0,
            va="center",
            ha="left",
            wrap=True,
        )

    # 3. FOOTER (dapat diedit penuh)
    ax_ftr = fig.add_subplot(gs[2, :])
    ax_ftr.set_xlim(0, 100)
    ax_ftr.set_ylim(0, 10)
    ax_ftr.axis("off")
    ax_ftr.add_patch(Rectangle((0.5, 0.5), 99, 9, fill=False, edgecolor="black", linewidth=1.2))
    ax_ftr.text(2.0, 6.3, f"Keterangan / Footer: {footer_cfg['catatan_footer']}", fontsize=8.5, va="center")
    ax_ftr.text(2.0, 2.7, footer_cfg["kredit_footer"], fontsize=8.0, color="#444444", va="center")

    fig.subplots_adjust(left=0.07, right=0.98, top=0.97, bottom=0.03)
    return fig, overflow_note


# --- PANEL EDIT HEADER ---
with st.expander("📝 Edit Header Log", expanded=True):
    h1, h2 = st.columns(2)
    with h1:
        hdr_judul = st.text_input("Judul Log", value="Kolom Stratigrafi Komposit — Gunung Manglayang", key="log_hdr_judul")
        hdr_lokasi = st.text_input("Lokasi", value="Sindangsari / Sukasari, Sumedang & Bandung", key="log_hdr_lokasi")
        hdr_koordinat = st.text_input("Koordinat / Datum", value="WGS 1984 UTM Zone 48S", key="log_hdr_coord")
    with h2:
        hdr_penyusun = st.text_input("Penyusun / Tim", value="Kelompok A6 TIMD 2025 — Irfan HMG 23", key="log_hdr_author")
        hdr_tanggal = st.text_input("Tanggal", value="2027-01-01", key="log_hdr_date")
        hdr_catatan = st.text_input("Catatan Header", value="Rekonstruksi urutan satuan lapangan", key="log_hdr_notes")

# --- PANEL PENGATURAN KERTAS & SKALA ---
with st.container(border=True):
    st.subheader("Pengaturan Kertas & Skala")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        paper_size = st.selectbox("Ukuran Kertas", options=["A0", "A1", "A2", "A3", "A4"], index=3, key="log_paper")
    with c2:
        orientation = st.radio("Orientasi", options=["Portrait", "Landscape"], horizontal=True, key="log_orient")
    with c3:
        log_mode = st.selectbox(
            "Mode Log",
            options=["Kolom Stratigrafi (bawah ke atas)", "Log Pemboran (0 m ke bawah)"],
            key="log_mode",
        )
    with c4:
        scale_mode = st.radio("Mode Skala", options=["Otomatis Pas 1 Lembar", "Skala Terkunci"], key="log_scale_mode")

    if scale_mode == "Skala Terkunci":
        fixed_ratio = st.number_input("Rasio Skala (1 : N)", min_value=10, max_value=5000, value=100, step=10, key="log_ratio")
    else:
        fixed_ratio = 100

# --- PANEL EDIT ISI (TABEL LAPISAN) ---
with st.container(border=True):
    st.subheader("Edit Isi Lapisan Litologi")
    up_csv = st.file_uploader("Unggah CSV lapisan (opsional)", type=["csv"], key="log_csv_up")
    if up_csv is not None:
        st.session_state["log_layers_df"] = pd.read_csv(up_csv)

    if "log_layers_df" not in st.session_state:
        st.session_state["log_layers_df"] = DEFAULT_LAYERS.copy()

    edited_df = st.data_editor(
        st.session_state["log_layers_df"],
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Litologi": st.column_config.SelectboxColumn(
                "Litologi",
                options=list(LITHOLOGY_PRESETS.keys()),
                required=True,
            ),
            "Satuan_Tebal": st.column_config.SelectboxColumn(
                "Satuan",
                options=["m", "cm"],
                required=True,
            ),
            "Kontak": st.column_config.SelectboxColumn(
                "Kontak",
                options=["Tajam", "Berangsur", "Tidak Selaras"],
                required=True,
            ),
        },
        key="log_layers_editor",
    )
    st.session_state["log_layers_df"] = edited_df

# --- PANEL EDIT FOOTER ---
with st.expander("🧾 Edit Footer Log", expanded=False):
    f1, f2 = st.columns(2)
    with f1:
        ftr_catatan = st.text_input(
            "Catatan / Legenda Footer",
            value="Lebar blok mengikuti skala ukuran butir Wentworth; cetak skala 100% (Actual Size).",
            key="log_ftr_notes",
        )
    with f2:
        ftr_kredit = st.text_input(
            "Kredit Footer",
            value="App ini dibuat Oleh Kelompok A6 TIMD 2025 - Modify & ditambahkan by Irfan HMG 23",
            key="log_ftr_credit",
        )

header_payload = {
    "judul": hdr_judul,
    "lokasi": hdr_lokasi,
    "koordinat": hdr_koordinat,
    "penyusun": hdr_penyusun,
    "tanggal": hdr_tanggal,
    "catatan": hdr_catatan,
}
footer_payload = {
    "catatan_footer": ftr_catatan,
    "kredit_footer": ftr_kredit,
}

# --- RENDER & EKSPOR ---
fig, overflow_msg = build_composite_figure(
    df_layers=edited_df,
    header_cfg=header_payload,
    footer_cfg=footer_payload,
    paper=paper_size,
    orientation=orientation,
    mode=log_mode,
    scale_mode=scale_mode,
    fixed_ratio=int(fixed_ratio),
    for_export=True,
)

if overflow_msg:
    st.warning(overflow_msg)

with st.container(border=True):
    st.subheader("Pratinjau Kolom Litologi")
    st.pyplot(fig, use_container_width=True)

    # Unduh CSV isi
    csv_bytes = edited_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh Data Lapisan (CSV)",
        data=csv_bytes,
        file_name="litologi_log_layers.csv",
        mime="text/csv",
        key="log_dl_csv",
    )

    # Unduh PDF (wajib untuk A0 & A1; tersedia juga untuk A2–A4)
    pdf_buf = io.BytesIO()
    fig.savefig(pdf_buf, format="pdf", facecolor="white")
    pdf_buf.seek(0)
    st.download_button(
        f"Unduh {paper_size} (PDF — Vektor Presisi)",
        data=pdf_buf.getvalue(),
        file_name=f"litologi_log_{paper_size}.pdf",
        mime="application/pdf",
        key=f"log_dl_pdf_{paper_size}",
    )

    if paper_size in ("A2", "A3", "A4"):
        png_buf = io.BytesIO()
        fig.savefig(png_buf, format="png", dpi=300, facecolor="white")
        png_buf.seek(0)
        st.download_button(
            f"Unduh {paper_size} (PNG 300 DPI)",
            data=png_buf.getvalue(),
            file_name=f"litologi_log_{paper_size}.png",
            mime="image/png",
            key=f"log_dl_png_{paper_size}",
        )
    else:
        st.caption(
            f"Ukuran **{paper_size}** otomatis diekspor sebagai **PDF vektor** agar skala cetak presisi dan tidak membebani memori."
        )

plt.close(fig)
