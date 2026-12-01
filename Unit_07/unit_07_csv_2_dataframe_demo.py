# ============================================================
#
# CSV 轉 DataFrame（pd.read_csv）
# 範例資料來源：經濟部水利署「自來水生活用水量統計」 https://data.gov.tw/dataset/8316（政府資料開放授權條款－第 1 版）
# API https://opendata.wra.gov.tw/api/v2/76249361-736b-449d-9d96-2c74b5013b93?format=CSV
# 
# ============================================================
import logging
import sys
from io import BytesIO
from pathlib import Path

import pandas as pd
import requests

URL = "https://opendata.wra.gov.tw/api/v2/76249361-736b-449d-9d96-2c74b5013b93"
HEADERS = {"User-Agent": "..."}
BASE_DIR = Path(__file__).parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit07_demo_Csv.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# Step 1: 擷取資料，先檢視編碼。
try:
    resp = requests.get(URL, 
                        params={"format": "CSV"}, 
                        headers=HEADERS, timeout=30)
    resp.raise_for_status()
except requests.RequestException as e:
    logging.error("請求失敗：%s", e)
    sys.exit(1)

logging.info("Content-Type：%s", resp.headers.get("Content-Type"))     # text/csv;charset=UTF-8
logging.info("原始內容開頭(bytes)：%s", resp.content[:20])           # 檢查檔案有無含 BOM (Byte Order Mark, 位元組順序記號)；
                                                                    # 若開頭為 b'\xef\xbb\xbf'，表示有 BOM ，則需要用 utf-8-sig 讀取。
                                                                       
# Step 2: 讀取轉成 DataFrame
df = pd.read_csv(BytesIO(resp.content), encoding="utf-8-sig")
logging.info("DataFrame 的資料維度 %s，欄位：%s", df.shape, df.columns.tolist())

# Step 3: 判斷欄位型別
logging.info("欄位型別：%s", df.dtypes.astype(str).to_dict())

# Step 4: 檢視前幾筆資料
logging.info("前 3 欄位的前 3 筆資料：\n%s", df[df.columns[:3]].head(3).to_string(index=False))
