import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Persentase Batuan (QAPF)", page_icon="🪨", layout="wide")
st.title("🪨 Persentase Batuan — Diagram Terner QAPF")
st.caption("Masukkan persentase Quartz (Q), Plagioclase (P), dan Alkali Feldspar / K-Feldspar (Af) untuk plotting QAPF.")

SQRT3_2 = np.sqrt(3.0) / 2.0


def qapf_to_xy(q, af, p):
    total = q + af + p
    if total <= 0:
        return 0.5, SQRT3_2 / 3.0
    qn, an, pn = q / total, af / total, p / total
    x = pn + 0.5 * qn
    y = SQRT3_2 * qn
    return x, y


def draw_qapf_base(ax, show_guides=True, q_val=None, af_val=None, p_val=None):
    # Segitiga utama (Af kiri bawah [0,0], P kanan bawah [1,0], Q atas [0.5, sqrt(3)/2])
    tri_x = [0.0, 1.0, 0.5, 0.0]
    tri_y = [0.0, 0.0, SQRT3_2, 0.0]
    ax.plot(tri_x, tri_y, color="black", linewidth=2.0)

    # Garis horizontal Q = 60% dan Q = 20% (batas lapangan vulkanik QAPF standar)
    for q_pct in [20, 60]:
        q_frac = q_pct / 100.0
        y_line = SQRT3_2 * q_frac
        x_left = 0.5 * q_frac
        x_right = 1.0 - 0.5 * q_frac
        ax.plot([x_left, x_right], [y_line, y_line], color="black", linewidth=1.3)

    # Garis pembagi Af / P (rasio P/(P+Af) = 0.10, 0.35, 0.65, 0.90) pada zona Q <= 60%
    ratios = [0.10, 0.35, 0.65, 0.90]
    for r in ratios:
        # Di dasar (Q=0): x = r, y = 0
        # Di batas Q=60%: x = 0.5*0.6 + r*(1-0.6) = 0.3 + 0.4*r, y = 0.6*SQRT3_2
        x0, y0 = r, 0.0
        x1, y1 = 0.3 + 0.4 * r, 0.6 * SQRT3_2
        ax.plot([x0, x1], [y0, y1], color="black", linewidth=1.2)

    # Garis pemisah Trachyte / Quartz trachyte & Latite / Quartz latite (sekitar Q = 8% pada zona A/P)
    q_sub = 0.08
    y_sub = SQRT3_2 * q_sub
    x_sub_l = 0.5 * q_sub + 0.10 * (1.0 - q_sub)
    x_sub_r = 0.5 * q_sub + 0.90 * (1.0 - q_sub)
    ax.plot([x_sub_l, x_sub_r], [y_sub, y_sub], color="black", linewidth=1.0)

    # Tick marks 10% di ketiga sisi
    for t in range(10, 100, 10):
        f = t / 100.0
        # Sisi kiri (Q naik dari Af ke Q)
        xl, yl = 0.5 * f, SQRT3_2 * f
        ax.plot([xl, xl - 0.015], [yl, yl + 0.008], color="black", linewidth=0.9)
        ax.text(xl - 0.022, yl, f"{t}", fontsize=8.5, ha="right", va="center")

        # Sisi kanan (P naik dari Q ke P -> label dari atas 10..90)
        xr, yr = 1.0 - 0.5 * f, SQRT3_2 * (1.0 - f)
        ax.plot([xr, xr + 0.015], [yr, yr + 0.008], color="black", linewidth=0.9)
        ax.text(xr + 0.022, yr, f"{t}", fontsize=8.5, ha="left", va="center")

        # Sisi bawah (P naik dari Af ke P)
        xb = f
        ax.plot([xb, xb], [0.0, -0.018], color="black", linewidth=0.9)
        ax.text(xb, -0.035, f"{100 - t}", fontsize=8.5, ha="center", va="top")

    # Label sudut
    ax.text(0.5, SQRT3_2 + 0.055, "Quartz (Q)", fontsize=12, fontweight="bold", ha="center", va="bottom")
    ax.text(-0.02, -0.075, "K-Feldspar (Af)", fontsize=11, fontweight="bold", ha="center", va="top")
    ax.text(1.02, -0.075, "Plagioclase (P)", fontsize=11, fontweight="bold", ha="center", va="top")

    # Label bidang utama
    ax.text(0.50, SQRT3_2 * 0.40, "Monzo-rhyolite", fontsize=8.5, ha="center", va="center")
    ax.text(0.27, SQRT3_2 * 0.40, "Syeno-rhyolite", fontsize=8.5, ha="center", va="center")
    ax.text(0.73, SQRT3_2 * 0.40, "Dacite", fontsize=8.5, ha="center", va="center")
    ax.text(0.50, SQRT3_2 * 0.14, "Quartz latite", fontsize=8.5, ha="center", va="center")
    ax.text(0.25, SQRT3_2 * 0.14, "Quartz trachyte", fontsize=8.5, ha="center", va="center")
    ax.text(0.76, SQRT3_2 * 0.14, "Basalt / Andesite", fontsize=8.5, ha="center", va="center")
    ax.text(0.50, SQRT3_2 * 0.04, "Latite", fontsize=8, ha="center", va="center")
    ax.text(0.24, SQRT3_2 * 0.04, "Trachyte", fontsize=8, ha="center", va="center")

    # Garis proyeksi merah mirip gambar contoh jika diaktifkan
    if show_guides and q_val is not None and af_val is not None and p_val is not None:
        total = q_val + af_val + p_val
        if total > 0:
            qn, an, pn = q_val / total, af_val / total, p_val / total
            px, py = qapf_to_xy(q_val, af_val, p_val)

            # Garis iso-Q horizontal
            ax.plot([0.5 * qn, 1.0 - 0.5 * qn], [py, py], color="#b22222", linewidth=1.4, linestyle="-")
            # Garis proyeksi ke sisi kiri (Af-Q)
            ax.plot([0.5 * qn, px], [SQRT3_2 * qn, py], color="#b22222", linewidth=1.4, linestyle="-")
            # Garis proyeksi ke sisi kanan (Q-P)
            ax.plot([1.0 - 0.5 * qn, px], [SQRT3_2 * qn, py], color="#b22222", linewidth=1.4, linestyle="-")

    ax.set_xlim(-0.12, 1.12)
    ax.set_ylim(-0.13, SQRT3_2 + 0.12)
    ax.set_aspect("equal")
    ax.axis("off")


