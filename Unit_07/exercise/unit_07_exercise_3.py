# ============================================================
#
# 任務：YouBike 即時資料，每 30 秒抓一次、共 5 分鐘 → SQLite。
# 資料來源：臺北市政府交通局「YouBike2.0臺北市公共自行車即時資訊」
#           （每 1 分鐘更新；免費、免金鑰；政府資料開放授權條款－第 1 版）
# API https://tcgbusfs.blob.core.windows.net/dotapp/youbike/v2/youbike_immediate.json
#
# ============================================================
import logging
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

URL = "https://tcgbusfs.blob.core.windows.net/dotapp/youbike/v2/youbike_immediate.json"
HEADERS = {"User-Agent": "......"}
INTERVAL = 30                         # 每次間隔秒數（資料每 1 分鐘才更新，不要再短）
ROUNDS = 6                            # 30 秒 × 6 次 ＝ 3 分鐘
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "youbike.db"
COLS = ["sno", "mday", "sna", "sarea", "Quantity", "available_rent_bikes", "available_return_bikes"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "unit_07_exercise_3.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# Step 1: 建立資料表（主鍵兩個欄位）
conn = sqlite3.connect(DB_PATH)
conn.execute("""
    CREATE TABLE IF NOT EXISTS snapshots (
        sno         TEXT NOT NULL,       -- 站點代號（字串，不要轉數字）
        mday        TEXT NOT NULL,       -- 資料時間（API 給的）
        sna         TEXT,
        sarea       TEXT,
        total       INTEGER,
        rent        INTEGER,             -- 可借
        return_     INTEGER,             -- 可還
        fetched_at  TEXT,                -- 程式抓取時間
        PRIMARY KEY (sno, mday)
    )
""")

rounds_with_new = 0                   # 有新增資料的次數
for i in range(1, ROUNDS + 1):
    # Step 2: 擷取資料
    try:
        resp = requests.get(URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        logging.error("第 %s 次請求失敗：%s", i, e)
        sys.exit(1)
    except ValueError:
        logging.error("第 %s 次回應不是 JSON", i)
        sys.exit(1)

    # Step 3: 最外層 list、值都是純量 → 扁平 → 直接轉 DataFrame
    df = pd.DataFrame(data)
    if i == 1:
        logging.info("最外層：%s，共 %s 站；欄位型別：%s", type(data).__name__, len(df),
                     df[["sno", "act", "available_rent_bikes"]].dtypes.to_dict())
    missing = set(COLS) - set(df.columns)
    if missing:
        logging.error("欄位名稱與預期不同，缺少：%s", missing)
        sys.exit(1)

    # Step 4: 寫入（主鍵擋重複）
    now = datetime.now().isoformat(timespec="seconds")
    rows = [(*r, now) for r in df[COLS].astype(object).itertuples(index=False)]   # 轉成 Python 型別再寫入
    cur = conn.executemany("INSERT OR IGNORE INTO snapshots VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
    conn.commit()
    rounds_with_new += cur.rowcount > 0
    total = conn.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0]
    logging.info("第 %2s 次｜資料時間 %s｜本次新增 %s 筆；資料表共 %s 筆",
                 i, df["mday"].max(), cur.rowcount, total)

    if i < ROUNDS:
        time.sleep(INTERVAL)              

# Step 5: 驗收：10 次裡有幾次真的有新資料？哪幾站可借車數變化最大？
logging.info("抓了 %s 次，其中 %s 次有新資料（API 每 1 分鐘才更新一次）", ROUNDS, rounds_with_new)
top = conn.execute("""
    SELECT sarea, sna, MAX(rent) - MIN(rent) AS change
    FROM snapshots
    GROUP BY sno
    ORDER BY change DESC
    LIMIT 5
""").fetchall()
logging.info("可借車數變化最大的 5 站：%s", [(a, s.replace("YouBike2.0_", ""), c) for a, s, c in top])
logging.info("資料來源：臺北市政府交通局（政府資料開放授權條款－第 1 版）")
conn.close()
