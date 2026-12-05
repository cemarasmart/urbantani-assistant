import streamlit as st
import pandas as pd
import math
from datetime import datetime, timedelta
from groq import Groq

st.set_page_config(
    page_title="UrbanTani Assistant",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
    /* 1. Latar belakang utama hijau lembut */
    .stApp {
        background-color: #F2F8F4 !important;
        color: #143D28 !important;
    }

    /* 2. Beri jarak atas agar judul UrbanTani Assistant tidak tertutup bar hitam di HP */
    .block-container {
        padding-top: 3.5rem !important;
    }

    /* 3. Paksa SEMUA label isian (Diameter Pot, Pilih Tanaman, dll.) berwarna hijau tua pekat di HP */
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stWidgetLabel"] span,
    [data-testid="stRadio"] label p,
    [data-testid="stCaptionContainer"] p,
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp [data-testid="stMarkdownContainer"] p,
    .stApp [data-testid="stMarkdownContainer"] li {
        color: #143D28 !important;
        font-size: 1.1rem !important;
    }

    /* 4. Judul Utama UrbanTani Assistant agar tampil utuh di HP & Laptop */
    .main-title {
        font-size: 2.3rem !important;
        font-weight: 800 !important;
        color: #1E6B43 !important;
        line-height: 1.2 !important;
        margin-bottom: 0.3rem !important;
    }
    .sub-title {
        font-size: 1.15rem !important;
        color: #2B5940 !important;
        margin-bottom: 1.2rem !important;
    }

    /* 5. Perjelas tulisan pada SEMUA Tab (termasuk Tab 2, 3, 4, 5 yang belum diklik) */
    button[data-baseweb="tab"],
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] div,
    button[data-baseweb="tab"] span {
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        color: #143D28 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #0D5C34 !important;
        text-decoration: underline !important;
    }

    /* 6. Jaga teks di dalam tombol hijau/gelap & Sidebar tetap terang */
    div[data-testid="stButton"] button p,
    div[data-testid="stButton"] button span {
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] span {
        color: #F2F8F4 !important;
    }

    /* 7. Styling kartu informasi */
    .soft-card {
        background-color: #FFFFFF !important;
        color: #143D28 !important;
        padding: 18px;
        border-radius: 12px;
        border-left: 6px solid #4CAF78;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)


st.markdown('<div class="main-title">🌱 UrbanTani Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Panduan Praktis Berkebun di Lahan Sempit untuk Pemula</div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Pengaturan AI")
    if "GROQ_API_KEY" in st.secrets:
        groq_api_key = st.secrets["GROQ_API_KEY"]
        st.success("✅ Konsultasi AI Aktif Otomatis!")
    else:
        groq_api_key = st.text_input("Masukkan Groq API Key:", type="password")
    st.info("💡 **Tips:** Jelajahi menu dari kiri ke kanan sesuai tahapan berkebun Anda.")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1️⃣ Rekomendasi Jenis Tanaman",
    "2️⃣ Kalkulator Media & Kompos",
    "3️⃣ Jadwal Perawatan Harian",
    "4️⃣ Klinik daun",
    "5️⃣ Ruang sharing dan konsultasi AI"
])
with tab1:
    st.header("🌿 Rekomendasi Jenis Tanaman")
    st.write("Sesuaikan kondisi ruang di rumah Anda untuk menemukan tanaman yang paling mudah tumbuh:")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        luas_area = st.number_input("Perkiraan Luas Area (m²)", min_value=0.5, max_value=50.0, value=2.0, step=0.5)
    with col2:
        sinar = st.selectbox("Durasi Sinar Matahari Langsung", [
            "Teduh / Teras (< 3 jam)",
            "Pagi Saja (3 - 5 jam)",
            "Full Seharian (> 6 jam)"
        ])
    with col3:
        metode = st.selectbox("Metode Tanam", [
            "Pot / Polibag",
            "Hidroponik Sederhana"
        ])

    data_tanaman = [
        {"Jenis Tanaman": "Kangkung", "Sinar": ["Pagi Saja (3 - 5 jam)", "Full Seharian (> 6 jam)"], "Metode": ["Pot / Polibag", "Hidroponik Sederhana"], "Estimasi Panen": "21 - 25 Hari", "Tingkat Kesulitan": "Sangat Mudah"},
        {"Jenis Tanaman": "Pakcoy / Sawi", "Sinar": ["Pagi Saja (3 - 5 jam)", "Full Seharian (> 6 jam)"], "Metode": ["Pot / Polibag", "Hidroponik Sederhana"], "Estimasi Panen": "30 - 35 Hari", "Tingkat Kesulitan": "Mudah"},
        {"Jenis Tanaman": "Daun Bawang", "Sinar": ["Teduh / Teras (< 3 jam)", "Pagi Saja (3 - 5 jam)"], "Metode": ["Pot / Polibag"], "Estimasi Panen": "40 - 50 Hari (Potong berulang)", "Tingkat Kesulitan": "Sangat Mudah"},
        {"Jenis Tanaman": "Bayam Hijau / Merah", "Sinar": ["Pagi Saja (3 - 5 jam)", "Full Seharian (> 6 jam)"], "Metode": ["Pot / Polibag", "Hidroponik Sederhana"], "Estimasi Panen": "25 - 30 Hari", "Tingkat Kesulitan": "Sangat Mudah"},
        {"Jenis Tanaman": "Selada", "Sinar": ["Teduh / Teras (< 3 jam)", "Pagi Saja (3 - 5 jam)"], "Metode": ["Hidroponik Sederhana", "Pot / Polibag"], "Estimasi Panen": "35 - 45 Hari", "Tingkat Kesulitan": "Mudah"},
        {"Jenis Tanaman": "Cabai Rawit", "Sinar": ["Full Seharian (> 6 jam)"], "Metode": ["Pot / Polibag"], "Estimasi Panen": "75 - 90 Hari", "Tingkat Kesulitan": "Menengah"}
    ]
    df_tanaman = pd.DataFrame(data_tanaman)

    rekomendasi = df_tanaman[
        df_tanaman["Sinar"].apply(lambda x: sinar in x) &
        df_tanaman["Metode"].apply(lambda x: metode in x)
    ]

    st.subheader(f"Hasil Rekomendasi ({len(rekomendasi)} Tanaman Cocok):")
    if not rekomendasi.empty:
        estimasi_wadah = int(luas_area * 6)
        st.success(f"Dengan luas **{luas_area} m²**, Anda dapat menempatkan sekitar **{estimasi_wadah} Pot / Polibag** ukuran standar.")
        st.dataframe(rekomendasi[["Jenis Tanaman", "Estimasi Panen", "Tingkat Kesulitan"]], use_container_width=True, hide_index=True)
    else:
        st.warning("Kondisi ruang cukup teduh untuk hidroponik. Coba pilih metode **Pot / Polibag** untuk hasil optimal.")
