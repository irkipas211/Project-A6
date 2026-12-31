import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import io

# Konfigurasi halaman
st.set_page_config(page_title="Rose Diagram Generator", page_icon="🌹", layout="wide")
st.title("🌹 Rose Diagram Generator")
st.markdown("**Input data strike dan dip (minimal 25 data masing-masing) untuk menghasilkan Rose Diagram**")

# Sidebar
st.sidebar.header("📊 Input Data")

# Nama diagram & opsi teks bin pada judul
diagram_name = st.sidebar.text_input("Masukkan nama diagram (opsional):", value="Rose Diagram")
show_bin_title = st.sidebar.checkbox("Tampilkan keterangan (Bin: ...°) pada judul", value=True)

# Ukuran bin
bin_size = st.sidebar.number_input(
    "Nilai Batang Diagram(derajat)",
    min_value=1, max_value=90, value=10, step=1,
    help="Lebar tiap batang pada diagram dalam derajat"
)

# Batas lingkaran maksimum
max_scale = st.sidebar.number_input(
    "Batas Lingkaran Maksimum (0 = Otomatis)",
    min_value=0, max_value=200, value=0, step=2,
    help="Isi 0 untuk otomatis, atau isi angka tetap (misal: 10) agar skala lingkaran beberapa diagram seragam"
)

# Daftar lengkap pilihan warna tunggal & gradasi
SOLID_COLORS = {
    "Biru (Blue)": "#0000FF",
    "Merah (Red)": "#FF0000",
    "Hijau (Green)": "#008000",
    "Kuning (Yellow)": "#FFD700",
    "Oranye (Orange)": "#FF8C00",
    "Ungu (Purple)": "#800080",
    "Cyan / Biru Muda": "#00CED1",
    "Magenta / Pink": "#FF1493",
    "Biru Dongker (Navy)": "#000080",
    "Hijau Tosca (Teal)": "#008080",
    "Merah Marun (Maroon)": "#800000",
    "Cokelat (Brown)": "#8B4513",
    "Abu-abu (Gray)": "#808080",
    "Hitam (Black)": "#000000",
    "Custom (Pilih Bebas)": "custom"
}

COLORMAP_OPTIONS = [
    'viridis', 'plasma', 'inferno', 'magma', 'cividis',
    'coolwarm', 'turbo', 'jet', 'rainbow', 'Spectral',
    'RdYlGn', 'RdYlBu', 'PiYG', 'PRGn', 'BrBG',
    'Blues', 'Greens', 'Reds', 'Oranges', 'Purples',
    'YlOrRd', 'YlGnBu', 'BuPu', 'GnBu',
    'green_red', 'red_green'
]

# Mode warna
color_mode = st.sidebar.radio(
    "Mode Warna Diagram",
    options=["Otomatis (Gradasi Dip / 1 Warna jika Dip sama)", "1 Warna (Solid)"],
    index=0
)

if color_mode == "1 Warna (Solid)":
    colormap_choice = "viridis"
    selected_color_label = st.sidebar.selectbox("Pilih Warna Diagram", options=list(SOLID_COLORS.keys()), index=0)
    if SOLID_COLORS[selected_color_label] == "custom":
        solid_color = st.sidebar.color_picker("Pilih Warna Bebas:", value="#0000FF")
    else:
        solid_color = SOLID_COLORS[selected_color_label]
else:
    colormap_choice = st.sidebar.selectbox("Pilih Color Map (Gradasi Dip)", options=COLORMAP_OPTIONS, index=0)
    selected_color_label = st.sidebar.selectbox(
        "Pilih Warna Tunggal (jika tidak ada perbedaan Dip)",
        options=list(SOLID_COLORS.keys()),
        index=0
    )
    if SOLID_COLORS[selected_color_label] == "custom":
        solid_color = st.sidebar.color_picker("Pilih Warna Bebas:", value="#0000FF")
    else:
        solid_color = SOLID_COLORS[selected_color_label]

# Pilihan format label arah (Sudut atau Mata Angin)
label_mode = st.sidebar.radio(
    "Format Label Arah",
    options=["Sudut (0° - 360°)", "Mata Angin (N, E, S, W)"],
    index=0
)

# Posisi angka skala lingkaran lurus pada salah satu sumbu mata angin
RLABEL_POSITIONS = {
    "N (0° - Lurus Atas)": 0,
    "E (90° - Lurus Kanan)": 90,
    "S (180° - Lurus Bawah)": 180,
    "W (270° - Lurus Kiri)": 270
}
rlabel_choice = st.sidebar.selectbox(
    "Posisi Angka Lingkaran",
    options=list(RLABEL_POSITIONS.keys()),
    index=0,
    help="Menempatkan angka lingkaran lurus di sumbu tengah mata angin (tidak serong)"
)
rlabel_angle = RLABEL_POSITIONS[rlabel_choice]

