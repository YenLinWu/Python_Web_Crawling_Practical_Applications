# ============================================================
#
# 示範：Selenium + BS4 爬取資料
# 練習網站：https://quotes.toscrape.com/js/
#   Step 1 開瀏覽器      webdriver.Chrome()
#   Step 2 開網頁        driver.get(URL)
#   Step 3 等元素出現    WebDriverWait(...).until(EC....)
#   Step 4 拿畫好的 HTML  driver.page_source（字串）          
#   Step 5 關瀏覽器      driver.quit()（放在 finally）
#   Step 6 用 BeautifulSoup 取值：容器 → 名言、作者、標籤       
#
# ============================================================
import logging
import sys
from pathlib import Path

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://quotes.toscrape.com/js/"
BASE_DIR = Path(__file__).parent
SAMPLE_DIR = BASE_DIR / "samples"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit08_demo_PageSource.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

driver = None
try:
    # Step 1: 開啟瀏覽器
    driver = webdriver.Chrome()

    # Step 2: 開啟網頁
    driver.get(URL)
    logging.info("網頁標題：%s", driver.title)

    # Step 3: 等第一張名言卡片出現（最多等 10 秒）
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote"))
    )

    # Step 4: 拿瀏覽器畫好的 HTML（JavaScript 已經跑完）
    html = driver.page_source

except TimeoutException:
    logging.error("10 秒內沒等到 div.quote：網路太慢或選擇器寫錯")
    sys.exit(1)
except WebDriverException as e:
    logging.error("Selenium 錯誤：%s", e.msg)
    sys.exit(1)
finally:
    # Step 5: 關瀏覽器（HTML 已經拿到，後面不需要瀏覽器了）
    if driver:
        driver.quit()

# Step 6: 用 BeautifulSoup 取值
soup = BeautifulSoup(html, "html.parser")

# 6-1 容器：select_one 只回傳第一個符合的元素
quote_box = soup.select_one("div.quote")

# 6-2 在這張卡片裡找三個欄位（用 quote_box.，不是 soup.）
text = quote_box.select_one("span.text").get_text()
author = quote_box.select_one("small.author").get_text()
tag_elements = quote_box.select("a.tag")                           
tags = [t.get_text() for t in tag_elements]

# 6-3 整理成一筆 dict（和 Demo 02 一樣）
quote = {"text": text, "author": author, "tags": tags}
logging.info("名言：%s", quote["text"])
logging.info("作者：%s", quote["author"])
logging.info("標籤：%s", quote["tags"])

# 加碼：存下畫好的 HTML，之後不開瀏覽器也能重跑 Step 6（Unit 11 寫測試會用到）
SAMPLE_DIR.mkdir(exist_ok=True)
(SAMPLE_DIR / "quotes_js_page1.html").write_text(html, encoding="utf-8")
logging.info("已存檔 samples/quotes_js_page1.html")