with tab2:
    col_media, col_kompos = st.columns(2)
    
    with col_media:
        st.header("🪴 Kalkulator Media Pot / Polibag")
        diameter = st.number_input("Diameter Pot / Polibag (cm)", min_value=10, max_value=60, value=20, step=2)
        tinggi = st.number_input("Tinggi Pot / Polibag (cm)", min_value=10, max_value=60, value=20, step=2)
        jumlah_wadah = st.number_input("Jumlah Pot / Polibag", min_value=1, max_value=200, value=5)
        satuan_hasil = st.radio("Tampilkan Takaran Belanja dalam Satuan:", ["Liter", "Kg (Berdasarkan Berat Jenis)"], horizontal=True)

        jari_jari = diameter / 2
        vol_satu_wadah_liter = (math.pi * (jari_jari ** 2) * tinggi) / 1000
        total_liter = vol_satu_wadah_liter * jumlah_wadah
        bagian_liter = total_liter / 3

        st.markdown('<div class="soft-card">', unsafe_allow_html=True)
        st.write(f"**Total Volume Ruang Tanam:** `{total_liter:.1f} Liter`")
        st.write("**Komposisi Racikan Ideal (Rasio 1 : 1 : 1):**")
        
        if satuan_hasil == "Liter":
            st.markdown(f"- **Tanah Subur:** `{bagian_liter:.1f} Liter`")
            st.markdown(f"- **Kompos / Pupuk Kandang:** `{bagian_liter:.1f} Liter`")
            st.markdown(f"- **Sekam Bakar / Mentah:** `{bagian_liter:.1f} Liter`")
        else:
            kg_tanah = bagian_liter * 1.2
            kg_kompos = bagian_liter * 0.6
            kg_sekam = bagian_liter * 0.2
            st.markdown(f"- **Tanah Subur:** `{kg_tanah:.1f} Kg` *(berat jenis ~1,2 kg/L)*")
            st.markdown(f"- **Kompos / Pupuk Kandang:** `{kg_kompos:.1f} Kg` *(berat jenis ~0,6 kg/L)*")
            st.markdown(f"- **Sekam Bakar / Mentah:** `{kg_sekam:.1f} Kg` *(berat jenis ~0,2 kg/L)*")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_kompos:
        st.header("♻️ Kalkulator Kompos Dapur")
        sampah_hijau = st.number_input("Berat Sampah Dapur / Sisa Sayur (Kg)", min_value=0.5, max_value=50.0, value=2.0, step=0.5)
        
        sampah_cokelat = sampah_hijau * 2
        air_aktivator = sampah_hijau * 50

        st.markdown('<div class="soft-card">', unsafe_allow_html=True)
        st.write("**Takaran Penyeimbang Kompos Rumahan:**")
        st.markdown(f"- **Bahan Cokelat (Daun kering / kardus cacah):** `{sampah_cokelat:.1f} Kg`")
        st.markdown(f"- **Larutan Aktivator (EM4 + Gula + Air):** `{air_aktivator:.0f} ml`")
        st.caption("Potong kecil-kecil bahan sampah, aduk rata, dan simpan dalam wadah tertutup selama 2–4 minggu.")
        st.markdown('</div>', unsafe_allow_html=True)
