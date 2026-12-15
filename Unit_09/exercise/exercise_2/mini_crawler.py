# ============================================================
#
# 目的：AI Agent 幫我們建立虛擬環境後，利用這支程式確認「環境是否真的能用」。
# 程式內容：爬取 Quotes to Scrape 第 1 頁 10 句名言 → mini_quotes.csv
#
# 執行（專案根目錄）：.venv\Scripts\python.exe mini_crawler.py
# 成功時最後一行會印出：[OK] 10 句，已存 mini_quotes.csv
#
# 跑不起來時，先看 Step 0 印出的兩行：
#   - Python 路徑不在 .venv 裡 → 用錯 Python（不是 Agent 建的那個環境）
#   - ModuleNotFoundError → 套件沒有裝進這個環境
#
# ============================================================
import sys
import time
from pathlib import Path

# Step 0：先印出「現在是哪個 Python 在跑」
print("Python 路徑：", sys.executable)
print("是否在虛擬環境：", sys.prefix != sys.base_prefix)

import requests                     # noqa: E402  放在 Step 0 之後，才看得到上面兩行
from bs4 import BeautifulSoup       # noqa: E402

URL = "http://quotes.toscrape.com/page/1/"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (Unit 09 mini)"}
CSV_PATH = Path(__file__).with_name("mini_quotes.csv")

# Step 1：抓第 1 頁
resp = requests.get(URL, headers=HEADERS, timeout=10)
resp.raise_for_status()
time.sleep(1)

# Step 2：解析名言、作者
soup = BeautifulSoup(resp.text, "html.parser")
rows = [(q.select_one("span.text").get_text(strip=True), q.select_one("small.author").get_text(strip=True))
        for q in soup.select("div.quote")]

# Step 3：存 CSV（utf-8-sig：Excel 開啟不亂碼）
import csv                          # noqa: E402
with open(CSV_PATH, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["quote", "author"])
    writer.writerows(rows)

print(f"[OK] {len(rows)} 句，已存 {CSV_PATH.name}")
