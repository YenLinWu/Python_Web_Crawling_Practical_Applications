# ============================================================
#
# 任務：只用 Selenium 抓 Quotes to Scrape 第一頁的每一句名言，且存成 unit_08_quotes_js_page_1.csv 。
# 練習網站：https://quotes.toscrape.com/js/
# 任務：
#   Step 1 開瀏覽器        webdriver.Chrome()
#   Step 2 開網頁          driver.get(URL)
#   Step 3 等元素出現      WebDriverWait 等 div.quote（不要用 time.sleep 猜秒數）
#   Step 4 找元素、取值    每張名言卡片取 名言、作者、標籤（多個用「；」串接）
#   Step 5 關瀏覽器        driver.quit() 放在 finally
#
# ============================================================
import logging
import sys
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://quotes.toscrape.com/js/"
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "unit_08_quotes_js_page_1.csv"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit_08_exercise_4.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

rows = []
driver = None
try:
    # Step 1: 開啟瀏覽器
    driver = webdriver.Chrome()

    # Step 2: 開網頁
    driver.get(URL)
    logging.info("網頁標題：%s", driver.title)

    # Step 3: 等名言卡片出現（最多 10 秒）
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote"))
    )

    # Step 4: 找元素、取值（先找全部卡片，再在每張卡片裡找）
    quote_boxes = driver.find_elements(By.CSS_SELECTOR, "div.quote")
    logging.info("找到 %d 張名言卡片", len(quote_boxes))
    for quote_box in quote_boxes:
        text = quote_box.find_element(By.CSS_SELECTOR, "span.text").text
        author = quote_box.find_element(By.CSS_SELECTOR, "small.author").text
        tags = [t.text for t in quote_box.find_elements(By.CSS_SELECTOR, "a.tag")]
        rows.append({"text": text, "author": author, "tags": "；".join(tags)})

except TimeoutException:
    logging.error("10 秒內沒等到 div.quote：網路太慢或選擇器寫錯")
    sys.exit(1)
except WebDriverException as e:
    logging.error("Selenium 錯誤：%s", e.msg)
    sys.exit(1)
finally:
    # Step 5: 關瀏覽器
    if driver:
        driver.quit()

df = pd.DataFrame(rows)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logging.info("已存 %s：%d 句", CSV_PATH.name, len(df))
logging.info("第 1 句：%s", rows[0] if rows else None)
if len(df) != 10:
    logging.warning("預期 10 句，實際 %d 句，請檢查", len(df))
