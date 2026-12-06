"""
Modul storage.py
Mengatur proses membaca dan menyimpan data pesanan laundry ke file CSV
secara permanen menggunakan context manager 'with open()'.
"""

import csv
import os
from typing import List
from app.models import PesananLaundry

FILE_PATH = "data/data_laundry.csv"

KOLOM_CSV = [
    "no_nota",
    "nama_pelanggan",
    "layanan",
    "berat_kg",
    "total_harga",
    "status",
]


def inisialisasi_file(path: str = FILE_PATH) -> None:
    """Membuat folder 'data' dan file CSV baru jika belum ada."""
    folder = os.path.dirname(path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder)

    if not os.path.exists(path):
        with open(path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=KOLOM_CSV)
            writer.writeheader()


def muat_semua_pesanan(path: str = FILE_PATH) -> List[PesananLaundry]:
    """Membaca seluruh data dari file CSV (mode 'r') menjadi list objek PesananLaundry."""
    daftar_pesanan = []

    try:
        with open(path, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for baris in reader:
                pesanan = PesananLaundry.from_dict(baris)
                daftar_pesanan.append(pesanan)

    except FileNotFoundError:
        inisialisasi_file(path)

    except (ValueError, KeyError) as error:
        print(f"Peringatan: Ada data rusak di dalam file CSV ({error}).")

    return daftar_pesanan


def simpan_semua_pesanan(
    daftar_pesanan: List[PesananLaundry], path: str = FILE_PATH
) -> None:
    """Menyimpan ulang seluruh list objek PesananLaundry ke file CSV (mode 'w')."""
    inisialisasi_file(path)

    with open(path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=KOLOM_CSV)
        writer.writeheader()
        for pesanan in daftar_pesanan:
            writer.writerow(pesanan.to_dict())


def tambah_satu_pesanan(pesanan: PesananLaundry, path: str = FILE_PATH) -> None:
    """Menambahkan satu baris pesanan baru ke file CSV menggunakan mode append ('a')."""
    inisialisasi_file(path)

    with open(path, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=KOLOM_CSV)
        writer.writerow(pesanan.to_dict())