with tab3:
    st.header("📅 Jadwal Perawatan Harian")
    col_j1, col_j2 = st.columns(2)
    with col_j1:
        pilih_tanaman = st.selectbox("Pilih Tanaman yang Ditanam:", [
            "Kangkung (Panen 25 Hari)",
            "Pakcoy / Sawi (Panen 35 Hari)",
            "Cabai Rawit (Panen 85 Hari)"
        ])
    with col_j2:
        tgl_mulai = st.date_input("Tanggal Mulai Semai:", datetime.today())

    jadwal = []
    if "Kangkung" in pilih_tanaman:
        jadwal = [
            (0, "Semai benih langsung di media tanam lembap, siram halus pagi & sore."),
            (3, "Benih mulai berkecambah, kenalkan sinar matahari pagi secara bertahap."),
            (10, "Pemupukan pertama (kocor POC atau pupuk daun dosis ringan)."),
            (18, "Periksa balik daun dari hama ulat, pastikan media tetap lembap."),
            (25, "🎉 WAKTU PANEN! Cabut atau potong sisakan pangkal batang untuk tumbuh lagi.")
        ]
    elif "Pakcoy" in pilih_tanaman:
        jadwal = [
            (0, "Semai benih di tray semai atau wadah kecil yang lembap."),
            (7, "Muncul 3–4 daun sejati, pindah tanam ke Pot / Polibag utama."),
            (14, "Pemupukan susulan pertama untuk memacu pertumbuhan daun."),
            (24, "Pemupukan susulan kedua & semprot pencegahan hama."),
            (35, "🎉 WAKTU PANEN! Pakcoy siap dipetik.")
        ]
    else:
        jadwal = [
            (0, "Semai benih cabai, letakkan di area teduh hingga berkecambah."),
            (14, "Pindah tanam bibit berdaun 4 ke Pot / Polibag besar (diameter min. 25 cm)."),
            (30, "Pemupukan rutin masa pertumbuhan (vegetatif) tiap 7–10 hari."),
            (50, "Mulai muncul bunga, ganti ke pupuk pembuahan (tinggi Kalium & Fosfor)."),
            (85, "🎉 PANEN PERDANA! Petik cabai yang sudah merah merata.")
        ]

    st.subheader("Panduan Langkah demi Langkah:")
    for hari_ke, aktivitas in jadwal:
        tanggal_aksi = tgl_mulai + timedelta(days=hari_ke)
        st.markdown(f"""
        <div class="soft-card">
            <strong>📌 {tanggal_aksi.strftime('%d %B %Y')} (Hari ke-{hari_ke})</strong><br>
            {aktivitas}
        </div>
        """, unsafe_allow_html=True)
