"""
Modul services.py
Berisi logika pengolahan data bisnis SiLaundry:
- Algoritma Searching (Linear Search & Binary Search)
- Algoritma Sorting (Merge Sort)
- Fungsi lanjutan dengan *args, **kwargs, dan lambda
"""

from typing import List, Optional, Callable, Any
from app.models import PesananLaundry

# ==========================================
# 1. ALGORITMA PENCARIAN (SEARCHING)
# ==========================================

def cari_by_nama(
    daftar_pesanan: List[PesananLaundry], kata_kunci: str
) -> List[PesananLaundry]:
    """
    Mencari pesanan berdasarkan nama pelanggan menggunakan Linear Search.
    Mendukung pencocokan sebagian kata (case-insensitive).
    """
    hasil = []
    kunci = kata_kunci.strip().lower()

    for pesanan in daftar_pesanan:
        if kunci in pesanan.nama_pelanggan.lower():
            hasil.append(pesanan)

    return hasil

