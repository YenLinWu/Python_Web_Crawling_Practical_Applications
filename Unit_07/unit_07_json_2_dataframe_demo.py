# ============================================================
#
# 扁平 JSON 轉 DataFrame（pd.DataFrame＋pd.to_numeric）
# 範例資料來源：經濟部水利署「自來水生活用水量統計」 https://data.gov.tw/dataset/8316（政府資料開放授權條款－第 1 版）
# API https://opendata.wra.gov.tw/api/v2/76249361-736b-449d-9d96-2c74b5013b93?format=JSON
# 
# ============================================================
import logging
import sys
from pathlib import Path

import pandas as pd
import requests

URL = "https://opendata.wra.gov.tw/api/v2/76249361-736b-449d-9d96-2c74b5013b93"
HEADERS = {"User-Agent": "......"}
BASE_DIR = Path(__file__).parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit07_demo_JsonFlat.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# Step 1: 擷取資料
try:
    resp = requests.get(URL, 
                        params={"format": "JSON"}, 
                        headers=HEADERS, timeout=30)
    resp.raise_for_status()
    data = resp.json()
except requests.RequestException as e:
    logging.error("請求失敗：%s", e)
    sys.exit(1)
except ValueError:
    logging.error("回應不是 JSON")
    sys.exit(1)

# Step 2: 檢視結構：list[dict]，一個 dict 是一筆，key 是欄位
logging.info("資料型態：%s，共 %s 筆", type(data).__name__, len(data))   # __name__ 目的只是只取類別的名字（字串）
logging.info("第 1 筆資料：%s", data[0])

# Step 3: 轉成 DataFrame
df = pd.DataFrame(data)
logging.info("DataFrame 的資料維度 %s，欄位：%s", df.shape, df.columns.tolist())

# Step 4: 判斷欄位型別（這份 API 的數字都加了引號，讀進來全是字串）
logging.info("轉型前欄位型別：%s", df.dtypes.astype(str).to_dict())

# Step 5: 數字欄位轉型
NUM_COLS = ["year", "consumptionofwater", "populationserved",
            "thedailydomesticconsumptionofwaterperperson"]
df[NUM_COLS] = df[NUM_COLS].apply(pd.to_numeric)
logging.info("轉型後欄位型別：%s", df.dtypes.astype(str).to_dict())

# Step 6: 檢視前幾筆資料
logging.info("前 3 欄位的前 3 筆資料：\n%s", df[df.columns[:3]].head(3).to_string(index=False))
