import streamlit as st
import pandas as pd
import plotly.express as px
from models import BarangUmum, DokumenPenting
import database as db
import utils
from io import BytesIO

db.init_db()

st.set_page_config(page_title="Nemu.in", page_icon="✨", layout="wide")

def inject_custom_css():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
        
        /* Custom Fonts */
        html, body, [class*="css"] {
            font-family: 'Outfit', sans-serif;
        }
        
        /* Premium Metric Cards */
        [data-testid="stMetric"] {
            background: rgba(128, 128, 128, 0.05);
            border: 1px solid rgba(128, 128, 128, 0.2);
            border-radius: 20px;
            padding: 20px;
            box-shadow: 0 8px 32px 0 rgba(0,0,0,0.1);
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-8px) scale(1.02);
            background: rgba(128, 128, 128, 0.1);
            border: 1px solid rgba(128, 128, 128, 0.3);
            box-shadow: 0 15px 40px 0 rgba(0,0,0,0.15);
        }
        
        /* Glowing Gradient Buttons */
        .stButton>button {
            background: linear-gradient(135deg, #e94057 0%, #f27121 100%);
            color: white !important;
            border-radius: 12px;
            font-weight: 600;
            border: none;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(233, 64, 87, 0.3);
        }
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(233, 64, 87, 0.5);
        }
        
        /* Containers */
        div[data-testid="stContainer"] > div {
            border-radius: 16px;
            border: 1px solid rgba(128, 128, 128, 0.2) !important;
            background: rgba(128, 128, 128, 0.02);
        }
        
        /* Inputs styling */
        .stTextInput>div>div>input, .stSelectbox>div>div>div {
            border-radius: 10px;
        }
    </style>
    """, unsafe_allow_html=True)

inject_custom_css()

# ==========================================
# SISTEM LOGIN
# ==========================================
if 'login_mode' not in st.session_state:
    st.session_state.login_mode = None
if 'is_admin' not in st.session_state:
    st.session_state.is_admin = False

if st.session_state.login_mode is None:
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center;'>✨ Selamat Datang di Nemu.in</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>Platform pelaporan dan pencarian barang hilang di area kampus.</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            st.markdown("<h3 style='text-align: center;'>Pilih Mode Masuk</h3>", unsafe_allow_html=True)
            st.write("")
            mode = st.radio("Mode:", ["Mode Umum (Pengguna)", "Mode Admin"], label_visibility="collapsed")
            st.write("")
            
            if mode == "Mode Umum (Pengguna)":
                st.info("👋 Mode Umum memungkinkan Anda untuk melaporkan dan mencari barang hilang.")
                if st.button("Masuk", use_container_width=True):
                    st.session_state.login_mode = "umum"
                    st.session_state.is_admin = False
                    st.rerun()
            else:
                st.warning("🔒 Mode Admin memerlukan PIN untuk mengelola data laporan.")
                pin = st.text_input("Masukkan PIN Admin:", type="password")
                if st.button("Masuk", use_container_width=True):
                    if pin == "1234":
                        st.session_state.login_mode = "admin"
                        st.session_state.is_admin = True
                        st.rerun()
                    elif pin:
                        st.error("❌ PIN Salah")
                    else:
                        st.error("⚠️ Masukkan PIN terlebih dahulu")
    st.stop()

is_admin = st.session_state.is_admin

# ==========================================
# SIDEBAR & MENU NAVIGASI
# ==========================================
with st.sidebar:
    st.markdown("### ✨ **Nemu.in**")
    st.write("Sistem Integrasi Lost & Found")
    st.markdown("---")
    
    # Navigasi dengan style ikon
    menu = st.radio(
        "Pilih Modul:",
        ["📊 Analitik & Ekspor", "📋 Daftar & Klaim", "➕ Lapor", "📜 Audit Log"] if is_admin else ["📊 Analitik & Ekspor", "📋 Daftar & Klaim", "➕ Lapor"],
        format_func=lambda x: x  # Bisa ditambah ikon manual di string jika mau
    )
    
    st.markdown("---")
    
    # Bagian bawah sidebar untuk profil/status
    with st.container(border=True):
        st.caption("Status Sistem")
        st.write("🟢 Server Aktif")
        st.progress(100)
    
    st.markdown("---")
    role = "Admin" if is_admin else "Umum"
    st.write(f"👤 Masuk sebagai: **{role}**")
    
    if st.button("🚪 Keluar", use_container_width=True):
        st.session_state.login_mode = None
        st.session_state.is_admin = False
        st.rerun()

if is_admin:
    st.title("👑 Nemu.in - Admin Dashboard")
    st.write("Pusat kendali admin untuk mengelola pelaporan, klaim, dan data pengguna.")
else:
    st.title("✨ Nemu.in")
    st.write("Platform pelaporan dan pencarian barang hilang di area kampus.")
st.markdown("---")

# ------------------------------------------
# MENU 1: DASHBOARD ANALITIK & EKSPOR EXCEL
# ------------------------------------------
if menu == "📊 Analitik & Ekspor":
    data_barang = db.get_semua_data()
    if not data_barang:
        st.markdown("<div style='text-align: center; padding: 40px;'><img src='https://cdn-icons-png.flaticon.com/512/7486/7486744.png' width='150'><br><br><b>Belum ada data laporan yang masuk.</b><br>Mari jaga lingkungan kampus bersama!</div>", unsafe_allow_html=True)
    else:
        total_barang = len(data_barang)
        diklaim = sum(1 for b in data_barang if b.status == "DIKLAIM")
        hilang = total_barang - diklaim
        
        col1, col2, col3 = st.columns(3)
        col1.metric("📦 Total Laporan", total_barang)
        col2.metric("⚠️ Belum Diklaim", hilang)
        col3.metric("✅ Berhasil Dikembalikan", diklaim)
        st.divider()
        col_chart, col_leader = st.columns([3, 2])
        
        with col_chart:
            st.markdown("#### 🍩 Komposisi Status Barang")
            df_status = pd.DataFrame({"Status": ["Belum Diklaim", "Sudah Dikembalikan"], "Jumlah": [hilang, diklaim]})
            fig = px.pie(
                df_status, values='Jumlah', names='Status', hole=0.65, color='Status', 
                color_discrete_map={"Belum Diklaim": "#FF4B4B", "Sudah Dikembalikan": "#00CC96"}
            )
            fig.update_traces(textposition='inside', textinfo='percent', textfont_size=15, textfont_color='white',
                hovertemplate="<b>%{label}</b><br>Jumlah: %{value}<br>Persentase: %{percent}<extra></extra>",
                marker=dict(line=dict(color='rgba(128, 128, 128, 0.2)', width=2)))
            fig.update_layout(margin=dict(t=10, b=30, l=10, r=10), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5),
                annotations=[dict(text=f"<b>{total_barang}</b><br><span style='font-size:12px'>Total</span>", x=0.5, y=0.5, font_size=24, showarrow=False)])
            st.plotly_chart(fig, use_container_width=True)
            
        with col_leader:
            st.markdown("#### 🏆 Pahlawan Kampus")
            penemu_list = [b.nama_penemu for b in data_barang if getattr(b, 'tipe_laporan', 'Penemuan') == "Penemuan"]
            if penemu_list:
                df_leaderboard = pd.Series(penemu_list).value_counts().reset_index()
                df_leaderboard.columns = ["Nama Penemu", "Jumlah Laporan"]
                st.dataframe(df_leaderboard, width="stretch", hide_index=True)
                
        st.divider()
        st.markdown("#### 📍 Titik Rawan Kehilangan & Penemuan")
        lokasi_list = [b.lokasi_temu for b in data_barang if b.lokasi_temu]
        if lokasi_list:
            df_lokasi = pd.Series(lokasi_list).value_counts().reset_index()
            df_lokasi.columns = ["Lokasi", "Jumlah Laporan"]
            fig_lokasi = px.bar(df_lokasi, x="Lokasi", y="Jumlah Laporan", color="Jumlah Laporan", color_continuous_scale="Reds")
            fig_lokasi.update_layout(margin=dict(t=10, b=10, l=10, r=10), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_lokasi, use_container_width=True)
        else:
            st.info("Belum ada data lokasi yang cukup untuk dianalisis.")
            
        if is_admin:
            st.divider()
            st.markdown("#### 💾 Ekspor Data Laporan ke Excel")
            
            # FITUR BARU: Export ke format Excel (.xlsx)
            data_export = []
            for b in data_barang:
                data_export.append({
                    "ID Barang": b.get_id_barang(),
                    "Nama Barang": b.nama,
                    "Lokasi": b.lokasi_temu,
                    "Nama Penemu": b.nama_penemu,
                    "Kontak Penemu": b.kontak_penemu,
                    "Waktu Lapor": b.tanggal_temu,
                    "Status": b.status,
                    "Nama Penerima": b.nama_penerima if b.nama_penerima else "-",
                    "Resi Klaim": getattr(b, 'resi_klaim', "-")
                })
            df_export = pd.DataFrame(data_export)
            
            # Membuat file Excel di dalam memori
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df_export.to_excel(writer, index=False, sheet_name='Data_Lost_and_Found')
                
            st.download_button(
                label="📥 Download Data Excel (.xlsx)",
                data=buffer.getvalue(),
                file_name="Laporan_Nemuin.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary"
            )

# ------------------------------------------
# MENU 2: DAFTAR BARANG & KLAIM
# ------------------------------------------
elif menu == "📋 Daftar & Klaim":
    st.subheader("Daftar Barang yang Ditemukan")
    col_search, col_filter, col_cat = st.columns([2, 1, 1])
    search_query = col_search.text_input("🔍 Cari nama/ID barang...")
    filter_status = col_filter.selectbox("Filter Status:", ["Semua", "DITEMUKAN", "DICARI", "DIKLAIM", "KADALUARSA"])
    filter_kategori = col_cat.selectbox("Kategori:", ["Semua", "Barang Umum", "Dokumen Penting"])

    data_barang = db.get_semua_data()
    if not data_barang:
        st.markdown("<div style='text-align: center; padding: 40px;'><img src='https://cdn-icons-png.flaticon.com/512/7486/7486744.png' width='150'><br><br><b>Belum ada barang yang dilaporkan.</b></div>", unsafe_allow_html=True)
    else:
        barang_ditampilkan = 0
        for barang in data_barang:
            cocok_pencarian = search_query.lower() in barang.nama.lower() or search_query.lower() in barang.get_id_barang().lower()
            display_status = barang.status
            if display_status in ["DITEMUKAN", "DICARI"] and barang.is_expired():
                display_status = "KADALUARSA"
                
            cocok_status = (filter_status == "Semua") or (display_status == filter_status)
            
            cocok_kategori = True
            if filter_kategori == "Barang Umum" and not isinstance(barang, BarangUmum):
                cocok_kategori = False
            elif filter_kategori == "Dokumen Penting" and not isinstance(barang, DokumenPenting):
                cocok_kategori = False
            
            if cocok_pencarian and cocok_status and cocok_kategori:
                barang_ditampilkan += 1
                with st.container(border=True):
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col1:
                        if barang.foto:
                            st.image(barang.foto, width=150)
                        else:
                            st.image("https://via.placeholder.com/150?text=No+Image", width=150)
                    with col2:
                        if display_status == "DIKLAIM":
                            status_emoji = "✅"
                        elif display_status == "DICARI":
                            status_emoji = "🔎"
                        elif display_status == "KADALUARSA":
                            status_emoji = "⌛"
                        else:
                            status_emoji = "⚠️"
                            
                        st.markdown(f"**{status_emoji} {barang.nama}** (ID: `{barang.get_id_barang()}`)")
                        st.write(f"📍 {barang.lokasi_temu} | 🕒 {barang.tanggal_temu}")
                        if hasattr(barang, 'lokasi_simpan') and barang.lokasi_simpan:
                            st.write(f"🏢 **Disimpan di:** {barang.lokasi_simpan}")
                        kontak_tampil = barang.kontak_penemu if is_admin else utils.censor_phone(barang.kontak_penemu)
                        label_pelapor = "Penemu" if getattr(barang, 'tipe_laporan', 'Penemuan') == "Penemuan" else "Pelapor"
                        st.write(f"🙋‍♂️ **{label_pelapor}:** {barang.nama_penemu} (📞 {kontak_tampil})")
                        
                    with col3:
                        if display_status == "DITEMUKAN":
                            st.info("Tersedia")
                        elif display_status == "DICARI":
                            st.warning("Sedang Dicari")
                        elif display_status == "KADALUARSA":
                            st.error("Kadaluarsa")
                        else:
                            st.success("Telah Diambil")
                            
                        if display_status != "DIKLAIM" and is_admin:
                            if st.button("🗑️ Hapus", key=f"del_{barang.get_id_barang()}"):
                                db.hapus_data(barang.get_id_barang())
                                st.rerun()
                        elif display_status == "DIKLAIM":
                            if barang.nama_penerima:
                                st.write(f"🤝 **Oleh:** {barang.nama_penerima}")
                                if hasattr(barang, 'qr_code_image'):
                                    st.image(barang.qr_code_image, caption=f"Resi: {barang.resi_klaim}", width=100)
                    
                    # --- FITUR BARU: UI Expander ---
                    with st.expander("🔍 Lihat Detail & Proses Klaim"):
                        # Info Tambahan
                        if isinstance(barang, BarangUmum):
                            st.write(f"**📝 Kategori:** Barang Umum")
                            st.write(f"**🏷️ Ciri Khusus:** {barang.ciri_khusus if hasattr(barang, 'ciri_khusus') else '-'}")
                        elif isinstance(barang, DokumenPenting):
                            st.write(f"**📝 Kategori:** Dokumen Penting")
                            st.write(f"**👤 Nama Tertera:** {barang.nama_pemilik if hasattr(barang, 'nama_pemilik') else '-'}")
                        
                        if is_admin and display_status != "DIKLAIM":
                            st.markdown("#### ⚙️ Edit & Kelola (Admin)")
                            edit_lokasi = st.text_input("Ubah Lokasi Penyimpanan:", value=getattr(barang, 'lokasi_simpan', ''), key=f"edit_lokasi_{barang.get_id_barang()}")
                            
                            col_e1, col_e2 = st.columns(2)
                            if col_e1.button("Simpan Perubahan", key=f"save_{barang.get_id_barang()}"):
                                db.edit_data(barang.get_id_barang(), {'lokasi_simpan': edit_lokasi})
                                st.success("Perubahan disimpan!")
                                st.rerun()
                            
                            tag_data = (f"📄 TAG BARANG NEMU.IN\n=========================\n"
                                       f"ID Barang    : {barang.get_id_barang()}\nNama Barang  : {barang.nama}\n"
                                       f"Tipe         : {getattr(barang, 'tipe_laporan', 'Penemuan')}\n"
                                       f"Lokasi Simpan: {edit_lokasi}\nKadaluarsa   : {getattr(barang, 'tanggal_kadaluarsa', '-')}\n"
                                       f"=========================")
                            qr_tag = utils.generate_qr(tag_data)
                            col_e2.download_button(
                                label="🖨️ Cetak Label",
                                data=qr_tag,
                                file_name=f"Tag_{barang.get_id_barang()}.png",
                                mime="image/png",
                                key=f"print_{barang.get_id_barang()}"
                            )
                            st.divider()

                        # Form Klaim
                        if display_status in ["DITEMUKAN", "DICARI"]:
                            st.markdown("#### 🔐 Formulir Verifikasi Klaim")
                            if getattr(barang, 'tipe_laporan', 'Penemuan') == "Kehilangan":
                                st.info("ℹ️ Barang ini sedang dicari. Jika Anda menemukannya, silakan masukkan kata kunci/nomor identitas yang cocok untuk mencocokkan laporan.")
                            if is_admin:
                                st.info("👑 **Admin Mode:** Anda dapat mengetik `bypass` pada Bukti Verifikasi untuk melakukan klaim manual tanpa kata kunci.")
                            col_k1, col_k2 = st.columns(2)
                            klaim_bukti = col_k1.text_input("Bukti Verifikasi (Kata Kunci/Nomor):", type="password", key=f"bukti_{barang.get_id_barang()}")
                            klaim_foto = col_k2.file_uploader("Upload Identitas (Wajib):", type=["png", "jpg"], key=f"foto_{barang.get_id_barang()}")
                            
                            col_k3, col_k4 = st.columns(2)
                            klaim_nama = col_k3.text_input("Nama Lengkap Pengambil:", key=f"nama_{barang.get_id_barang()}")
                            klaim_kontak = col_k4.text_input("Nomor HP/WA Pengambil:", key=f"kontak_{barang.get_id_barang()}")
                            
                            if st.button("Proses Klaim & Terbitkan QR Resi", type="primary", key=f"btn_{barang.get_id_barang()}"):
                                if not klaim_bukti or not klaim_nama or not klaim_kontak or not klaim_foto:
                                    st.warning("⚠️ Lengkapi seluruh data klaim!")
                                else:
                                    is_verified = barang.verifikasi_kepemilikan(klaim_bukti)
                                    if is_admin and klaim_bukti.lower() == "bypass":
                                        is_verified = True
                                        
                                    if is_verified:
                                        barang.status = "DIKLAIM"
                                        barang.nama_penerima = klaim_nama
                                        barang.kontak_penerima = klaim_kontak
                                        barang.foto_bukti_klaim = klaim_foto
                                        barang.resi_klaim = utils.generate_receipt_id()
                                        
                                        qr_data = (f"📄 RESI RESMI NEMU.IN\n=========================\n"
                                                   f"ID Resi      : {barang.resi_klaim}\nNama Barang  : {barang.nama}\n"
                                                   f"Lokasi Temu  : {barang.lokasi_temu}\nNama Penerima: {klaim_nama}\n"
                                                   f"Kontak       : {klaim_kontak}\nStatus       : BERHASIL DIKLAIM\n"
                                                   f"=========================\nBukti serah terima digital sah.")
                                        barang.qr_code_image = utils.generate_qr(qr_data)
                                        db.catat_klaim_log(barang.nama, barang.get_id_barang(), klaim_nama)
                                        
                                        st.success(f"🎉 Sukses! Bukti QR Resi diterbitkan.")
                                        st.balloons()
                                        st.rerun()
                                    else:
                                        st.error("❌ Verifikasi Gagal! Bukti/Kata kunci salah.")
                        else:
                            st.info("Barang ini sudah diklaim, proses ditutup.")
                st.write("")
        
        if barang_ditampilkan == 0:
            st.markdown("<div style='text-align: center; padding: 40px;'><img src='https://cdn-icons-png.flaticon.com/512/7486/7486744.png' width='150'><br><br><b>Pencarian tidak menemukan hasil.</b></div>", unsafe_allow_html=True)

# ------------------------------------------
# MENU 3: FORM TAMBAH BARANG 
# ------------------------------------------
elif menu == "➕ Lapor":
    st.subheader("Formulir Laporan")
    tipe_laporan_ui = st.radio("Tipe Laporan:", ["Penemuan (Saya menemukan barang)", "Kehilangan (Saya kehilangan barang)"])
    tipe_val = "Penemuan" if "Penemuan" in tipe_laporan_ui else "Kehilangan"
    kategori = st.selectbox("Kategori Barang:", ["Barang Umum", "Dokumen Penting"])
    
    with st.form("form_tambah_barang", clear_on_submit=True):
        col_f1, col_f2 = st.columns(2)
        col_f1.text_input("ID Laporan:", value="[Dibuat Otomatis]", disabled=True)
        input_nama = col_f2.text_input("Nama Barang:")
        input_lokasi = st.text_input(f"Lokasi {'Ditemukan' if tipe_val == 'Penemuan' else 'Terakhir Dilihat'}:")
        
        col_p1, col_p2 = st.columns(2)
        input_nama_penemu = col_p1.text_input("Nama Pelapor:")
        input_kontak_penemu = col_p2.text_input("Nomor HP/WA Pelapor:")
        
        input_foto = st.file_uploader("Upload Foto (Opsional):", type=["png", "jpg"])
        
        if kategori == "Barang Umum":
            input_ciri = st.text_input("Deskripsi Tambahan:")
            input_rahasia = st.text_input("Kata Kunci Verifikasi (Syarat klaim):", type="password")
        else:
            input_pemilik = st.text_input("Nama Tertera di Dokumen:")
            input_rahasia = st.text_input("Nomor Identitas (Syarat klaim):")
            
        if st.form_submit_button("Simpan Laporan"):
            if input_nama and input_lokasi and input_nama_penemu and input_kontak_penemu and input_rahasia:
                input_id = utils.generate_item_id()
                if kategori == "Barang Umum":
                    baru = BarangUmum(input_id, input_nama, input_lokasi, input_nama_penemu, input_kontak_penemu, input_ciri, input_rahasia, input_foto, tipe_laporan=tipe_val)
                else:
                    baru = DokumenPenting(input_id, input_nama, input_lokasi, input_nama_penemu, input_kontak_penemu, input_rahasia, input_pemilik, input_foto, tipe_laporan=tipe_val)
                db.tambah_data(baru)
                st.success(f"Berhasil menambahkan laporan {tipe_val}: {input_nama} (ID: {input_id})!")
            else:
                st.warning("Mohon lengkapi semua kolom yang wajib!")

# ------------------------------------------
# MENU 4: AUDIT LOG 
# ------------------------------------------
elif menu == "📜 Audit Log":
    st.subheader("📜 Riwayat Sistem (Audit Trail)")
    st.caption("Pencatatan aktivitas sistem anti-manipulasi untuk keamanan data.")
    logs = db.get_log()
    
    if not logs:
        st.info("Belum ada riwayat aktivitas yang tercatat.")
    else:
        for log in reversed(logs):
            st.code(log, language="log")