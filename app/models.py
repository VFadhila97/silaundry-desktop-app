"""
Modul models.py
Berisi definisi class utama untuk merepresentasikan entitas data
pada aplikasi SiLaundry (Sistem Informasi Manajemen Laundry Kiloan).
"""

from typing import Optional


class PesananLaundry:
    """
    Class untuk merepresentasikan satu data transaksi pesanan laundry.
    """

    TARIF_LAYANAN = {
        "Reguler": 6000,
        "Express": 10000,
        "Setrika": 4000,
    }

    def __init__(
        self,
        no_nota: str,
        nama_pelanggan: str,
        layanan: str,
        berat_kg: float,
        total_harga: Optional[int] = None,
        status: str = "Proses",
    ):
        self.no_nota = no_nota
        self.nama_pelanggan = nama_pelanggan
        self.layanan = layanan
        self.berat_kg = float(berat_kg)
        self.status = status

        hitung_otomatis = lambda b, tarif: int(round(b * tarif))
        if total_harga is None:
            tarif_per_kg = self.TARIF_LAYANAN.get(layanan, 6000)
            self.total_harga = hitung_otomatis(self.berat_kg, tarif_per_kg)
        else:
            self.total_harga = int(total_harga)

    def to_dict(self) -> dict:
        return {
            "no_nota": self.no_nota,
            "nama_pelanggan": self.nama_pelanggan,
            "layanan": self.layanan,
            "berat_kg": self.berat_kg,
            "total_harga": self.total_harga,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "PesananLaundry":
        return cls(
            no_nota=data["no_nota"],
            nama_pelanggan=data["nama_pelanggan"],
            layanan=data["layanan"],
            berat_kg=float(data["berat_kg"]),
            total_harga=int(data["total_harga"]),
            status=data["status"],
        )