# Upload CSV
uploaded_file = st.sidebar.file_uploader("📂 Upload CSV (format: Strike/Dip dalam satu kolom)", type="csv", help="File CSV harus memiliki kolom 'Strike' dan 'Dip'")

# Input Strike dan Dip manual
strike_input = st.sidebar.text_area("Masukkan nilai strike (pisahkan dengan koma atau baris baru):", height=150)
dip_input = st.sidebar.text_area("Masukkan nilai dip (pisahkan dengan koma atau baris baru):", height=150)

# Tombol generate
generate_button = st.sidebar.button("🚀 Generate Diagram", type="primary")

# Fungsi parse input
def parse_input(text):
    if not text.strip():
        return []
    cleaned = text.replace('\n', ',').replace(' ', '')
    return [float(x) for x in cleaned.split(',') if x.strip()]

# Fungsi generate rose diagram
def generate_rose_diagram(strikes, dips, diagram_name, show_bin_title, bin_deg, cmap_name, label_mode, max_scale, color_mode, solid_color, rlabel_angle):
    strikes = np.array(strikes) % 360
    dips = np.array(dips)
    
    az = strikes % 180
    dips_folded = dips
    
    az_full = np.concatenate([az, az + 180])
    dips_full = np.concatenate([dips_folded, dips_folded])
    
    bins = np.arange(0, 360 + bin_deg, bin_deg)
    bin_centers = (bins[:-1] + bins[1:]) / 2.0
    theta = np.deg2rad(bin_centers)
    width = np.deg2rad(bin_deg)
    
    counts = np.zeros(len(bin_centers))
    dip_means = np.zeros(len(bin_centers))
    
    for i in range(len(bin_centers)):
        idx = (az_full >= bins[i]) & (az_full < bins[i+1])
        counts[i] = np.sum(idx)
        dip_means[i] = np.mean(dips_full[idx]) if counts[i] > 0 else 0
    
    # Cek apakah ada perbedaan nilai dip pada bin yang terisi data
    valid_dips = dip_means[counts > 0]
    has_dip_variation = len(valid_dips) > 0 and (np.max(valid_dips) - np.min(valid_dips) > 1e-9)
    use_solid = (color_mode == "1 Warna (Solid)") or (not has_dip_variation)
    
    fig = plt.figure(figsize=(10, 10))
    ax = fig.add_subplot(111, polar=True)
    ax.set_theta_zero_location('N')
    ax.set_theta_direction(-1)
    
    if use_solid:
        ax.bar(theta, counts, width=width, bottom=0, edgecolor='k', color=solid_color)
    else:
        if cmap_name == 'green_red':
            cmap = mcolors.LinearSegmentedColormap.from_list("green_red", ["green", "yellow", "red"])
        elif cmap_name == 'red_green':
            cmap = mcolors.LinearSegmentedColormap.from_list("red_green", ["red", "yellow", "green"])
        else:
            cmap = plt.get_cmap(cmap_name)
        
        dip_min = np.min(valid_dips)
        dip_max = np.max(valid_dips)
        norm = mcolors.Normalize(vmin=dip_min, vmax=dip_max)
        
        ax.bar(theta, counts, width=width, bottom=0, edgecolor='k', color=cmap(norm(dip_means)))
        
        sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax, pad=0.1)
        cbar.set_label('Average Dip (°)', fontsize=12)
    
    # Pengaturan tampilan label sudut vs mata angin
    if label_mode == "Mata Angin (N, E, S, W)":
        ax.set_thetagrids([0, 90, 180, 270], labels=['N', 'E', 'S', 'W'], fontsize=26, fontweight='bold')
        ax.set_xticks(np.deg2rad(np.arange(0, 360, 10)), minor=True)
        ax.tick_params(axis='x', which='major', top=True, bottom=False, direction='out', length=8, width=1.5, labelsize=26, pad=10)
        ax.tick_params(axis='x', which='minor', top=True, bottom=False, direction='in', length=5, width=0.9)
        ax.xaxis.grid(False)
        ax.yaxis.grid(True, color='black', linewidth=0.6)
        
        rmax = max_scale if max_scale > 0 else counts.max()
        if rmax > 0:
            ax.set_rlim(0, rmax)
            step = max(1, int(np.ceil(rmax / 6)))
            if step % 2 != 0 and rmax >= 4:
                step += 1
            ax.set_rticks(np.arange(step, rmax, step))
    else:
        ax.tick_params(axis='x', labelsize=14)
        if max_scale > 0:
            ax.set_rlim(0, max_scale)
    
    # Meluruskan angka skala lingkaran tanpa warna latar belakang
    ax.set_rlabel_position(rlabel_angle)
    ax.tick_params(axis='y', labelsize=14)
    for label in ax.get_yticklabels():
        label.set_rotation(0)
        label.set_horizontalalignment('center')
        label.set_verticalalignment('center')
        label.set_fontweight('bold')
        label.set_fontsize(14)
        label.set_zorder(10)
    
    title_text = f'{diagram_name} (Bin: {bin_deg}°)'.strip() if show_bin_title else diagram_name
    ax.set_title(title_text, fontsize=18, fontweight='bold', pad=35)
    
    return fig

