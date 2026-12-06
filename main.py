"""
File main.py
Entry point (titik masuk utama) untuk menjalankan aplikasi desktop SiLaundry.
"""

import tkinter as tk
from app.ui import LaundryApp


def main():
    """Inisialisasi root window Tkinter dan jalankan aplikasi SiLaundry."""
    root = tk.Tk()
    app = LaundryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()