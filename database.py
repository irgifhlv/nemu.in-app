import streamlit as st
from datetime import datetime
import pickle
import os

# Nama file penyimpan data lokal (akan muncul di Explorer kamu)
FILE_DB = "campus_tracker_data.pkl"

def save_to_disk():
    """Menyimpan seluruh data session state ke dalam file lokal"""
    data_to_save = {
        'daftar_barang': st.session_state.daftar_barang,
        'audit_log': st.session_state.audit_log
    }
    with open(FILE_DB, "wb") as f:
        pickle.dump(data_to_save, f)

def init_db():
    """Inisialisasi database. Jika ada file lokal, data akan dimuat otomatis"""
    # Mengosongkan state bawaan agar tidak bentrok
    if 'daftar_barang' not in st.session_state:
        st.session_state.daftar_barang = []
    if 'audit_log' not in st.session_state:
        st.session_state.audit_log = []

    # JIKA FILE LOKAL ADA, MUAT DATANYA BIAR GA HILANG PAS REFRESH
    if os.path.exists(FILE_DB):
        try:
            with open(FILE_DB, "rb") as f:
                loaded_data = pickle.load(f)
                barang_list = loaded_data.get('daftar_barang', [])
                
                # Migrasi data lama (backward compatibility)
                from datetime import datetime, timedelta
                for b in barang_list:
                    if not hasattr(b, 'tipe_laporan'):
                        b.tipe_laporan = "Penemuan"
                    if not hasattr(b, 'lokasi_simpan'):
                        b.lokasi_simpan = ""
                    if not hasattr(b, 'tanggal_kadaluarsa'):
                        b.tanggal_kadaluarsa = (datetime.now() + timedelta(days=30)).strftime("%d-%m-%Y %H:%M")
                
                st.session_state.daftar_barang = barang_list
                st.session_state.audit_log = loaded_data.get('audit_log', [])
        except Exception:
            # Jika file rusak/kosong, biarkan memakai array kosong
            pass

def catat_log(aktivitas):
    """Mencatat aktivitas dan langsung menyimpannya secara permanen"""
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    st.session_state.audit_log.append(f"🕒 [{waktu}] {aktivitas}")
    save_to_disk() # Amankan data ke disk

def tambah_data(barang):
    """Menambah barang dan mengamankan data ke disk"""
    st.session_state.daftar_barang.append(barang)
    catat_log(f"Laporan Masuk: {barang.nama} (ID: {barang.get_id_barang()}) dilaporkan oleh {barang.nama_penemu}.")
    save_to_disk() # Amankan data ke disk

def get_semua_data():
    return st.session_state.daftar_barang

def sample_data_exists():
    return len(st.session_state.daftar_barang) > 0

def hapus_data(id_barang):
    """Menghapus barang dan memperbarui file disk"""
    st.session_state.daftar_barang = [b for b in st.session_state.daftar_barang if b.get_id_barang() != id_barang]
    catat_log(f"Aksi Admin: Menghapus data barang dengan ID {id_barang}.")
    save_to_disk() # Update data di disk

def edit_data(id_barang, update_dict):
    """Mengedit data barang yang sudah ada"""
    for barang in st.session_state.daftar_barang:
        if barang.get_id_barang() == id_barang:
            # Update attributes based on dictionary
            for key, value in update_dict.items():
                if hasattr(barang, key):
                    setattr(barang, key, value)
            catat_log(f"Aksi Admin: Memperbarui data barang dengan ID {id_barang}.")
            save_to_disk()
            return True
    return False

def catat_klaim_log(nama_barang, id_barang, nama_pengambil):
    catat_log(f"Klaim Sukses: {nama_barang} (ID: {id_barang}) telah diserahkan kepada {nama_pengambil}.")
    save_to_disk() # Amankan data ke disk

def get_log():
    return st.session_state.audit_log