st.subheader("Input Persentase Q, P, dan Af")

c1, c2, c3, c4 = st.columns([1, 1, 1, 1.2])
with c1:
    q_val = st.number_input("Q (Quartz %)", min_value=0.0, max_value=100.0, value=15.0, step=0.5, key="rock_q_val")
with c2:
    p_val = st.number_input("P (Plagioclase %)", min_value=0.0, max_value=100.0, value=65.0, step=0.5, key="rock_p_val")
with c3:
    af_val = st.number_input("Af (K-Feldspar %)", min_value=0.0, max_value=100.0, value=20.0, step=0.5, key="rock_af_val")
with c4:
    sample_label = st.text_input("Label Sampel", value="ST-01", key="rock_sample_label")
    point_color = st.color_picker("Warna Titik Plot", value="#00e600", key="rock_point_color")

show_guides = st.checkbox("Tampilkan garis proyeksi merah", value=True, key="rock_show_guides")
auto_norm = st.checkbox("Normalisasi otomatis ke 100% jika total ≠ 100", value=True, key="rock_auto_norm")

total = q_val + p_val + af_val
if total <= 0:
    st.warning("Total Q + P + Af harus lebih dari 0.")
    st.stop()

if auto_norm and not np.isclose(total, 100.0):
    q_plot, p_plot, af_plot = (q_val / total) * 100.0, (p_val / total) * 100.0, (af_val / total) * 100.0
    st.info(f"Total awal {total:.2f}% dinormalisasi ke 100%: Q={q_plot:.1f}%, P={p_plot:.1f}%, Af={af_plot:.1f}%.")
else:
    q_plot, p_plot, af_plot = q_val, p_val, af_val

col_left, col_right = st.columns([1.4, 0.8])

with col_left:
    fig, ax = plt.subplots(figsize=(7.5, 7.2))
    draw_qapf_base(ax, show_guides=show_guides, q_val=q_plot, af_val=af_plot, p_val=p_plot)

    px, py = qapf_to_xy(q_plot, af_plot, p_plot)
    ax.scatter([px], [py], s=140, color=point_color, edgecolors="black", linewidth=1.0, zorder=6)
    ax.text(px, py + 0.03, sample_label, fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=7)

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

with col_right:
    st.subheader("Rekap Komposisi")
    summary_df = pd.DataFrame(
        {
            "Komponen": ["Quartz (Q)", "Plagioclase (P)", "K-Feldspar (Af)"],
            "Input": [q_val, p_val, af_val],
            "Ternormalisasi (%)": [
                (q_val / total) * 100.0,
                (p_val / total) * 100.0,
                (af_val / total) * 100.0,
            ],
        }
    ).round(2)
    st.dataframe(summary_df, width="stretch", key="rock_qapf_table")
    st.metric("Total Input", f"{total:g}")

    csv_out = summary_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh Rekap (CSV)",
        data=csv_out,
        file_name=f"qapf_{sample_label.replace(' ', '_')}.csv",
        mime="text/csv",
        key="rock_qapf_csv",
    )
