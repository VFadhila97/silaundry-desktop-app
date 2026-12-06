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


def cari_by_nota_binary(
    daftar_pesanan: List[PesananLaundry], target_nota: str
) -> Optional[PesananLaundry]:
    """
    Mencari satu pesanan spesifik berdasarkan Nomor Nota menggunakan Binary Search.
    Data terlebih dahulu diurutkan berdasarkan no_nota agar Binary Search valid.
    Kompleksitas waktu: O(log n) — lebih cepat dibanding Linear Search O(n).
    """
    # Urutkan data berdasarkan no_nota menggunakan lambda sebelum Binary Search
    data_terurut = urutkan_pesanan(
        daftar_pesanan, key_func=lambda p: p.no_nota.lower()
    )

    kiri = 0
    kanan = len(data_terurut) - 1
    target = target_nota.strip().lower()

    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        nota_tengah = data_terurut[tengah].no_nota.lower()

        if nota_tengah == target:
            return data_terurut[tengah]
        elif nota_tengah < target:
            kiri = tengah + 1
        else:
            kanan = tengah - 1

    return None


# ==========================================
# 2. ALGORITMA PENGURUTAN (SORTING)
# ==========================================

def urutkan_pesanan(
    daftar_pesanan: List[PesananLaundry],
    key_func: Callable[[PesananLaundry], Any] = lambda p: p.no_nota,
    descending: bool = False,
) -> List[PesananLaundry]:
    """
    Mengurutkan daftar objek PesananLaundry menggunakan algoritma Merge Sort.
    Menggunakan parameter 'key_func' (default berupa lambda) untuk menentukan
    atribut yang dijadikan patokan pengurutan.
    """
    if len(daftar_pesanan) <= 1:
        return daftar_pesanan[:]

    tengah = len(daftar_pesanan) // 2
    bagian_kiri = urutkan_pesanan(daftar_pesanan[:tengah], key_func, descending)
    bagian_kanan = urutkan_pesanan(daftar_pesanan[tengah:], key_func, descending)

    return _gabung_merge(bagian_kiri, bagian_kanan, key_func, descending)


def _gabung_merge(
    kiri: List[PesananLaundry],
    kanan: List[PesananLaundry],
    key_func: Callable[[PesananLaundry], Any],
    descending: bool,
) -> List[PesananLaundry]:
    """Fungsi pembantu untuk menggabungkan dua list terurut pada Merge Sort."""
    hasil = []
    i = j = 0

    while i < len(kiri) and j < len(kanan):
        nilai_kiri = key_func(kiri[i])
        nilai_kanan = key_func(kanan[j])

        kondisi = (
            nilai_kiri >= nilai_kanan if descending else nilai_kiri <= nilai_kanan
        )
        if kondisi:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1

    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


# ==========================================
# 3. FUNGSI LANJUTAN (*args & **kwargs)
# ==========================================

def hitung_total_omzet(*nominal_pesanan: int) -> int:
    """
    Menghitung total akumulasi pendapatan menggunakan konsep *args.
    Dapat menerima jumlah argumen nominal yang bervariasi.
    """
    total = 0
    for nominal in nominal_pesanan:
        total += nominal
    return total


def filter_pesanan(
    daftar_pesanan: List[PesananLaundry], **kriteria: str
) -> List[PesananLaundry]:
    """
    Menyaring daftar pesanan berdasarkan kriteria fleksibel menggunakan **kwargs.
    Contoh pemanggilan: filter_pesanan(data, layanan="Express", status="Proses")
    """
    hasil = []

    for pesanan in daftar_pesanan:
        cocok = True
        for kunci, nilai in kriteria.items():
            # Abaikan jika filter kosong atau bernilai 'Semua'
            if not nilai or nilai == "Semua":
                continue

            nilai_atribut = getattr(pesanan, kunci, None)
            if nilai_atribut is None or str(nilai_atribut).lower() != str(nilai).lower():
                cocok = False
                break

        if cocok:
            hasil.append(pesanan)

    return hasil