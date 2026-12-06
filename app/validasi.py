"""
Modul validasi.py
Berisi fungsi-fungsi validasi untuk memastikan data input pengguna
memenuhi batas aturan bisnis sebelum diproses atau disimpan.
"""
from typing import List
from app.models import PesananLaundry


def validasi_input_pesanan(
    no_nota: str,
    nama_pelanggan: str,
    layanan: str,
    berat_str: str,
    daftar_eksisting: List[PesananLaundry],
    mode_edit: bool = False,
) -> float:
     
     # Pastikan konstanta tarif layanan tersedia di model
    assert len(PesananLaundry.TARIF_LAYANAN) > 0, "Daftar tarif layanan kosong!"

    # 1. Validasi field wajib diisi (tidak boleh kosong/spasi saja)
    if not no_nota.strip():
        raise ValueError("Nomor Nota wajib diisi!")

    if not nama_pelanggan.strip():
        raise ValueError("Nama Pelanggan wajib diisi!")

    if layanan not in PesananLaundry.TARIF_LAYANAN:
        raise ValueError(f"Jenis layanan '{layanan}' tidak tersedia!")

    # 2. Validasi duplikasi Nomor Nota (khusus saat tambah data baru)
    if not mode_edit:
        for pesanan in daftar_eksisting:
            if pesanan.no_nota.lower() == no_nota.strip().lower():
                raise ValueError(f"Nomor Nota '{no_nota}' sudah terdaftar!")

    try:
        berat = float(berat_str)
    except ValueError:
        raise ValueError("Berat cucian harus berupa angka (contoh: 2.5)!")

    if berat <= 0:
        raise ValueError("Berat cucian harus lebih dari 0 kg!")

    return berat