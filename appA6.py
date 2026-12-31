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
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧭 Analisis Geologi — Project A6")
st.markdown("Pilih modul analisis di bawah ini:")

col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.subheader("🌹 Rose Diagram")
        st.write("Analisis orientasi strike & dip serta ekspor PNG/CSV.")
        st.page_link("pages/1_Rose_Diagram.py", label="Buka Rose Diagram", icon="🌹")

with col2:
    with st.container(border=True):
        st.subheader("🪨 Persentase Batuan")
        st.write("Perhitungan komposisi batuan/mineral dengan grafik Bar/Pie.")
        st.page_link("pages/2_Persentase_Batuan.py", label="Buka Persentase Batuan", icon="🪨")
