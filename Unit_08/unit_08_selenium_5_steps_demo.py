# ============================================================
#
# 示範：Selenium 爬取資料五步驟 —— 先抓一筆名言
# 練習網站：https://quotes.toscrape.com/js/
#   Step 1 開瀏覽器      webdriver.Chrome()（Selenium Manager 自動處理驅動）
#   Step 2 開網頁        driver.get(URL)
#   Step 3 等元素出現    WebDriverWait(...).until(EC....)
#   Step 4 找元素、取值  先找第一張名言卡片（容器），再在卡片裡找 名言、作者、標籤
#   Step 5 關瀏覽器      driver.quit()（放在 finally）
#
# ============================================================
import logging
import sys
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://quotes.toscrape.com/js/"
BASE_DIR = Path(__file__).parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit08_demo_FirstSelenium.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

driver = None
try:
    # Step 1: 開瀏覽器
    driver = webdriver.Chrome()

    # Step 2: 開網頁
    driver.get(URL)
    logging.info("網頁標題：%s", driver.title)

    # Step 3: 等第一張名言卡片出現（最多等 10 秒），等超過 10 秒丟例外處理
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.quote"))
    )

    # Step 4: 找元素、取值
    # 4-1 容器：find_element（單數）只回傳第一個符合的元素
    quote_box = driver.find_element(By.CSS_SELECTOR, "div.quote")

    # 4-2 在這張卡片裡找三個欄位（用 quote_box.，不是 driver.）
    text = quote_box.find_element(By.CSS_SELECTOR, "span.text").text
    author = quote_box.find_element(By.CSS_SELECTOR, "small.author").text
    tag_elements = quote_box.find_elements(By.CSS_SELECTOR, "a.tag")    # 標籤有好幾個 → find_elements
    tags = [t.text for t in tag_elements]

    # 4-3 整理成一筆 dict（之後練習會一筆一筆加進 list）
    quote = {"text": text, "author": author, "tags": tags}
    logging.info("名言：%s", quote["text"])
    logging.info("作者：%s", quote["author"])
    logging.info("標籤：%s", quote["tags"])

except TimeoutException:
    logging.error("10 秒內沒等到 div.quote：網路太慢或選擇器寫錯")
    sys.exit(1)
except WebDriverException as e:
    logging.error("Selenium 錯誤：%s", e.msg)
    sys.exit(1)
finally:
    # Step 5: 關瀏覽器（不管成功失敗都要關）
    if driver:
        driver.quit()
