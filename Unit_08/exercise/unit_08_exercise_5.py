# ============================================================
#
# 任務：單純用 Selenium 抓中央氣象署縣市預報，且存成 cwa_county_forecast.csv 。
# 網站：https://www.cwa.gov.tw/V8/C/W/County/County.html?CID=63（臺北市）
#     「今明 36 小時」三個時段的溫度、體感描述是 JavaScript 畫出來的（Ctrl+U 搜不到）

# 步驟：
#   Step 1–3 開瀏覽器 → 開網頁 → 等 ul.to-to 裡的時段（li）出現
#   Step 4   縣市：網頁標題「臺北市 - 縣市預報 | …」取「 - 」前面
#            每個時段 li 取：時段名稱 span.title、時間區間（span.title 的 title 屬性）、
#            攝氏溫度 span.tem-C（"24 - 30" → 最低、最高）、體感描述 span.text
#            ※ 時段名稱會隨查詢時間改變（例：今日白天／今晚明晨／明日白天）
#            ※ 這頁有兩組 ul.to-to，第一組是隱藏的（.text 會拿到空字串）→ 只留 is_displayed() 的 li
#   Step 5   driver.quit() 放 finally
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

URL = "https://www.cwa.gov.tw/V8/C/W/County/County.html?CID=63"
SOURCE = "交通部中央氣象署（www.cwa.gov.tw）"
PERIOD = (By.CSS_SELECTOR, "ul.to-to li")
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "cwa_county_forecast.csv"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit_08_exercise_5.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

rows = []
driver = None
try:
    # Step 1: 開啟瀏覽器
    driver = webdriver.Chrome()

    # Step 2: 開啟網頁
    driver.get(URL)

    # Step 3: 等「今明 36 小時」的時段出現，而且要「看得見」（最多 15 秒）
    WebDriverWait(driver, 15).until(
        lambda d: any(li.is_displayed() for li in d.find_elements(*PERIOD))
    )

    # Step 4: 找元素、取值
    county = driver.title.split(" - ")[0]                  # 「臺北市 - 縣市預報 | …」→ 臺北市
    periods = [li for li in driver.find_elements(*PERIOD) if li.is_displayed()]   # 只留看得見的
    for li in periods:
        title_el = li.find_element(By.CSS_SELECTOR, "span.title")
        temp_c = li.find_element(By.CSS_SELECTOR, "span.tem-C").text   # "24 - 30"
        low, high = [int(x) for x in temp_c.split("-")]
        rows.append({
            "county": county,
            "period": title_el.text,                         # 今日白天／今晚明晨／明日白天…
            "time_range": title_el.get_attribute("title"),   # 12/08-06:00 ~ 12/08-18:00
            "min_c": low,
            "max_c": high,
            "comfort": li.find_element(By.CSS_SELECTOR, "span.text").text,  # 舒適至悶熱
            "source": SOURCE,
        })
        logging.info("%s %s：%d～%d°C，%s", county, rows[-1]["period"], low, high, rows[-1]["comfort"])

except TimeoutException:
    logging.error("15 秒內沒等到時段資料：網站改版或網路太慢")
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
logging.info("已存 %s：%d 筆", CSV_PATH.name, len(df))
if len(df) != 3:
    logging.warning("預期 3 個時段，實際 %d 個，請檢查", len(df))
