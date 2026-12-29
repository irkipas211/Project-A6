import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.title("Persentase Batuan")
st.caption("Hitung dan visualisasikan komposisi/persentase batuan atau mineral.")

mode = st.radio(
    "Mode input data",
    options=["Input manual (persen / jumlah)", "Upload CSV"],
    horizontal=True,
    key="rock_input_mode",
)

df = None

if mode == "Input manual (persen / jumlah)":
    default_df = pd.DataFrame(
        {
            "Komponen": ["Fenokris Plagioklas", "Piroksen", "Massa Dasar Gelas", "Oksida Besi"],
            "Nilai": [35.0, 15.0, 45.0, 5.0],
        }
    )
    df = st.data_editor(
        default_df,
        num_rows="dynamic",
        use_container_width=True,
        key="rock_manual_editor",
    )
    komponen_col = "Komponen"
    nilai_col = "Nilai"
else:
    uploaded = st.file_uploader(
        "Upload file CSV",
        type=["csv"],
        key="rock_csv_uploader",
    )
    if uploaded is not None:
        raw_df = pd.read_csv(uploaded)
        st.dataframe(raw_df, use_container_width=True, key="rock_csv_preview")

        cols = raw_df.columns.tolist()
        num_cols = raw_df.select_dtypes(include="number").columns.tolist()
        if len(cols) >= 2 and num_cols:
            komponen_col = st.selectbox(
                "Kolom nama komponen / litologi",
                options=cols,
                key="rock_col_name",
            )
            nilai_col = st.selectbox(
                "Kolom nilai / jumlah",
                options=num_cols,
                key="rock_col_value",
            )
            df = raw_df[[komponen_col, nilai_col]].copy()

if df is not None and not df.empty:
    clean = df.copy()
    clean[nilai_col] = pd.to_numeric(clean[nilai_col], errors="coerce").fillna(0.0)
    clean = clean[clean[nilai_col] >= 0]
    total = float(clean[nilai_col].sum())

    if total > 0:
        clean["Persentase (%)"] = (clean[nilai_col] / total) * 100.0

        col_tbl, col_chart = st.columns([1, 1.2])
        with col_tbl:
            st.subheader("Rekap Persentase")
            st.dataframe(
                clean[[komponen_col, nilai_col, "Persentase (%)"]].round(2),
                use_container_width=True,
                key="rock_summary_table",
            )
            st.metric("Total Nilai Awal", f"{total:g}")

        with col_chart:
            chart_type = st.selectbox(
                "Jenis grafik",
                options=["Bar Chart", "Pie Chart"],
                key="rock_chart_type",
            )
            fig, ax = plt.subplots(figsize=(6, 4))
            labels = clean[komponen_col].astype(str).tolist()
            vals = clean["Persentase (%)"].tolist()

            if chart_type == "Bar Chart":
                y_pos = np.arange(len(labels))
                ax.barh(y_pos, vals)
                ax.set_yticks(y_pos)
                ax.set_yticklabels(labels)
                ax.invert_yaxis()
                ax.set_xlabel("Persentase (%)")
                ax.set_xlim(0, max(vals) * 1.15 if vals else 100)
            else:
                ax.pie(vals, labels=labels, autopct="%1.1f%%", startangle=90)
                ax.axis("equal")

            plt.tight_layout()
            st.pyplot(fig, key="rock_matplotlib_chart")

            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=300, bbox_inches="tight")
            st.download_button(
                "Unduh Grafik (PNG)",
                data=buf.getvalue(),
                file_name="persentase_batuan.png",
                mime="image/png",
                key="rock_download_png",
            )
            plt.close(fig)

        csv_out = clean.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Unduh Rekap (CSV)",
            data=csv_out,
            file_name="persentase_batuan.csv",
            mime="text/csv",
            key="rock_download_csv",
        )
    else:
        st.warning("Jumlah nilai harus lebih dari 0 untuk menghitung persentase.")
