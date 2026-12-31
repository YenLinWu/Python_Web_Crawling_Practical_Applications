# ============================================================
#
# 任務：把 2010–2015 歷年得獎電影存成 oscar_films.csv 。
# 網站：Scrape This Site（公開的爬蟲練習站）
#      https://www.scrapethissite.com/pages/ajax-javascript/
#
# ============================================================
import logging
import random
import sys
import time
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://www.scrapethissite.com/pages/ajax-javascript/"
HEADERS = {"User-Agent": "......"}
YEARS = range(2010, 2016)            # 2010–2015
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "oscar_films.csv"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit_07_exercise_2.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

all_films = []
for year in YEARS:
    # Step 1: 重現 API（網址 ? 後面的部分放進 params）
    try:
        resp = requests.get(API_URL, params={"ajax": "true", "year": year},
                            headers=HEADERS, timeout=10)
        resp.raise_for_status()
        films = resp.json()
    except requests.RequestException as e:
        logging.error("%s 年請求失敗：%s", year, e)
        sys.exit(1)
    except ValueError:
        logging.error("%s 年回應不是 JSON（網址或參數抄錯了？）：%s", year, resp.url)
        sys.exit(1)

    # Step 2: 檢查結構：最外層是 list，每筆是 dict
    if year == YEARS[0]:
        logging.info("最外層：%s；第 1 筆：%s", type(films).__name__, films[0])

    # Step 3: 每年統計
    best = [f["title"].strip() for f in films if f.get("best_picture")]
    logging.info("%s 年：%s 部得獎片，最佳影片：%s", year, len(films), best[0] if best else "（無）")
    all_films.extend(films)

    time.sleep(random.uniform(1, 2))      # 節流

# Step 4: 轉成 DataFrame、清理、存檔
df = pd.DataFrame(all_films)
df["title"] = df["title"].str.strip()
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logging.info("存檔 %s：共 %s 筆，欄位 %s", CSV_PATH.name, len(df), df.columns.tolist())
