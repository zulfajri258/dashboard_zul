import pandas as pd
import plotly.express as px
import streamlit as st

# Konfigurasi halaman
st.set_page_config(page_title="Dashboard Dataset Fiskal", layout="wide")

# URL Dataset langsung dari GitHub
URL_DATA = "https://raw.githubusercontent.com/Alam-A99/DATAAKSI/refs/heads/main/dataset_fiskal_97_hipoFull.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(URL_DATA)
    df.columns = df.columns.str.strip()
    return df


df = load_data()

# Deteksi otomatis kolom daerah/kota
kandidat_daerah = [
    c
    for c in df.columns
    if any(k in c.lower() for k in ["kota", "kab", "daerah", "wilayah", "region"])
]
if kandidat_daerah:
    kolom_daerah = kandidat_daerah[0]
else:
    kolom_teks = df.select_dtypes(include="object").columns.tolist()
    kolom_daerah = kolom_teks[0] if kolom_teks else df.columns[0]

# Deteksi otomatis kolom tahun
kandidat_tahun = [c for c in df.columns if "tahun" in c.lower() or "year" in c.lower()]
kolom_tahun = kandidat_tahun[0] if kandidat_tahun else None

# --- SIDEBAR: Panel Filter Data ---
st.sidebar.header("🔍 Panel Filter Data")
daftar_daerah = sorted(df[kolom_daerah].dropna().astype(str).unique())
pilihan_daerah = st.sidebar.multiselect(
    "Pilih Kota/Kabupaten:",
    options=daftar_daerah,
    default=daftar_daerah[:5],
)

# Terapkan filter
if pilihan_daerah:
    df_filtered = df[df[kolom_daerah].astype(str).isin(pilihan_daerah)]
else:
    df_filtered = df.copy()

# --- AREA UTAMA: 3 Tab ---
tab1, tab2, tab3 = st.tabs(
    ["📈 Ringkasan & Statistik", "📄 Tabel Data Mentah", "📉 Grafik Analisis"]
)

# Tab 1: Ringkasan & Statistik
with tab1:
    st.subheader("Ringkasan Statistik Dataset Fiskal")

    st.metric("Total Baris Data Ditampilkan", f"{len(df_filtered)} baris")
    st.metric("Total Variabel/Kolom", f"{len(df_filtered.columns)} kolom")

    st.dataframe(df_filtered.describe().round(4), use_container_width=True)

# Tab 2: Tabel Data Mentah
with tab2:
    st.subheader("Data Mentah Hasil Filter")
    st.dataframe(df_filtered, use_container_width=True)

# Tab 3: Grafik Analisis
with tab3:
    st.subheader("Grafik Analisis Fiskal")
    kolom_numerik = df_filtered.select_dtypes(include="number").columns.tolist()
    if kolom_tahun in kolom_numerik:
        kolom_numerik.remove(kolom_tahun)

    if kolom_numerik:
        variabel_pilihan = st.selectbox("Pilih Variabel untuk Grafik:", kolom_numerik)

        if kolom_tahun:
            fig = px.line(
                df_filtered,
                x=kolom_tahun,
                y=variabel_pilihan,
                color=kolom_daerah,
                markers=True,
                title=f"Tren {variabel_pilihan} per {kolom_tahun}",
            )
        else:
            fig = px.bar(
                df_filtered,
                x=kolom_daerah,
                y=variabel_pilihan,
                color=kolom_daerah,
                title=f"Perbandingan {variabel_pilihan}",
            )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Tidak ada kolom numerik yang dapat divisualisasikan.")