with tab4:
    st.header("🩺 Klinik daun")
    st.write("Pilih gejala yang terlihat pada tanaman Anda, lalu pilih metode penanganan yang diinginkan:")

    mode_perawatan = st.radio(
        "Pilih Metode Penanganan:",
        ["🌿 Opsi Organik (Alami & Rumahan)", "🧪 Opsi Kimia Terukur (Alternatif Serangan Berat)"],
        horizontal=True
    )

    g1, g2, g3, g4 = st.columns(4)
    if "gejala" not in st.session_state:
        st.session_state.gejala = "kuning"

    def kartu_gejala(warna_bg, warna_teks, ikon, judul):
        return f"""
        <div style="background-color:{warna_bg}; color:{warna_teks}; padding:22px 10px; border-radius:12px; text-align:center; margin-bottom:10px; border: 1px solid rgba(0,0,0,0.08);">
            <div style="font-size:2.5rem; margin-bottom:6px;">{ikon}</div>
            <div style="font-weight:700; font-size:1.05rem;">{judul}</div>
        </div>
        """

    with g1:
        st.markdown(kartu_gejala("#FEF3C7", "#92400E", "🍂", "Daun Bawah Menguning"), unsafe_allow_html=True)
        if st.button("Pilih Gejala 1", key="btn_kuning", use_container_width=True):
            st.session_state.gejala = "kuning"
    with g2:
        st.markdown(kartu_gejala("#DCFCE7", "#166534", "🌀", "Daun Keriting / Menggulung"), unsafe_allow_html=True)
        if st.button("Pilih Gejala 2", key="btn_keriting", use_container_width=True):
            st.session_state.gejala = "keriting"
    with g3:
        st.markdown(kartu_gejala("#F1F5F9", "#334155", "❄️", "Bercak Putih Tepung"), unsafe_allow_html=True)
        if st.button("Pilih Gejala 3", key="btn_putih", use_container_width=True):
            st.session_state.gejala = "putih"
    with g4:
        st.markdown(kartu_gejala("#FFEDD5", "#9A3412", "🥀", "Layu Meski Tanah Basah"), unsafe_allow_html=True)
        if st.button("Pilih Gejala 4", key="btn_layu", use_container_width=True):
            st.session_state.gejala = "layu"

    st.divider()
    gejala = st.session_state.gejala

    if gejala == "kuning":
        st.subheader("Diagnosis: Kekurangan Nutrisi (Nitrogen) atau Kelebihan Air")
        if "Organik" in mode_perawatan:
            st.success("**Solusi Organik:** Cek kelembapan tanah. Jika terlalu becek, hentikan penyiraman 2 hari. Jika normal, tambahkan 1–2 genggam kompos matang atau kocor Pupuk Organik Cair (POC) encer di pagi hari.")
        else:
            st.warning("**Solusi Kimia Terukur:** Larutkan **1–2 gram pupuk NPK Seimbang (16-16-16)** ke dalam **1 liter air**. Kocorkan ke media tanam (jangan mengenai daun) pada pagi hari setiap 7–10 hari sekali.")

    elif gejala == "keriting":
        st.subheader("Diagnosis: Serangan Hama Kutu Daun / Tungau di Balik Daun")
        if "Organik" in mode_perawatan:
            st.success("**Solusi Organik:** Haluskan 3 siung bawang putih, campur dengan 1 liter air dan 2 tetes sabun cuci piring. Saring lalu semprotkan ke bagian bawah daun pada sore hari (pukul 16.30–17.30).")
        else:
            st.warning("**Solusi Kimia Terukur:** Gunakan insektisida berbahan aktif **Abamektin (18 EC)**. Dosis: **0,5 – 1 ml per 1 liter air**. Semprotkan merata di balik daun pada sore hari. **Aturan Aman:** Hentikan pemakaian minimal 7 hari sebelum panen.")

    elif gejala == "putih":
        st.subheader("Diagnosis: Jamur Embun Tepung (Powdery Mildew)")
        if "Organik" in mode_perawatan:
            st.success("**Solusi Organik:** Pangkas daun yang berbercak putih agar tidak menular. Semprotkan larutan 1 sendok teh *baking soda* + 1 liter air pada pagi hari dan pindahkan pot ke tempat yang lebih banyak terkena sinar matahari.")
        else:
            st.warning("**Solusi Kimia Terukur:** Gunakan fungisida kontak berbahan aktif **Mankozeb (80 WP)**. Dosis: **1 – 2 gram (seujung sendok teh) per 1 liter air**. Semprotkan pada pagi hari saat cuaca cerah. **Aturan Aman:** Gunakan masker dan cuci bersih sayuran sebelum dimasak (jeda panen min. 7 hari).")

    elif gejala == "layu":
        st.subheader("Diagnosis: Busuk Akar akibat Drainase Buruk")
        if "Organik" in mode_perawatan:
            st.success("**Solusi Organik:** Pastikan lubang bawah Pot / Polibag tidak tersumbat. Gemburkan tanah permukaan perlahan, pindahkan ke tempat teduh sementara, dan taburkan sedikit bubuk kayu manis (antijamur alami) di permukaan media.")
        else:
            st.warning("**Solusi Kimia Terukur:** Hentikan penyiraman hingga media mengering. Kocor media tanam dengan fungisida sistemik berbahan aktif **Propamokarb Hidroklorida** dosis **1 ml per 1 liter air** pada pagi hari untuk menghentikan jamur akar.")

    elif gejala == "keriting":
        st.subheader("Diagnosis: Serangan Hama Kutu Daun / Tungau di Balik Daun")
        if "Organik" in mode_perawatan:
            st.success("**Solusi Organik:** Haluskan 3 siung bawang putih, campur dengan 1 liter air dan 2 tetes sabun cuci piring. Saring lalu semprotkan ke bagian bawah daun pada sore hari (pukul 16.30–17.30).")
        else:
            st.warning("**Solusi Kimia Terukur:** Gunakan insektisida berbahan aktif **Abamektin (18 EC)**. Dosis: **0,5 – 1 ml per 1 liter air**. Semprotkan merata di balik daun pada sore hari. **Aturan Aman:** Hentikan pemakaian minimal 7 hari sebelum panen.")

    elif gejala == "putih":
        st.subheader("Diagnosis: Jamur Embun Tepung (Powdery Mildew)")
        if "Organik" in mode_perawatan:
            st.success("**Solusi Organik:** Pangkas daun yang berbercak putih agar tidak menular. Semprotkan larutan 1 sendok teh *baking soda* + 1 liter air pada pagi hari dan pindahkan pot ke tempat yang lebih banyak terkena sinar matahari.")
        else:
            st.warning("**Solusi Kimia Terukur:** Gunakan fungisida kontak berbahan aktif **Mankozeb (80 WP)**. Dosis: **1 – 2 gram (seujung sendok teh) per 1 liter air**. Semprotkan pada pagi hari saat cuaca cerah. **Aturan Aman:** Gunakan masker dan cuci bersih sayuran sebelum dimasak (jeda panen min. 7 hari).")

    elif gejala == "layu":
        st.subheader("Diagnosis: Busuk Akar akibat Drainase Buruk")
        if "Organik" in mode_perawatan:
            st.success("**Solusi Organik:** Pastikan lubang bawah Pot / Polibag tidak tersumbat. Gemburkan tanah permukaan perlahan, pindahkan ke tempat teduh sementara, dan taburkan sedikit bubuk kayu manis (antijamur alami) di permukaan media.")
        else:
            st.warning("**Solusi Kimia Terukur:** Hentikan penyiraman hingga media mengering. Kocor media tanam dengan fungisida sistemik berbahan aktif **Propamokarb Hidroklorida** dosis **1 ml per 1 liter air** pada pagi hari untuk menghentikan jamur akar.")
