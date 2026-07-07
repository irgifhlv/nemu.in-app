from abc import ABC, abstractmethod
from datetime import datetime, timedelta

class Barang(ABC):
    def __init__(self, id_barang, nama, lokasi_temu, nama_penemu, kontak_penemu, tipe_laporan="Penemuan"):
        self.__id_barang = id_barang
        self.nama = nama
        self.lokasi_temu = lokasi_temu
        self.nama_penemu = nama_penemu
        self.kontak_penemu = kontak_penemu
        self.tipe_laporan = tipe_laporan
        self.lokasi_simpan = ""
        self.tanggal_temu = datetime.now().strftime("%d-%m-%Y %H:%M")
        
        # Hitung tanggal kadaluarsa (30 hari dari laporan dibuat)
        self.tanggal_kadaluarsa = (datetime.now() + timedelta(days=30)).strftime("%d-%m-%Y %H:%M")
        
        self.status = "DITEMUKAN" if tipe_laporan == "Penemuan" else "DICARI"
        self.foto = None 
        
        # Atribut untuk Pencatatan Klaim
        self.nama_penerima = None
        self.kontak_penerima = None
        self.foto_bukti_klaim = None

    def get_id_barang(self):
        return self.__id_barang

    # FITUR BARU: Encapsulation untuk Sensor Privasi Nomor HP
    def get_kontak_tersensor(self):
        if self.kontak_penemu and len(self.kontak_penemu) >= 8:
            return self.kontak_penemu[:4] + "****" + self.kontak_penemu[-4:]
        return self.kontak_penemu
        
    def is_expired(self):
        if not hasattr(self, 'tanggal_kadaluarsa'):
            return False
        try:
            exp_date = datetime.strptime(self.tanggal_kadaluarsa, "%d-%m-%Y %H:%M")
            return datetime.now() > exp_date
        except:
            return False

    @abstractmethod
    def verifikasi_kepemilikan(self, bukti_klaim):
        pass

class BarangUmum(Barang):
    def __init__(self, id_barang, nama, lokasi_temu, nama_penemu, kontak_penemu, ciri_khusus, kata_kunci, foto=None, tipe_laporan="Penemuan"):
        super().__init__(id_barang, nama, lokasi_temu, nama_penemu, kontak_penemu, tipe_laporan)
        self.ciri_khusus = ciri_khusus
        self.__kata_kunci = kata_kunci
        self.foto = foto

    def verifikasi_kepemilikan(self, bukti_klaim):
        return bukti_klaim == self.__kata_kunci

class DokumenPenting(Barang):
    def __init__(self, id_barang, nama, lokasi_temu, nama_penemu, kontak_penemu, nomor_identitas, nama_pemilik, foto=None, tipe_laporan="Penemuan"):
        super().__init__(id_barang, nama, lokasi_temu, nama_penemu, kontak_penemu, tipe_laporan)
        self.nomor_identitas = nomor_identitas
        self.nama_pemilik = nama_pemilik
        self.foto = foto

    def verifikasi_kepemilikan(self, bukti_klaim):
        return bukti_klaim == self.nomor_identitas