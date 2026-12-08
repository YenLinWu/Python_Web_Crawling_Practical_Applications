# ============================================================
#
# Unit 08 Demo 05：無頭模式出錯了，怎麼知道發生什麼事？——留下三樣證據
# 練習網站：https://quotes.toscrape.com/js/
# 重點：
#   ① 無頭模式：options.add_argument("--headless=new")；設定視窗大小，截圖才完整
#   ② 正常時：存一張截圖 screenshots/ok_時間.png，確認畫面跟想的一樣
#   ③ 出錯時（這裡故意寫錯選擇器）：在 except 裡存三樣證據到 errors/
#        - 截圖      錯誤_時間.png      → 當下畫面長什麼樣
#        - 網頁原始碼 錯誤_時間.html     → 當下 HTML（可以用 BS4 再檢查）
#        - log       錯誤訊息＋網址＋證據檔名
#      三樣用同一個時間戳記命名，事後好對照
# 過程用 logging 記錄到 unit08_demo_HeadlessEvidence.log
#
# ============================================================
import logging
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://quotes.toscrape.com/js/"
BASE_DIR = Path(__file__).parent
SHOT_DIR = BASE_DIR / "screenshots"
ERROR_DIR = BASE_DIR / "errors"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit08_demo_HeadlessEvidence.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)


def save_evidence(driver, label):
    """
    出錯時留下截圖＋網頁原始碼，回傳檔名前綴
    """    
    ERROR_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = ERROR_DIR / f"{label}_{stamp}"
    driver.save_screenshot(str(prefix.with_suffix(".png")))
    prefix.with_suffix(".html").write_text(driver.page_source, encoding="utf-8")
    logging.error("證據已存：%s.png／.html（網址 %s）", prefix.name, driver.current_url)
    return prefix


# 無頭模式＋固定視窗大小
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--window-size=1280,900")

driver = None
try:
    driver = webdriver.Chrome(options=options)
    driver.get(URL)
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote")))

    # 執行正常時也可留一張截圖確認
    SHOT_DIR.mkdir(exist_ok=True)
    ok_png = SHOT_DIR / f"ok_{datetime.now():%Y%m%d_%H%M%S}.png"
    driver.save_screenshot(str(ok_png))
    logging.info("正常：抓到 %d 句，截圖 %s",
                 len(driver.find_elements(By.CSS_SELECTOR, "div.quote")), ok_png.name)

    # 特意寫錯選擇器（div.quotes 多了 s）→ 等 3 秒後 TimeoutException
    try:
        WebDriverWait(driver, 3).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.quotes")))
    except TimeoutException:
        logging.error("等不到 div.quotes（3 秒）→ 留下證據")
        save_evidence(driver, "timeout_quotes")

except WebDriverException as e:
    logging.error("Selenium 錯誤：%s", e.msg)
    if driver:
        save_evidence(driver, "webdriver_error")
finally:
    if driver:
        driver.quit()
