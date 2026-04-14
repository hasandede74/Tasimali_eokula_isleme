# config.py
import os

BASE_URL = "https://mebbis.meb.gov.tr/"
EXCEL_COLUMN_NAME = "Öğrenci No"     # Excel'deki sütun adı (kesin bu şekilde olacak)
PLANLAMA_YILI = "2026-2027"

# Çıktı dosyası
ISLENEN_TXT = "output/islenen_ogrenciler.txt"

# Bekleme süreleri (saniye)
WAIT_SHORT = 2
WAIT_MEDIUM = 5
WAIT_LONG = 12      # Mebbis yavaş olduğu için biraz artırdım
WAIT_PAGE_LOAD = 8

# Dosya yolları
CHROMEDRIVER_PATH = "chromedriver.exe"   # Aynı klasörde ise
