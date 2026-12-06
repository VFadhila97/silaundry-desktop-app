"""
Modul test_laundry.py
Pengujian unit (Unit Testing) menggunakan library unittest untuk memverifikasi
logika model, validasi input, searching, dan sorting terpisah dari UI.
"""

import unittest
from app.models import PesananLaundry
from app.validasi import validasi_input_pesanan
from app.services import (
    cari_by_nota_binary,
    cari_by_nama,
    urutkan_pesanan,
    hitung_total_omzet,
    filter_pesanan,
)


class TestSiLaundry(unittest.TestCase):
    """Class pengujian utama untuk modul logika SiLaundry."""

    def setUp(self):
        """Menyiapkan data dummy sebelum setiap metode pengujian dijalankan."""
        self.data_sample = [
            PesananLaundry("LND-003", "Citra Lestari", "Express", 2.0, status="Proses"),
            PesananLaundry("LND-001", "Andi Pratama", "Reguler", 5.0, status="Selesai"),
            PesananLaundry("LND-002", "Budi Santoso", "Setrika", 3.0, status="Proses"),
        ]

    def test_kalkulasi_harga_otomatis(self):
        """Test 1: Memastikan kalkulasi harga otomatis (lambda) sesuai tarif layanan."""
        pesanan = PesananLaundry("LND-004", "Dina", "Express", 2.5)
        # Tarif Express = Rp10.000/kg -> 2.5 * 10000 = 25000
        self.assertEqual(pesanan.total_harga, 25000)

    def test_validasi_input_error(self):
        """Test 2: Memastikan raise ValueError muncul saat berat <= 0 atau nota duplikat."""
        # Uji berat negatif
        with self.assertRaises(ValueError):
            validasi_input_pesanan(
                "LND-099", "Eko", "Reguler", "-2.0", self.data_sample
            )

        # Uji nomor nota duplikat
        with self.assertRaises(ValueError):
            validasi_input_pesanan(
                "LND-001", "Eko", "Reguler", "2.0", self.data_sample
            )

    def test_binary_search_nota(self):
        """Test 3: Menguji pencarian Binary Search berdasarkan Nomor Nota."""
        hasil_ada = cari_by_nota_binary(self.data_sample, "LND-002")
        self.assertIsNotNone(hasil_ada)
        self.assertEqual(hasil_ada.nama_pelanggan, "Budi Santoso")

        hasil_kosong = cari_by_nota_binary(self.data_sample, "LND-999")
        self.assertIsNone(hasil_kosong)

    def test_merge_sort_harga(self):
        """Test 4: Menguji pengurutan Merge Sort berdasarkan total_harga."""
        # Urutkan dari harga termurah ke termahal (ascending)
        # LND-002 (12.000), LND-003 (20.000), LND-001 (30.000)
        hasil_urut = urutkan_pesanan(
            self.data_sample, key_func=lambda p: p.total_harga, descending=False
        )
        urutan_nota = [p.no_nota for p in hasil_urut]
        self.assertEqual(urutan_nota, ["LND-002", "LND-003", "LND-001"])

    def test_hitung_total_omzet_args(self):
        """Test 5: Menguji perhitungan agregat pendapatan menggunakan *args."""
        total = hitung_total_omzet(12000, 20000, 30000)
        self.assertEqual(total, 62000)

    def test_filter_pesanan_kwargs(self):
        """Test 6: Menguji penyaringan multi-kriteria menggunakan **kwargs."""
        hasil_filter = filter_pesanan(
            self.data_sample, layanan="Express", status="Proses"
        )
        self.assertEqual(len(hasil_filter), 1)
        self.assertEqual(hasil_filter[0].no_nota, "LND-003")


if __name__ == "__main__":
    unittest.main()