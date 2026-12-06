"""
Modul ui.py
Berisi class utama kedua (LaundryApp) untuk membangun antarmuka pengguna grafis (GUI)
berbasis Tkinter yang terhubung dengan modul storage, validasi, dan services.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List

from app.models import PesananLaundry
from app.storage import (
    muat_semua_pesanan,
    simpan_semua_pesanan,
    tambah_satu_pesanan,
)
from app.validasi import validasi_input_pesanan
from app.services import (
    cari_by_nama,
    cari_by_nota_binary,
    urutkan_pesanan,
    hitung_total_omzet,
    filter_pesanan,
)


class LaundryApp:
    """
    Class utama antarmuka aplikasi SiLaundry menggunakan Tkinter.
    Mengelola tampilan tabular data, form transaksi, serta interaksi tombol.
    """

    def __init__(self, root: tk.Tk):
        """Inisialisasi jendela utama, muat data CSV, dan bangun komponen UI."""
        self.root = root
        self.root.title("SiLaundry - Sistem Informasi Manajemen Laundry Kiloan")
        self.root.geometry("1020x580")
        self.root.resizable(False, False)

        # Memuat data permanen dari file CSV saat aplikasi dibuka
        self.daftar_pesanan: List[PesananLaundry] = muat_semua_pesanan()

        # Variabel kontrol input Tkinter
        self.var_nota = tk.StringVar()
        self.var_nama = tk.StringVar()
        self.var_layanan = tk.StringVar(value="Reguler")
        self.var_berat = tk.StringVar()
        self.var_status = tk.StringVar(value="Proses")

        # Variabel kontrol pencarian, pengurutan, dan filter
        self.var_cari = tk.StringVar()
        self.var_kriteria_cari = tk.StringVar(value="Nama Pelanggan")
        self.var_urut = tk.StringVar(value="Default (No. Nota)")
        self.var_filter_status = tk.StringVar(value="Semua")
        self.var_total_omzet = tk.StringVar(value="Total Omzet: Rp 0")

        self._bangun_antarmuka()
        self._refresh_tabel(self.daftar_pesanan)

    def _bangun_antarmuka(self) -> None:
        """Menyusun tata letak widget form kiri dan tabel data kanan."""
        # Header Judul Aplikasi
        header = tk.Frame(self.root, bg="#1f4e78", pady=12)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="SiLaundry — Manajemen Transaksi & Operasional Laundry Kiloan",
            font=("Segoe UI", 14, "bold"),
            bg="#1f4e78",
            fg="white",
        ).pack()

        # Kontainer Utama
        kontainer = tk.Frame(self.root, padx=15, pady=15)
        kontainer.pack(fill=tk.BOTH, expand=True)

        # ==========================================
        # PANEL KIRI: FORM INPUT & TOMBOL CRUD
        # ==========================================
        frame_kiri = tk.LabelFrame(
            kontainer, text=" Form Transaksi Pesanan ", font=("Segoe UI", 10, "bold"), padx=12, pady=12
        )
        frame_kiri.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))

        # Input No. Nota
        tk.Label(frame_kiri, text="No. Nota (Contoh: LND-001):").pack(anchor="w", pady=(2, 0))
        self.entry_nota = tk.Entry(frame_kiri, textvariable=self.var_nota, width=30)
        self.entry_nota.pack(pady=(0, 8))

        # Input Nama Pelanggan
        tk.Label(frame_kiri, text="Nama Pelanggan:").pack(anchor="w")
        tk.Entry(frame_kiri, textvariable=self.var_nama, width=30).pack(pady=(0, 8))

        # Pilihan Jenis Layanan
        tk.Label(frame_kiri, text="Jenis Layanan:").pack(anchor="w")
        combo_layanan = ttk.Combobox(
            frame_kiri,
            textvariable=self.var_layanan,
            values=["Reguler", "Express", "Setrika"],
            state="readonly",
            width=27,
        )
        combo_layanan.pack(pady=(0, 4))
        tk.Label(
            frame_kiri,
            text="*Reguler: 6rb | Express: 10rb | Setrika: 4rb/kg",
            font=("Segoe UI", 8),
            fg="#555555",
        ).pack(anchor="w", pady=(0, 8))

        # Input Berat (Kg)
        tk.Label(frame_kiri, text="Berat Cucian (Kg):").pack(anchor="w")
        tk.Entry(frame_kiri, textvariable=self.var_berat, width=30).pack(pady=(0, 8))

        # Pilihan Status Pengerjaan
        tk.Label(frame_kiri, text="Status Cucian:").pack(anchor="w")
        ttk.Combobox(
            frame_kiri,
            textvariable=self.var_status,
            values=["Proses", "Selesai"],
            state="readonly",
            width=27,
        ).pack(pady=(0, 15))

        # Tombol-tombol Aksi Data
        tk.Button(
            frame_kiri,
            text="+ Tambah Pesanan",
            bg="#2e7d32",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            width=26,
            pady=4,
            command=self._aksi_tambah,
        ).pack(pady=3)

        tk.Button(
            frame_kiri,
            text="Simpan Perubahan / Update",
            bg="#1565c0",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            width=26,
            pady=4,
            command=self._aksi_update,
        ).pack(pady=3)

        tk.Button(
            frame_kiri,
            text="Hapus Pesanan Terpilih",
            bg="#c62828",
            fg="white",
            font=("Segoe UI", 9),
            width=26,
            pady=4,
            command=self._aksi_hapus,
        ).pack(pady=3)

        tk.Button(
            frame_kiri,
            text="Reset Form",
            width=26,
            pady=3,
            command=self._reset_form,
        ).pack(pady=(10, 0))

        # ==========================================
        # PANEL KANAN: SEARCH, SORT, TABEL & OMZET
        # ==========================================
        frame_kanan = tk.Frame(kontainer)
        frame_kanan.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Baris 1: Pencarian (Searching)
        bar_cari = tk.LabelFrame(
            frame_kanan, text=" Pencarian & Filter Data ", font=("Segoe UI", 9, "bold"), padx=8, pady=6
        )
        bar_cari.pack(fill=tk.X, pady=(0, 8))

        ttk.Combobox(
            bar_cari,
            textvariable=self.var_kriteria_cari,
            values=["Nama Pelanggan", "No. Nota (Binary Search)"],
            state="readonly",
            width=22,
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Entry(bar_cari, textvariable=self.var_cari, width=22).pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(bar_cari, text="Cari", width=8, command=self._aksi_cari).pack(side=tk.LEFT, padx=2)
        tk.Button(bar_cari, text="Reset", width=8, command=self._aksi_tampilkan_semua).pack(
            side=tk.LEFT, padx=2
        )

        # Baris 2: Pengurutan (Sorting) & Filter Status (**kwargs)
        bar_urut = tk.Frame(frame_kanan, pady=4)
        bar_urut.pack(fill=tk.X)

        tk.Label(bar_urut, text="Urutkan:").pack(side=tk.LEFT)
        combo_urut = ttk.Combobox(
            bar_urut,
            textvariable=self.var_urut,
            values=[
                "Default (No. Nota)",
                "Harga Termurah",
                "Harga Termahal",
                "Berat Terbesar",
            ],
            state="readonly",
            width=19,
        )
        combo_urut.pack(side=tk.LEFT, padx=(4, 15))
        combo_urut.bind("<<ComboboxSelected>>", lambda e: self._aksi_urut_dan_filter())

        tk.Label(bar_urut, text="Filter Status:").pack(side=tk.LEFT)
        combo_status = ttk.Combobox(
            bar_urut,
            textvariable=self.var_filter_status,
            values=["Semua", "Proses", "Selesai"],
            state="readonly",
            width=12,
        )
        combo_status.pack(side=tk.LEFT, padx=4)
        combo_status.bind("<<ComboboxSelected>>", lambda e: self._aksi_urut_dan_filter())

        # Tabel Data (ttk.Treeview)
        kolom = ("no_nota", "nama", "layanan", "berat", "harga", "status")
        self.tabel = ttk.Treeview(frame_kanan, columns=kolom, show="headings", height=15)

        self.tabel.heading("no_nota", text="No. Nota")
        self.tabel.heading("nama", text="Nama Pelanggan")
        self.tabel.heading("layanan", text="Layanan")
        self.tabel.heading("berat", text="Berat (Kg)")
        self.tabel.heading("harga", text="Total Harga")
        self.tabel.heading("status", text="Status")

        self.tabel.column("no_nota", width=95, anchor="center")
        self.tabel.column("nama", width=185, anchor="w")
        self.tabel.column("layanan", width=95, anchor="center")
        self.tabel.column("berat", width=85, anchor="center")
        self.tabel.column("harga", width=125, anchor="e")
        self.tabel.column("status", width=95, anchor="center")

        self.tabel.pack(fill=tk.BOTH, expand=True, pady=6)
        self.tabel.bind("<<TreeviewSelect>>", self._saat_baris_dipilih)

        # Panel Bawah: Ringkasan Total Omzet (*args)
        bar_bawah = tk.Frame(frame_kanan, bg="#e8eef5", padx=10, pady=8)
        bar_bawah.pack(fill=tk.X)
        tk.Label(
            bar_bawah,
            textvariable=self.var_total_omzet,
            font=("Segoe UI", 10, "bold"),
            bg="#e8eef5",
            fg="#1f4e78",
        ).pack(side=tk.RIGHT)

    # ==========================================
    # FUNGSI PENGELOLAAN TAMPILAN & EVENT
    # ==========================================

    def _refresh_tabel(self, data_tampil: List[PesananLaundry]) -> None:
        """Memperbarui isi tabel Treeview dan menghitung ulang total omzet (*args)."""
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        daftar_nominal = []
        for p in data_tampil:
            self.tabel.insert(
                "",
                tk.END,
                values=(
                    p.no_nota,
                    p.nama_pelanggan,
                    p.layanan,
                    f"{p.berat_kg:.1f}",
                    f"Rp {p.total_harga:,}",
                    p.status,
                ),
            )
            daftar_nominal.append(p.total_harga)

        # Memanggil fungsi agregasi *args untuk menghitung total pendapatan
        total = hitung_total_omzet(*daftar_nominal)
        self.var_total_omzet.set(f"Total Omzet Ditampilkan: Rp {total:,}")

    def _aksi_tambah(self) -> None:
        """Memvalidasi input dan menambahkan pesanan baru ke CSV."""
        try:
            nota = self.var_nota.get().strip()
            nama = self.var_nama.get().strip()
            layanan = self.var_layanan.get()
            berat_valid = validasi_input_pesanan(
                nota, nama, layanan, self.var_berat.get(), self.daftar_pesanan, mode_edit=False
            )

            pesanan_baru = PesananLaundry(
                no_nota=nota,
                nama_pelanggan=nama,
                layanan=layanan,
                berat_kg=berat_valid,
                status=self.var_status.get(),
            )
            self.daftar_pesanan.append(pesanan_baru)
            tambah_satu_pesanan(pesanan_baru)

            self._refresh_tabel(self.daftar_pesanan)
            self._reset_form()
            messagebox.showinfo("Sukses", f"Pesanan {nota} berhasil ditambahkan!")

        except ValueError as err:
            messagebox.showerror("Input Tidak Valid", str(err))

    def _aksi_update(self) -> None:
        """Memperbarui data pesanan yang dipilih berdasarkan No. Nota."""
        nota_target = self.var_nota.get().strip()
        if not nota_target:
            messagebox.showwarning("Peringatan", "Pilih pesanan pada tabel terlebih dahulu!")
            return

        try:
            berat_valid = validasi_input_pesanan(
                nota_target,
                self.var_nama.get().strip(),
                self.var_layanan.get(),
                self.var_berat.get(),
                self.daftar_pesanan,
                mode_edit=True,
            )

            ditemukan = False
            for idx, p in enumerate(self.daftar_pesanan):
                if p.no_nota.lower() == nota_target.lower():
                    self.daftar_pesanan[idx] = PesananLaundry(
                        no_nota=p.no_nota,
                        nama_pelanggan=self.var_nama.get().strip(),
                        layanan=self.var_layanan.get(),
                        berat_kg=berat_valid,
                        status=self.var_status.get(),
                    )
                    ditemukan = True
                    break

            if ditemukan:
                simpan_semua_pesanan(self.daftar_pesanan)
                self._refresh_tabel(self.daftar_pesanan)
                self._reset_form()
                messagebox.showinfo("Sukses", f"Data pesanan {nota_target} berhasil diperbarui!")
            else:
                messagebox.showerror("Gagal", "Nomor Nota tidak ditemukan.")

        except ValueError as err:
            messagebox.showerror("Input Tidak Valid", str(err))

    def _aksi_hapus(self) -> None:
        """Menghapus pesanan yang dipilih dari daftar dan menyimpannya ke CSV."""
        nota_target = self.var_nota.get().strip()
        if not nota_target:
            messagebox.showwarning("Peringatan", "Pilih pesanan yang ingin dihapus pada tabel!")
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus", f"Yakin ingin menghapus pesanan {nota_target}?"
        )
        if konfirmasi:
            self.daftar_pesanan = [
                p for p in self.daftar_pesanan if p.no_nota.lower() != nota_target.lower()
            ]
            simpan_semua_pesanan(self.daftar_pesanan)
            self._refresh_tabel(self.daftar_pesanan)
            self._reset_form()

    def _aksi_cari(self) -> None:
        """Menjalankan pencarian Linear Search (Nama) atau Binary Search (No. Nota)."""
        kata_kunci = self.var_cari.get().strip()
        if not kata_kunci:
            self._refresh_tabel(self.daftar_pesanan)
            return

        kriteria = self.var_kriteria_cari.get()
        if kriteria == "No. Nota (Binary Search)":
            hasil_satu = cari_by_nota_binary(self.daftar_pesanan, kata_kunci)
            hasil = [hasil_satu] if hasil_satu else []
        else:
            hasil = cari_by_nama(self.daftar_pesanan, kata_kunci)

        self._refresh_tabel(hasil)
        if not hasil:
            messagebox.showinfo("Hasil Pencarian", "Data pesanan tidak ditemukan.")

    def _aksi_urut_dan_filter(self) -> None:
        """Mengombinasikan filter (**kwargs) dan pengurutan Merge Sort (lambda)."""
        # 1. Terapkan filter status menggunakan **kwargs
        data_terfilter = filter_pesanan(
            self.daftar_pesanan, status=self.var_filter_status.get()
        )

        # 2. Terapkan pengurutan Merge Sort sesuai pilihan pengguna
        pilihan_urut = self.var_urut.get()
        if pilihan_urut == "Harga Termurah":
            hasil = urutkan_pesanan(data_terfilter, key_func=lambda p: p.total_harga, descending=False)
        elif pilihan_urut == "Harga Termahal":
            hasil = urutkan_pesanan(data_terfilter, key_func=lambda p: p.total_harga, descending=True)
        elif pilihan_urut == "Berat Terbesar":
            hasil = urutkan_pesanan(data_terfilter, key_func=lambda p: p.berat_kg, descending=True)
        else:
            hasil = urutkan_pesanan(data_terfilter, key_func=lambda p: p.no_nota, descending=False)

        self._refresh_tabel(hasil)

    def _aksi_tampilkan_semua(self) -> None:
        """Mengembalikan tampilan tabel ke seluruh data awal."""
        self.var_cari.set("")
        self.var_filter_status.set("Semua")
        self.var_urut.set("Default (No. Nota)")
        self._refresh_tabel(self.daftar_pesanan)

    def _saat_baris_dipilih(self, event) -> None:
        """Mengisi form sebelah kiri secara otomatis saat baris tabel diklik."""
        pilihan = self.tabel.selection()
        if not pilihan:
            return

        item = self.tabel.item(pilihan[0])["values"]
        self.var_nota.set(item[0])
        self.var_nama.set(item[1])
        self.var_layanan.set(item[2])
        self.var_berat.set(item[3])
        self.var_status.set(item[5])
        self.entry_nota.config(state="disabled")  # Kunci No. Nota saat mode edit

    def _reset_form(self) -> None:
        """Membersihkan seluruh kotak input dan mengaktifkan kembali kolom No. Nota."""
        self.entry_nota.config(state="normal")
        self.var_nota.set("")
        self.var_nama.set("")
        self.var_layanan.set("Reguler")
        self.var_berat.set("")
        self.var_status.set("Proses")
        self.tabel.selection_remove(self.tabel.selection())