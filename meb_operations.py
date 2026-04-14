# meb_operations.py
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import time
from config import WAIT_SHORT, WAIT_MEDIUM, WAIT_LONG, PLANLAMA_YILI


class MebOperations:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, WAIT_LONG)
        self.is_first_student = True

    # -----------------------------
    # ÖĞRENCİ ARAMA
    # -----------------------------
    def search_student(self, okul_no: str):
        if self.is_first_student:
            input_id = "OGRMenu1_txtTCYeni"
            btn_id = "OGRMenu1_btnOgrenciAra"
        else:
            input_id = "OGRMenu1_txtTC"
            btn_id = "OGRMenu1_btnAra"

        try:
            print(f"   → {okul_no} aranıyor...")

            search_input = self.wait.until(
                EC.element_to_be_clickable((By.ID, input_id))
            )
            search_input.clear()
            search_input.send_keys(okul_no)

            btn = self.wait.until(
                EC.element_to_be_clickable((By.ID, btn_id))
            )

            # JS ile click (çok daha stabil)
            self.driver.execute_script("arguments[0].click();", btn)

            # SAYFA YENİLENME BEKLEME (KRİTİK)
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(1)

            return True

        except Exception as e:
            print(f"   ❌ Arama hatası: {e}")
            return False

    # -----------------------------
    # SONUÇ KONTROL
    # -----------------------------
    def check_search_result(self) -> bool:
        try:
            if self.is_first_student:
                tc_field = self.wait.until(
                    EC.presence_of_element_located((By.ID, "txtKisiTCKimlikNo"))
                )
                return bool(tc_field.get_attribute("value").strip())

            else:
                status_span = self.wait.until(
                    EC.presence_of_element_located((By.ID, "IOMPageHeader1_lblDurumu"))
                )
                return "( Aktif Öğrenci )" in status_span.text

        except Exception as e:
            print(f"   ❌ Sonuç kontrol hatası: {e}")
            return False

    # -----------------------------
    # MENÜ GEÇİŞİ
    # -----------------------------
    def go_to_genel_bilgileri(self):
        if not self.is_first_student:
            return True

        try:
            # Menü aç
            dosya_menu = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//span[contains(text(),'Öğrenci Dosya Bilgileri')]")
                )
            )
            self.driver.execute_script("arguments[0].click();", dosya_menu)

            time.sleep(1)

            # Alt link
            genel_link = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//a[contains(@href,'iog02002')]")
                )
            )
            self.driver.execute_script("arguments[0].click();", genel_link)

            # SAYFA YÜKLENDİ Mİ?
            self.wait.until(
                EC.presence_of_element_located((By.ID, "ddlTasimaYemek"))
            )

            print("✓ Genel Bilgileri sayfasına geçildi")

            self.is_first_student = False
            return True

        except Exception as e:
            print(f"   ❌ Menü geçiş hatası: {e}")
            return False

    # -----------------------------
    # FORM DOLDUR + KAYDET
    # -----------------------------
    def fill_and_save_yemek_form(self):
        try:
            # --- YEMEK SELECT ---
            yemek = self.wait.until(
                EC.presence_of_element_located((By.ID, "ddlTasimaYemek"))
            )
            Select(yemek).select_by_value("1")

            # --- CHECKBOX ---
            checkbox = self.wait.until(
                EC.presence_of_element_located((By.ID, "chkTasimaPalanDahilmi"))
            )
            if not checkbox.is_selected():
                self.driver.execute_script("arguments[0].click();", checkbox)

            # --- YIL SELECT ---
            yil = self.wait.until(
                EC.presence_of_element_located((By.ID, "ddlPalnlamaTasarimYil"))
            )
            Select(yil).select_by_value(PLANLAMA_YILI)

            # --- KAYDET ---
            save_btn = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//img[@alt='Kaydet']"))
            )
            self.driver.execute_script("arguments[0].click();", save_btn)

            # --- SONUÇ BEKLE ---
            self.wait.until(
                EC.text_to_be_present_in_element((By.ID, "lblHata"), "İşlem yapıldı")
            )

            print("   ✓ İşlem yapıldı")
            return True

        except Exception as e:
            print(f"   ❌ Form hatası: {e}")
            return False

    # -----------------------------
    # YEDEK KONTROL
    # -----------------------------
    def check_islem_yapildi(self) -> bool:
        try:
            lbl = self.driver.find_element(By.ID, "lblHata")
            return "İşlem yapıldı" in lbl.text
        except:
            return False