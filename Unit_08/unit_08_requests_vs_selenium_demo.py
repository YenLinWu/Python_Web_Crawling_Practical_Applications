# ============================================================
#
# 任務：比較 requests＋BeautifulSoup 與 Selenium 
# 網站：https://quotes.toscrape.com/js/
# 對照：
#   A. requests.get → 原始 HTML（伺服器送來的）→ div.quote 有幾個？
#   B. Selenium     → 瀏覽器跑完 JavaScript 之後的 DOM → div.quote 有幾個？
# 回扣 W3／W4：Ctrl+U（原始碼）≠ 元素面板（執行 JS 之後）
# 過程用 logging 記錄到 unit08_demo_RequestsVsSelenium.log
#
# ============================================================
import logging
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://quotes.toscrape.com/js/"
HEADERS = {"User-Agent": "..."}
BASE_DIR = Path(__file__).parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit08_demo_RequestsVsSelenium.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# A: requests → 原始 HTML
try:
    resp = requests.get(URL, headers=HEADERS, timeout=10)
    resp.raise_for_status()
except requests.RequestException as e:
    logging.error("requests 抓取失敗：%s", e)
    sys.exit(1)

html_text = resp.text
soup = BeautifulSoup(html_text, "html.parser")
n_requests = len(soup.select("div.quote"))
logging.info("A. requests：div.quote 有 %d 個", n_requests)
logging.info("   原始 HTML 裡有 'var data' 嗎？%s（資料其實藏在 <script>，Unit 07 節 2）",
             "var data" in html_text)

# B: Selenium → 瀏覽器執行 JavaScript 之後
driver = None
try:
    driver = webdriver.Chrome()
    driver.get(URL)
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote"))
    )
    n_selenium = len(driver.find_elements(By.CSS_SELECTOR, "div.quote"))
    logging.info("B. Selenium：div.quote 有 %d 個", n_selenium)
except TimeoutException:
    logging.error("10 秒內沒等到 div.quote")
    sys.exit(1)
except WebDriverException as e:
    logging.error("Selenium 開不了瀏覽器：%s（先跑 check_selenium_env.py）", e.msg)
    sys.exit(1)
finally:
    if driver:
        driver.quit()          # 一定要關，不然背景會留一堆 chrome.exe

# Step 3: 結論
logging.info("結論：requests 只拿到伺服器送來的 HTML；Selenium 拿到 JS 執行後的畫面")
