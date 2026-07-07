import random
import string
import qrcode
from io import BytesIO

def generate_receipt_id():
    """Menghasilkan ID Struk unik (misal: REC-A8F9K2)"""
    karakter = string.ascii_uppercase + string.digits
    kode_acak = ''.join(random.choices(karakter, k=6))
    return f"REC-{kode_acak}"

def generate_item_id():
    """Menghasilkan ID Barang unik (misal: ITM-X8K2)"""
    karakter = string.ascii_uppercase + string.digits
    kode_acak = ''.join(random.choices(karakter, k=4))
    return f"ITM-{kode_acak}"

def censor_phone(phone):
    """Menyensor nomor HP untuk pengguna biasa"""
    if phone and len(phone) >= 8:
        return phone[:4] + "****" + phone[-3:]
    return phone

def generate_qr(data_text):
    """Fungsi ajaib untuk mengubah teks menjadi gambar QR Code"""
    qr = qrcode.QRCode(version=1, box_size=5, border=2)
    qr.add_data(data_text)
    qr.make(fit=True)
    # Typo garis bawah sudah diperbaiki di sini!
    img = qr.make_image(fill_color="black", back_color="white")
    
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()