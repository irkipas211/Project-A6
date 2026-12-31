import streamlit as st

st.set_page_config(
    page_title="Analisis Geologi - Project A6",
    page_icon="🧭",
    layout="wide",
)

# Sembunyikan hanya daftar halaman bawaan di sidebar (bukan seluruh sidebar)
st.markdown(
    """
    <style>
        [data-testid="stSidebarNav"] { display: none; }
        .request-note-wrap {
            display: flex;
            justify-content: center;
            margin-top: 2.25rem;
            margin-bottom: 1.5rem;
        }
        .request-note-box {
            display: inline-block;
            padding: 0.45rem 0.95rem;
            border-radius: 999px;
            border: 1px solid rgba(128, 128, 128, 0.35);
            background-color: var(--secondary-background-color, rgba(128, 128, 128, 0.12));
            color: var(--text-color, inherit);
            font-size: 0.85rem;
            text-align: center;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧭 Analisis Geologi — Project A6")
st.caption("Ini Beranda yeee")
st.markdown("Pilih modul analisis di bawah ini:")

col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.subheader("🌹 Rose Diagram")
        st.write(
            "Buat diagram mawar (Rose Diagram) dari data **strike & dip** (minimal 25 data). "
            "Mendukung input manual atau CSV, gradasi rata-rata dip, label sudut (0°–360°) "
            "atau mata angin (N, E, S, W), serta ekspor PNG/CSV."
        )
        st.page_link("pages/1_Rose_Diagram.py", label="Buka Rose Diagram", icon="🌹")

with col2:
    with st.container(border=True):
        st.subheader("🪨 Persentase Batuan")
        st.write(
            "Hitung dan visualisasikan **komposisi/persentase batuan atau mineral** "
            "dari tabel manual maupun unggahan file CSV. Tersedia pilihan grafik "
            "Bar Chart / Pie Chart serta unduhan hasil PNG/CSV."
        )
        st.page_link("pages/2_Persentase_Batuan.py", label="Buka Persentase Batuan", icon="🪨")

st.markdown(
    """
    <div class="request-note-wrap">
        <div class="request-note-box">Jika Mau Request DM ajah Ig @ir.kipas21</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 0.875rem;'>"
    "App ini dibuat Oleh Kelompok A6 TIMD 2025 - Modify &amp; ditambahkan by Irfan HMG 23"
    "</p>",
    unsafe_allow_html=True,
)
