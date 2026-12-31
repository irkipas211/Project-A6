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
        .footer-spacer {
            height: 6rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧭 Analisis Geologi — Project A6")
st.caption("Ini Beranda yeee")
st.markdown("Pilih modul analisis di bawah ini:")

col1, col2, col3 = st.columns(3)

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
            "Batuan Beku, Sedimen, dan Piroklastik serta unduhan hasil."
        )
        st.page_link("pages/2_Persentase_Batuan.py", label="Buka Persentase Batuan", icon="🪨")

with col3:
    with st.container(border=True):
        st.subheader("🧱 Litologi Log")
        st.write(
            "Susun **kolom stratigrafi / log pemboran komposit** dengan header, isi, "
            "dan footer yang bisa diedit, skala kertas A0–A4, serta ekspor PDF/PNG."
        )
        st.page_link("pages/3_Litologi_Log.py", label="Buka Litologi Log", icon="🧱")

st.markdown('<div class="footer-spacer"></div>', unsafe_allow_html=True)
st.info("Jika Mau Request DM ajah Ig @ir.kipas21")

st.divider()
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 0.875rem;'>"
    "App ini dibuat Oleh Kelompok A6 TIMD 2025 - Modify &amp; ditambahkan by Irfan HMG 23"
    "</p>",
    unsafe_allow_html=True,
)
