import streamlit as st

st.set_page_config(
    page_title="Analisis Geologi - Project A6",
    page_icon="🧭",
    layout="wide",
)

st.title("🧭 Analisis Geologi — Project A6")
st.markdown(
    "Selamat datang di aplikasi analisis geologi. Pilih modul yang ingin digunakan di bawah ini "
    "atau melalui menu **sidebar** di sebelah kiri."
)

st.markdown("---")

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

st.markdown("---")
st.caption("Tips: Jika menu navigasi di kiri terlipat (terutama saat dibuka lewat HP), tekan ikon panah/garis di pojok kiri atas.")
