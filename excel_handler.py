# excel_handler.py
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import os
from config import EXCEL_COLUMN_NAME


def select_excel_file():
    """Kullanıcıdan Excel dosyası seçmesini ister"""
    root = tk.Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(
        title="Excel dosyasını seçin",
        filetypes=[("Excel Dosyaları", "*.xlsx *.xls")]
    )

    if not file_path or not os.path.exists(file_path):
        messagebox.showerror("Hata", "Geçerli bir Excel dosyası seçilmedi!")
        return None

    return file_path


def read_okul_nos(excel_path):
    """Excel'den okul numaralarını güvenli şekilde okur"""

    root = tk.Tk()
    root.withdraw()

    try:
        # --- EXCEL OKU ---
        df = pd.read_excel(excel_path)

        if df.empty:
            messagebox.showerror("Hata", "Excel dosyası boş!")
            return []

        # --- SÜTUN KONTROL ---
        if EXCEL_COLUMN_NAME not in df.columns:
            available = list(df.columns)

            chosen = simpledialog.askstring(
                "Sütun Seçimi",
                f"'{EXCEL_COLUMN_NAME}' sütunu bulunamadı!\n\n"
                f"Mevcut sütunlar:\n{available}\n\n"
                f"Kullanılacak sütun adını yazın:"
            )

            if not chosen or chosen not in df.columns:
                messagebox.showerror("Sütun Hatası", "Geçerli sütun seçilmedi!")
                return []

            column_name = chosen
        else:
            column_name = EXCEL_COLUMN_NAME

        # --- VERİ TEMİZLEME (KRİTİK) ---
        okul_nos = (
            df[column_name]
            .dropna()
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)  # 12345.0 → 12345
            .str.strip()
        )

        # --- BOŞ VE GEÇERSİZ TEMİZLE ---
        okul_nos = [no for no in okul_nos if no and no != "nan"]

        # --- DUPLICATE TEMİZLE ---
        okul_nos = list(dict.fromkeys(okul_nos))

        if not okul_nos:
            messagebox.showerror("Hata", "Geçerli okul numarası bulunamadı!")
            return []

        print(f"✓ Excel'den {len(okul_nos)} öğrenci okundu.")
        return okul_nos

    except Exception as e:
        messagebox.showerror("Excel Okuma Hatası", str(e))
        return []