# Main content
if generate_button:
    # Jika CSV diupload, baca data dari CSV
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)

            if 'Strike/Dip' not in df.columns:
                st.error("❌ CSV harus memiliki kolom 'Strike/Dip'")
                strikes, dips = [], []
            else:
                split_sd = df['Strike/Dip'].astype(str).str.split('/', expand=True)

                if split_sd.shape[1] != 2:
                    st.error("❌ Format harus Strike/Dip (contoh: 213/45)")
                    strikes, dips = [], []
                else:
                    df['Strike'] = pd.to_numeric(split_sd[0], errors='coerce')
                    df['Dip'] = pd.to_numeric(split_sd[1], errors='coerce')

                    df_complete = df.dropna(subset=['Strike', 'Dip'])

                    strikes = df_complete['Strike'].tolist()
                    dips = df_complete['Dip'].tolist()
        except Exception as e:
            st.error(f"❌ Gagal membaca CSV: {e}")
            strikes, dips = [], []
    else:
        strikes = parse_input(strike_input)
        dips = parse_input(dip_input)
    
    errors = []
    if len(strikes) == 0:
        errors.append("❌ Data strike tidak boleh kosong")
    elif len(strikes) < 25:
        errors.append(f"❌ Data strike minimal 25, saat ini hanya {len(strikes)} data")
    
    if len(dips) == 0:
        errors.append("❌ Data dip tidak boleh kosong")
    elif len(dips) < 25:
        errors.append(f"❌ Data dip minimal 25, saat ini hanya {len(dips)} data")
    
    if len(strikes) != len(dips):
        errors.append(f"❌ Jumlah data strike ({len(strikes)}) dan dip ({len(dips)}) harus sama")
    
    if errors:
        for error in errors:
            st.error(error)
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Jumlah Data Strike", len(strikes))
        col2.metric("Jumlah Data Dip", len(dips))
        col3.metric("Status", "✅ Valid")
        
        with st.spinner("Generating diagram..."):
            fig = generate_rose_diagram(
                strikes, dips, diagram_name, show_bin_title, bin_size,
                colormap_choice, label_mode, max_scale,
                color_mode, solid_color, rlabel_angle
            )
            st.pyplot(fig)
            
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=300)
            st.download_button(
                label="📥 Download Diagram PNG",
                data=buf.getvalue(),
                file_name=f"{diagram_name.replace(' ', '_')}.png",
                mime="image/png"
            )
            plt.close(fig)
        
        st.success("✅ Diagram berhasil dihasilkan!")
        
        with st.expander("📋 Preview Data"):
            df_preview = pd.DataFrame({'Strike': strikes, 'Dip': dips})
            st.dataframe(df_preview, use_container_width=True)
            csv = df_preview.to_csv(index=False, sep=';')
            st.download_button(
                label="📥 Download Data sebagai CSV",
                data=csv,
                file_name=f"{diagram_name.replace(' ', '_')}_data.csv",
                mime="text/csv"
            )

else:
    st.info("👈 **Silakan masukkan data di sidebar kiri atau upload CSV**")
    st.markdown("""
    ### 📝 Cara Penggunaan:
1. Masukkan data **strike** dan **dip** manual atau **upload CSV** (dalam 1 kolom: Strike/Dip)
2. Masukkan **nama diagram** (opsional) dan atur tampilan teks `(Bin: ...°)`
3. Atur **ukuran bin** sesuai kebutuhan
4. Pilih **mode warna**, **pilihan warna**, dan **posisi angka lingkaran**
5. Input data secara manual atau melalui file CSV
6. Klik tombol **Generate Diagram**
7. Diagram akan muncul di halaman ini
    
    ### 💡 Tips:
- Data dapat dipisahkan dengan **koma** atau **baris baru**
- Contoh format: `185, 170, 173, 170` atau `185\\n170\\n173\\n170`
- Nilai strike biasanya antara 0-360 derajat
- Nilai dip biasanya antara 0-90 derajat

    """)