with tab5:
    st.header("🤖 Ruang sharing dan konsultasi AI")
    st.write("Tanyakan kendala tanaman Anda atau pilih topik cepat di bawah ini:")

    mode_ai = st.radio(
        "Preferensi Jawaban AI:",
        ["Khusus Bahan Organik / Alami", "Boleh Sertakan Alternatif Kimia Terukur (Dosis Rumahan)"],
        horizontal=True
    )

    if "pertanyaan_ai" not in st.session_state:
        st.session_state.pertanyaan_ai = ""

    st.write("**Topik Cepat:**")
    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        if st.button("🐛 Penyakit dan Hama Penyakit", use_container_width=True):
            st.session_state.pertanyaan_ai = "Bagaimana cara mengatasi hama kutu kebul dan penyakit bercak daun pada tanaman cabai atau sawi di pot?"
    with tc2:
        if st.button("🧪 POC secara umum", use_container_width=True):
            st.session_state.pertanyaan_ai = "Bagaimana langkah praktis membuat Pupuk Organik Cair (POC) dari limbah dapur rumah tangga agar tidak bau?"
    with tc3:
        if st.button("♻️ Kompos", use_container_width=True):
            st.session_state.pertanyaan_ai = "Bagaimana cara membuat kompos padat di lahan sempit rumah tangga yang cepat matang dan aman untuk tanaman?"

    pertanyaan_user = st.text_area(
        "Tulis pertanyaan atau cerita pengalaman berkebun Anda:",
        key="pertanyaan_ai",
        height=100
    )

    if st.button("Kirim Pertanyaan ke Asisten AI", type="primary"):
        if not groq_api_key:
            st.error("⚠️ Kunci Groq API belum diatur di Streamlit Secrets atau Sidebar.")
        elif not st.session_state.pertanyaan_ai.strip():
            st.warning("Silakan tulis pertanyaan atau pilih salah satu Topik Cepat di atas.")
        else:
            with st.spinner("Sedang menyusun panduan untuk Anda..."):
                try:
                    client = Groq(api_key=groq_api_key)
                    basis_pengetahuan_lokal = """
                    REFERENSI STANDAR DOSIS URBAN FARMING INDONESIA (WAJIB DIPATUHI):
                    1. Kutu daun / Tungau / Kutu kebul:
                       - Organik: Ekstrak bawang putih + 2 tetes sabun cuci piring per 1 L air, atau Neem Oil (minyak mimba) 2-5 ml/L air.
                       - Kimia Terukur: Bahan aktif Abamektin (18 EC) dosis 0,5 - 1 ml per 1 L air. Semprot sore hari. Jeda panen min. 7 hari.
                    2. Jamur / Embun tepung / Bercak daun:
                       - Organik: Baking soda 1 sdt (3-5 gram) per 1 L air, pangkas daun sakit.
                       - Kimia Terukur: Bahan aktif Mankozeb (80 WP) dosis 1 - 2 gram per 1 L air. Semprot pagi hari. Jeda panen min. 7 hari.
                    3. Kekurangan nutrisi daun (menguning merata):
                       - Organik: Pupuk Organik Cair (POC) encer atau kompos matang.
                       - Kimia Terukur: NPK 16-16-16 dosis 1 - 2 gram per 1 L air, kocor ke media tanam tiap 7-10 hari.
                    """
                    instruksi_mode = (
                        "Fokuskan jawaban HANYA pada metode organik dan bahan alami rumahan yang mudah didapat di Indonesia."
                        if "Organik" in mode_ai
                        else "Berikan solusi organik sebagai langkah pertama, lalu berikan opsi alternatif kimia berdosis ringan/terukur sesuai REFERENSI STANDAR di atas. Wajib sebutkan takaran per 1 liter air, waktu semprot, dan jeda aman panen."
                    )
                    system_prompt = (
                        "Kamu adalah penyuluh pertanian urban farming bersertifikat di Indonesia (iklim tropis). "
                        "Gunakan referensi standar berikut sebagai acuan utama dan JANGAN PERNAH memberikan dosis skala hektar/pertanian besar:\n"
                        + basis_pengetahuan_lokal + "\n"
                        "Aturan menjawab:\n"
                        "- Jika gejala tanaman yang diceritakan pengguna kurang jelas, ajukan 2 pertanyaan singkat untuk memastikan diagnosis sebelum memberi obat.\n"
                        "- Gunakan bahasa Indonesia yang jelas, poin-poin terstruktur, dan praktis.\n"
                        + instruksi_mode
                    )
                    chat_completion = client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": st.session_state.pertanyaan_ai}
                        ],
                        model="openai/gpt-oss-120b",
                        temperature=0.2,
                    )
                    st.markdown('<div class="soft-card">', unsafe_allow_html=True)
                    st.markdown(chat_completion.choices[0].message.content)
                    st.markdown('</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Gagal terhubung ke layanan AI: {e}")
