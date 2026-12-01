# ============================================================
#
# 巢狀 JSON 轉 DataFrame（pd.json_normalize）
# 範例資料來源：quotes.toscrape.com（教學練習站） https://quotes.toscrape.com
# API https://quotes.toscrape.com/api/quotes?page=1
# 
# ============================================================
import logging
import sys
from pathlib import Path

import pandas as pd
import requests

URL = "https://quotes.toscrape.com/api/quotes"
HEADERS = {"User-Agent": "......"}
BASE_DIR = Path(__file__).parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit07_demo_JsonNested.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# Step 1: 擷取資料
try:
    resp = requests.get(URL, 
                        params={"page": 1}, 
                        headers=HEADERS, timeout=10)
    resp.raise_for_status()
    data = resp.json()
except requests.RequestException as e:
    logging.error("請求失敗：%s", e)
    sys.exit(1)
except ValueError:
    logging.error("回應不是 JSON")
    sys.exit(1)

# Step 2: 檢視結構：最外層是一個 dict，裡面有 quotes（名言列表）等欄位
logging.info("資料型態：%s，共 %s 筆", type(data).__name__, len(data))  
logging.info("資料的鍵值 key：%s", data.keys())

# Step 3: 檢視結構：名言在 data["quotes"]；author 是物件（dict）、tags 是陣列（list）
logging.info("資料型態：%s，共 %s 筆", type(data["quotes"]).__name__, len(data["quotes"]))  
logging.info("第 1 筆資料：%s", data["quotes"][0])

# Step 4: 攤平成 DataFrame（author.name、author.slug 變成一般欄位）
df = pd.json_normalize(data["quotes"])
logging.info("DataFrame 的資料維度 %s，欄位：%s", df.shape, df.columns.tolist())

# Step 5: tags 還是 list → 串成字串，一句一列
df["tags"] = df["tags"].str.join(";")

# Step 6: 檢視前幾筆資料
logging.info("前 3 筆資料：\n%s", df[["author.name", "tags"]].head(3).to_string(index=False))
