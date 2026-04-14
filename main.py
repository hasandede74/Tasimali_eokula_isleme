# main.py
import time
import tkinter as tk
from tkinter import messagebox
import os
import traceback

from browser import init_browser
from excel_handler import select_excel_file, read_okul_nos
from meb_operations import MebOperations
from config import BASE_URL, ISLENEN_TXT


def main():
    print("=== MEB Taşımalı Öğrenci Otomasyonu Başlatılıyor ===\n")

    # GUI root (messagebox için gerekli)
    root = tk.Tk()
    root.withdraw()

    # 1. Tarayıcıyı başlat
    driver = init_browser()

    if not driver:
        messagebox.showerror("Bağlantı Hatası", "Chrome başlatılamadı!")
        return

    try:
        driver.get("chrome://version")
        print("✓ Chrome bağlantısı başarılı.")
    except Exception as e:
        messagebox.showerror("Bağlantı Hatası", f"Chrome'a bağlanılamadı: {e}")
        return

    try:
        # 2. Mebbis sayfasına git
        print("Mebbis sayfasına yönlendiriliyor...")
        driver.get(BASE_URL)

        print("\n" + "=" * 60)
        print("CHROME AÇILDI!")
        print("Lütfen Mebbis'e giriş yapın")
        print("Giriş yaptıktan sonra ENTER'a basın...")
        print("=" * 60)

        input()

        print("\nGiriş tamamlandı varsayılıyor...\n")

        # 3. Excel seç
        excel_path = select_excel_file()
        okul_nos = read_okul_nos(excel_path)

        if not okul_nos:
            messagebox.showerror("Hata", "Excel dosyasında veri yok!")
            return

        print(f"Toplam {len(okul_nos)} öğrenci işlenecek.\n")

        # 4. MEB operasyon başlat
        meb = MebOperations(driver)

        islenenler = []
        basarili = 0
        basarisiz = 0

        # 5. Loop
        for i, okul_no in enumerate(okul_nos, 1):
            print(f"[{i}/{len(okul_nos)}] → {okul_no}")

            try:
                # --- ARAMA ---
                if not meb.search_student(okul_no):
                    print("   ❌ Arama başarısız")
                    basarisiz += 1
                    continue

                # --- SONUÇ KONTROL ---
                if not meb.check_search_result():
                    print("   ❌ Öğrenci yok / aktif değil")
                    basarisiz += 1
                    continue

                # --- İLK ÖĞRENCİ NAVİGASYONU ---
                if meb.is_first_student:
                    if not meb.go_to_genel_bilgileri():
                        print("   ❌ Menü geçiş hatası")
                        basarisiz += 1
                        continue

                # --- FORM DOLDUR ---
                if meb.fill_and_save_yemek_form():
                    print("   ✅ KAYDEDİLDİ")
                    basarili += 1
                    islenenler.append(okul_no)
                else:
                    print("   ❌ Kaydet başarısız")
                    basarisiz += 1

            except Exception as e:
                print(f"   ❌ HATA: {e}")
                traceback.print_exc()
                basarisiz += 1

                # Sayfa bozulduysa recover
                try:
                    driver.refresh()
                    time.sleep(2)
                except:
                    pass

        # 6. RAPOR
        print("\n" + "=" * 60)
        print("İŞLEM TAMAMLANDI")
        print(f"Toplam   : {len(okul_nos)}")
        print(f"Başarılı : {basarili}")
        print(f"Başarısız: {basarisiz}")
        print("=" * 60)

        # 7. TXT KAYIT
        if islenenler:
            os.makedirs("output", exist_ok=True)

            with open(ISLENEN_TXT, "w", encoding="utf-8") as f:
                f.write("İşlenen Öğrenciler\n")
                f.write("=" * 30 + "\n")
                for no in islenenler:
                    f.write(no + "\n")

            print("✓ TXT kaydedildi")

        # 8. SON MESAJ
        messagebox.showinfo(
            "Tamamlandı",
            f"Başarılı: {basarili}\nBaşarısız: {basarisiz}"
        )

    except Exception as e:
        messagebox.showerror("KRİTİK HATA", str(e))
        print("KRİTİK:", e)

    finally:
        print("\nENTER → çıkış")
        input()
        # driver.quit()  # istersen aç

# ENTRY
if __name__ == "__main__":
    main()