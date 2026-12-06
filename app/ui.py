"""
Modul ui.py
Berisi class utama kedua (LaundryApp) untuk membangun antarmuka pengguna grafis (GUI)
berbasis Tkinter dengan tampilan modern, fullscreen/maximized, dan terhubung
dengan modul storage, validasi, serta services.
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
    Mengelola tampilan tabular data, kartu ringkasan, form transaksi,
    serta interaksi tombol dalam mode layar penuh (maximized).
    """

    # Palet warna aplikasi agar konsisten dan nyaman dilihat
    BG_UTAMA = "#f4f6f9"
    BG_KARTU = "#ffffff"
    WARNA_PRIMER = "#1e3a5f"
    WARNA_AKSEN = "#2563eb"
    WARNA_SUKSES = "#16a34a"
    WARNA_BAHAYA = "#dc2626"
    TEKS_GELAP = "#1e293b"
    TEKS_REDUP = "#64748b"

    def __init__(self, root: tk.Tk):
        """Inisialisasi jendela utama dalam mode fullscreen/maximized dan muat data CSV."""
        self.root = root
        self.root.title("SiLaundry — Sistem Informasi Manajemen Laundry Kiloan")
        self.root.configure(bg=self.BG_UTAMA)

        # Mengatur jendela agar langsung terbuka penuh (maximized/fullscreen)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            lebar = self.root.winfo_screenwidth()
            tinggi = self.root.winfo_screenheight()
            self.root.geometry(f"{lebar}x{tinggi}+0+0")

        # Pintasan tombol F11 untuk toggle fullscreen murni & Esc untuk kembali normal
        self.is_fullscreen = False
        self.root.bind("<F11>", self._toggle_fullscreen)
        self.root.bind("<Escape>", self._keluar_fullscreen)

        # Memuat data permanen dari file CSV saat aplikasi dibuka
        self.daftar_pesanan: List[PesananLaundry] = muat_semua_pesanan()

        # Variabel kontrol input form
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

        # Variabel kartu ringkasan statistik
        self.var_jml_pesanan = tk.StringVar(value="0 Pesanan")
        self.var_jml_proses = tk.StringVar(value="0 Cucian")
        self.var_total_omzet = tk.StringVar(value="Rp 0")

        self._atur_gaya_ttk()
        self._bangun_antarmuka()
        self._refresh_tabel(self.daftar_pesanan)

    def _toggle_fullscreen(self, event=None) -> None:
        """Mengaktifkan atau menonaktifkan mode fullscreen penuh dengan tombol F11."""
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)

    def _keluar_fullscreen(self, event=None) -> None:
        """Keluar dari mode fullscreen penuh saat tombol Esc ditekan."""
        self.is_fullscreen = False
        self.root.attributes("-fullscreen", False)

    def _atur_gaya_ttk(self) -> None:
        """Mengonfigurasi tema visual widget ttk (Treeview & Combobox)."""
        style = ttk.Style()
        style.theme_use("clam")

        # Gaya header tabel
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background=self.WARNA_PRIMER,
            foreground="white",
            relief="flat",
            padding=(8, 8),
        )
        style.map("Treeview.Heading", background=[("active", "#2b4c7e")])

        # Gaya isi baris tabel
        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=30,
            background=self.BG_KARTU,
            fieldbackground=self.BG_KARTU,
            foreground=self.TEKS_GELAP,
            borderwidth=0,
        )
        style.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", self.WARNA_PRIMER)],
        )

    def _bangun_antarmuka(self) -> None:
        """Menyusun tata letak header, panel form kiri, kartu statistik, dan tabel kanan."""
        # ==========================================
        # HEADER ATAS
        # ==========================================
        header = tk.Frame(self.root, bg=self.WARNA_PRIMER, padx=24, pady=14)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="SiLaundry",
            font=("Segoe UI", 18, "bold"),
            bg=self.WARNA_PRIMER,
            fg="white",
        ).pack(side=tk.LEFT)

        tk.Label(
            header,
            text="  |  Sistem Informasi Manajemen Operasional & Kasir Laundry Kiloan",
            font=("Segoe UI", 11),
            bg=self.WARNA_PRIMER,
            fg="#cbd5e1",
        ).pack(side=tk.LEFT, pady=(4, 0))

        tk.Button(
            header,
            text="⛶ Fullscreen (F11)",
            font=("Segoe UI", 9),
            bg="#2b4c7e",
            fg="white",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self._toggle_fullscreen,
        ).pack(side=tk.RIGHT)

        # ==========================================
        # KONTAINER UTAMA
        # ==========================================
        kontainer = tk.Frame(self.root, bg=self.BG_UTAMA, padx=24, pady=18)
        kontainer.pack(fill=tk.BOTH, expand=True)

        # ==========================================
        # PANEL KIRI: KARTU FORM TRANSAKSI
        # ==========================================
        frame_kiri = tk.Frame(
            kontainer,
            bg=self.BG_KARTU,
            padx=20,
            pady=20,
            highlightbackground="#cbd5e1",
            highlightthickness=1,
        )
        frame_kiri.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))

        tk.Label(
            frame_kiri,
            text="Form Transaksi Pesanan",
            font=("Segoe UI", 13, "bold"),
            bg=self.BG_KARTU,
            fg=self.WARNA_PRIMER,
        ).pack(anchor="w")

        tk.Label(
            frame_kiri,
            text="Isi detail cucian pelanggan di bawah ini",
            font=("Segoe UI", 9),
            bg=self.BG_KARTU,
            fg=self.TEKS_REDUP,
        ).pack(anchor="w", pady=(0, 14))

        # Input No. Nota
        tk.Label(
            frame_kiri, text="No. Nota (Contoh: LND-006)", font=("Segoe UI", 9, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_GELAP
        ).pack(anchor="w", pady=(2, 3))
        self.entry_nota = tk.Entry(
            frame_kiri, textvariable=self.var_nota, font=("Segoe UI", 10),
            width=32, relief="solid", bd=1
        )
        self.entry_nota.pack(pady=(0, 10), ipady=4)

        # Input Nama Pelanggan
        tk.Label(
            frame_kiri, text="Nama Pelanggan", font=("Segoe UI", 9, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_GELAP
        ).pack(anchor="w", pady=(0, 3))
        tk.Entry(
            frame_kiri, textvariable=self.var_nama, font=("Segoe UI", 10),
            width=32, relief="solid", bd=1
        ).pack(pady=(0, 10), ipady=4)

        # Pilihan Jenis Layanan
        tk.Label(
            frame_kiri, text="Paket Layanan", font=("Segoe UI", 9, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_GELAP
        ).pack(anchor="w", pady=(0, 3))
        ttk.Combobox(
            frame_kiri,
            textvariable=self.var_layanan,
            values=["Reguler", "Express", "Setrika"],
            state="readonly",
            font=("Segoe UI", 10),
            width=30,
        ).pack(pady=(0, 3), ipady=3)
        tk.Label(
            frame_kiri,
            text="Tarif: Reguler Rp6rb | Express Rp10rb | Setrika Rp4rb/kg",
            font=("Segoe UI", 8),
            bg=self.BG_KARTU,
            fg=self.TEKS_REDUP,
        ).pack(anchor="w", pady=(0, 10))

        # Input Berat (Kg)
        tk.Label(
            frame_kiri, text="Berat Timbangan (Kg)", font=("Segoe UI", 9, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_GELAP
        ).pack(anchor="w", pady=(0, 3))
        tk.Entry(
            frame_kiri, textvariable=self.var_berat, font=("Segoe UI", 10),
            width=32, relief="solid", bd=1
        ).pack(pady=(0, 10), ipady=4)

        # Pilihan Status Pengerjaan
        tk.Label(
            frame_kiri, text="Status Pengerjaan", font=("Segoe UI", 9, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_GELAP
        ).pack(anchor="w", pady=(0, 3))
        ttk.Combobox(
            frame_kiri,
            textvariable=self.var_status,
            values=["Proses", "Selesai"],
            state="readonly",
            font=("Segoe UI", 10),
            width=30,
        ).pack(pady=(0, 18), ipady=3)

        # Tombol-tombol Aksi
        tk.Button(
            frame_kiri,
            text="+ Tambah Pesanan Baru",
            bg=self.WARNA_SUKSES,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            width=30,
            pady=7,
            cursor="hand2",
            command=self._aksi_tambah,
        ).pack(pady=4)

        tk.Button(
            frame_kiri,
            text="Simpan Perubahan / Update",
            bg=self.WARNA_AKSEN,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            width=30,
            pady=7,
            cursor="hand2",
            command=self._aksi_update,
        ).pack(pady=4)

        tk.Button(
            frame_kiri,
            text="Hapus Pesanan Terpilih",
            bg=self.WARNA_BAHAYA,
            fg="white",
            font=("Segoe UI", 10),
            relief="flat",
            width=30,
            pady=6,
            cursor="hand2",
            command=self._aksi_hapus,
        ).pack(pady=4)

        tk.Button(
            frame_kiri,
            text="Bersihkan Form",
            bg="#e2e8f0",
            fg=self.TEKS_GELAP,
            font=("Segoe UI", 9),
            relief="flat",
            width=30,
            pady=6,
            cursor="hand2",
            command=self._reset_form,
        ).pack(pady=(12, 0))

        # ==========================================
        # PANEL KANAN: KARTU RINGKASAN, FILTER & TABEL
        # ==========================================
        frame_kanan = tk.Frame(kontainer, bg=self.BG_UTAMA)
        frame_kanan.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Baris 1: 3 Kartu Statistik Ringkasan (*args)
        bar_kartu = tk.Frame(frame_kanan, bg=self.BG_UTAMA)
        bar_kartu.pack(fill=tk.X, pady=(0, 14))

        self._buat_kartu_info(bar_kartu, "DATA DITAMPILKAN", self.var_jml_pesanan, self.WARNA_PRIMER)
        self._buat_kartu_info(bar_kartu, "STATUS DALAM PROSES", self.var_jml_proses, "#d97706")
        self._buat_kartu_info(
            bar_kartu, "TOTAL OMZET DITAMPILKAN", self.var_total_omzet, self.WARNA_SUKSES, terakhir=True
        )

        # Baris 2: Panel Kontrol Pencarian, Pengurutan & Filter
        panel_kontrol = tk.Frame(
            frame_kanan,
            bg=self.BG_KARTU,
            padx=14,
            pady=12,
            highlightbackground="#cbd5e1",
            highlightthickness=1,
        )
        panel_kontrol.pack(fill=tk.X, pady=(0, 12))

        # Bagian Kiri Panel Kontrol: Searching
        ttk.Combobox(
            panel_kontrol,
            textvariable=self.var_kriteria_cari,
            values=["Nama Pelanggan", "No. Nota (Binary Search)"],
            state="readonly",
            font=("Segoe UI", 9),
            width=22,
        ).pack(side=tk.LEFT, padx=(0, 6), ipady=2)

        tk.Entry(
            panel_kontrol,
            textvariable=self.var_cari,
            font=("Segoe UI", 10),
            width=22,
            relief="solid",
            bd=1,
        ).pack(side=tk.LEFT, padx=(0, 6), ipady=3)

        tk.Button(
            panel_kontrol,
            text="Cari",
            bg=self.WARNA_PRIMER,
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self._aksi_cari,
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            panel_kontrol,
            text="Reset",
            bg="#e2e8f0",
            fg=self.TEKS_GELAP,
            font=("Segoe UI", 9),
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self._aksi_tampilkan_semua,
        ).pack(side=tk.LEFT, padx=(2, 16))

        # Bagian Kanan Panel Kontrol: Filter (**kwargs) & Sorting (Merge Sort)
        ttk.Combobox(
            panel_kontrol,
            textvariable=self.var_urut,
            values=[
                "Default (No. Nota)",
                "Harga Termurah",
                "Harga Termahal",
                "Berat Terbesar",
            ],
            state="readonly",
            font=("Segoe UI", 9),
            width=19,
        ).pack(side=tk.RIGHT, ipady=2)
        panel_kontrol.children[list(panel_kontrol.children.keys())[-1]].bind(
            "<<ComboboxSelected>>", lambda e: self._aksi_urut_dan_filter()
        )

        tk.Label(
            panel_kontrol, text="Urutkan:", font=("Segoe UI", 9, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_GELAP
        ).pack(side=tk.RIGHT, padx=(10, 4))

        combo_status = ttk.Combobox(
            panel_kontrol,
            textvariable=self.var_filter_status,
            values=["Semua", "Proses", "Selesai"],
            state="readonly",
            font=("Segoe UI", 9),
            width=11,
        )
        combo_status.pack(side=tk.RIGHT, ipady=2)
        combo_status.bind("<<ComboboxSelected>>", lambda e: self._aksi_urut_dan_filter())

        tk.Label(
            panel_kontrol, text="Status:", font=("Segoe UI", 9, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_GELAP
        ).pack(side=tk.RIGHT, padx=(0, 4))

        # Baris 3: Wadah Tabel Data (ttk.Treeview + Scrollbar)
        wadah_tabel = tk.Frame(
            frame_kanan,
            bg=self.BG_KARTU,
            highlightbackground="#cbd5e1",
            highlightthickness=1,
        )
        wadah_tabel.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(wadah_tabel, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        kolom = ("no_nota", "nama", "layanan", "berat", "harga", "status")
        self.tabel = ttk.Treeview(
            wadah_tabel,
            columns=kolom,
            show="headings",
            yscrollcommand=scrollbar.set,
        )
        scrollbar.config(command=self.tabel.yview)

        self.tabel.heading("no_nota", text="No. Nota")
        self.tabel.heading("nama", text="Nama Pelanggan")
        self.tabel.heading("layanan", text="Paket Layanan")
        self.tabel.heading("berat", text="Berat (Kg)")
        self.tabel.heading("harga", text="Total Harga")
        self.tabel.heading("status", text="Status Cucian")

        self.tabel.column("no_nota", width=110, anchor="center")
        self.tabel.column("nama", width=230, anchor="w")
        self.tabel.column("layanan", width=120, anchor="center")
        self.tabel.column("berat", width=100, anchor="center")
        self.tabel.column("harga", width=140, anchor="e")
        self.tabel.column("status", width=120, anchor="center")

        # Tag warna baris belang (zebra striping)
        self.tabel.tag_configure("genap", background="#f8fafc")
        self.tabel.tag_configure("ganjil", background="#ffffff")

        self.tabel.pack(fill=tk.BOTH, expand=True)
        self.tabel.bind("<<TreeviewSelect>>", self._saat_baris_dipilih)

    def _buat_kartu_info(
        self, parent: tk.Frame, judul: str, variabel: tk.StringVar, warna_aksen: str, terakhir: bool = False
    ) -> None:
        """Membuat kartu statistik ringkasan di atas tabel."""
        kartu = tk.Frame(
            parent,
            bg=self.BG_KARTU,
            padx=16,
            pady=12,
            highlightbackground="#cbd5e1",
            highlightthickness=1,
        )
        kartu.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0 if terakhir else 0, 0 if terakhir else 12))

        tk.Label(
            kartu, text=judul, font=("Segoe UI", 8, "bold"),
            bg=self.BG_KARTU, fg=self.TEKS_REDUP
        ).pack(anchor="w")

        tk.Label(
            kartu, textvariable=variabel, font=("Segoe UI", 15, "bold"),
            bg=self.BG_KARTU, fg=warna_aksen
        ).pack(anchor="w", pady=(4, 0))

    # ==========================================
    # FUNGSI PENGELOLAAN TAMPILAN & EVENT
    # ==========================================

    def _refresh_tabel(self, data_tampil: List[PesananLaundry]) -> None:
        """Memperbarui isi tabel Treeview dan kartu statistik (*args)."""
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        daftar_nominal = []
        jumlah_proses = 0

        for idx, p in enumerate(data_tampil):
            tag_baris = "genap" if idx % 2 == 0 else "ganjil"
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
                tags=(tag_baris,),
            )
            daftar_nominal.append(p.total_harga)
            if p.status.lower() == "proses":
                jumlah_proses += 1

        # Memanggil fungsi agregasi *args untuk menghitung total pendapatan
        total = hitung_total_omzet(*daftar_nominal)
        self.var_jml_pesanan.set(f"{len(data_tampil)} Pesanan")
        self.var_jml_proses.set(f"{jumlah_proses} Cucian")
        self.var_total_omzet.set(f"Rp {total:,}")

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
        data_terfilter = filter_pesanan(
            self.daftar_pesanan, status=self.var_filter_status.get()
        )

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
        self.entry_nota.config(state="disabled")

    def _reset_form(self) -> None:
        """Membersihkan seluruh kotak input dan mengaktifkan kembali kolom No. Nota."""
        self.entry_nota.config(state="normal")
        self.var_nota.set("")
        self.var_nama.set("")
        self.var_layanan.set("Reguler")
        self.var_berat.set("")
        self.var_status.set("Proses")
        self.tabel.selection_remove(self.tabel.selection())