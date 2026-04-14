# browser.py
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import tkinter as tk
from tkinter import messagebox, filedialog
import os
from config import CHROMEDRIVER_PATH


def init_browser():
    chrome_options = Options()

    # --- GENEL AYARLAR ---
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    # Bot detection azaltma
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)

    # Stabilite
    chrome_options.add_argument("--disable-features=OptimizationGuideModelDownloading")
    chrome_options.add_argument("--disable-features=AutofillServerCommunication")

    driver = None

    # GUI root (messagebox için)
    root = tk.Tk()
    root.withdraw()

    # -----------------------------
    # CHROMEDRIVER BUL
    # -----------------------------
    driver_path = CHROMEDRIVER_PATH if os.path.exists(CHROMEDRIVER_PATH) else None

    while not driver_path:
        messagebox.showinfo(
            "Chromedriver Gerekli",
            "chromedriver.exe bulunamadı.\nLütfen dosyayı seçin."
        )

        selected = filedialog.askopenfilename(
            title="chromedriver.exe seçin",
            filetypes=[("ChromeDriver", "*.exe")]
        )

        if not selected:
            messagebox.showerror("Hata", "Chromedriver seçilmeden devam edilemez!")
            return None

        if os.path.exists(selected):
            driver_path = selected

    # -----------------------------
    # DRIVER BAŞLAT
    # -----------------------------
    try:
        service = Service(driver_path)
        driver = webdriver.Chrome(service=service, options=chrome_options)
        print("✓ Chrome başlatıldı")

    except Exception as e:
        messagebox.showerror("Chrome Hatası", str(e))
        return None

    # -----------------------------
    # BOT TESPİTİNİ AZALT
    # -----------------------------
    try:
        driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
    except:
        pass

    return driver


# -----------------------------
# YARDIMCI FIND (OPSİYONEL)
# -----------------------------
def safe_find(driver, by, value, timeout=10):
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    try:
        return WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
    except Exception as e:
        print(f"❌ Element bulunamadı: {value} ({type(e).__name__})")
        return None