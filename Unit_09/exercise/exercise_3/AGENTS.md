# AGENTS.md：Python 爬蟲專案規則書

## 1. 專案結構
```
demo/                      ← VS Code 開啟這一層
├── AGENTS.md              ← 本檔
├── requirements.txt       ← Python 套件清單（用 pip freeze 鎖定版本）
├── .venv/                 ← 虛擬環境（不進版控，壞了就重建）
├── .vscode/settings.json  ← VS Code 直譯器指向 .venv
├── .gitignore             ← 列出不進版控的檔案（.venv/、.env、__pycache__/）
├── samples/               ← 存檔的真實網頁／API 回應，寫解析程式時的依據
├── notes/                 ← 開發筆記：status.md、decisions.md、devlog/
└── *.py、*.log、*.csv     ← 爬蟲程式、執行紀錄、輸出資料
```
- 專案需要時再加入其他資料夾（例如 tests/、.github/skills/），加入時同步更新這份結構。
  - 為什麼：結構圖和實際專案一致，Agent 才不會建出用不到的空資料夾，也不會找不到檔案。

## 2. 開工與收工
- 開工：若 `notes/status.md`、`notes/decisions.md` 存在，先讀完再開始；不存在代表第一次開工。
  - 為什麼：每個新對話都不記得上一次做到哪裡，筆記是接手的唯一依據。
- 收工（`notes/` 不存在就建立）：
  1. 覆寫 `notes/status.md`：已完成／尚未完成／下一步，限一頁。
  2. 在 `notes/devlog/` 新增 `YYYY-MM-DD_主題.md`：目標、變更的檔案、驗收結果、未解決問題。
  3. 有新的設計決策時，追加到 `notes/decisions.md`（格式：日期｜決策｜理由；只追加、不刪除）。

## 3. 分工規則
1. 「取得」與「解析」分成不同函式：`fetch_*()` 只負責連網拿回 HTML／JSON，`parse_*()` 只負責從文字取出資料、不連網。
   - 為什麼：解析函式可以拿 `samples/` 的存檔直接測試，網站改版時也只需要改解析函式。
2. 不得修改 `samples/`，除非使用者明確要求。
   - 為什麼：存檔是比對與驗收的依據；改了它，驗收就失去意義。
3. 寫選擇器（CSS selector）或欄位名稱前，先打開 `samples/` 裡的存檔確認；存檔裡找不到，就停下來問，不要用猜的。
   - 為什麼：沒看過網頁原始碼就寫出來的選擇器，最常是看起來合理、實際不存在。

## 4. 執行環境
- 一律使用專案根目錄的 `.venv`：`.venv\Scripts\python.exe`，不 activate、不用系統的 python。
  - 為什麼：避免裝到全域、或用到別的 Python 版本（VS Code 的 import 波浪線，多半就是直譯器沒選 .venv）。
- 安裝套件：`.venv\Scripts\python.exe -m pip install 套件名`；裝完更新清單：
  `cmd /c ".venv\Scripts\python.exe -m pip freeze > requirements.txt"`
  - 為什麼：在 Windows PowerShell 5.1 用 `>` 寫檔可能變成 UTF-16 編碼；交給 cmd 寫，檔案維持一般文字。
- 換電腦或 `.venv` 壞掉：刪除 `.venv`，用 Python 3.12 重建（不確定 Python 3.12 的路徑就先問），再執行 `.venv\Scripts\python.exe -m pip install -r requirements.txt`；`.venv` 不能搬家。
- 執行程式：`.venv\Scripts\python.exe 檔名.py`

## 5. 技術規範
- Windows、Python 3.12；套件以 requirements.txt 為準，需要新套件時先問。
- 寫程式前先確認套件版本：以 requirements.txt 為準；若裡面沒有版本號，先執行 `.venv\Scripts\python.exe -m pip freeze` 查實際安裝的版本，並回報。只用該版本支援的寫法；不確定的 API，先查該版本的官方文件。執行時出現 DeprecationWarning／FutureWarning，視同要修正。
  - 為什麼：AI 學過的舊版寫法比新版多，例如：Selenium 的 find_element_by_*、pandas 3 的 read_html 要用 StringIO 包；版本只記在 requirements.txt 一處（用 pip freeze 鎖定），避免兩份不一致。
- 程式碼、Markdown、設定檔一律存成 UTF-8；不要用 PowerShell 的 `Set-Content`、`Out-File` 或 `>` 寫文字檔。
- 讀寫檔案一律指定 `encoding`。
  - 為什麼：Windows 預設編碼是 cp950，遇到「André」的 é 這類字元會 UnicodeEncodeError。
- 主控台輸出用 `[OK]`、`[NG]`，不用 emoji（cp950 主控台會出錯）。
- 程式分段加上 `# Step 1`、`# Step 2` 註解，每個函式寫一行 docstring 說明用途。

## 6. 爬蟲原則
資料取得的順序：官方 API → 網站內部 API → 原始 HTML（requests＋BeautifulSoup）→ Selenium。選後面的路，要在 notes/decisions.md 寫出前面的路為什麼不行。

1. **robots.txt 與使用條款**：開抓前先檢查。用 requests 帶 User-Agent 抓 robots.txt，再交給 `RobotFileParser.parse()`。
   - 為什麼：`rp.read()` 用的是 urllib 預設 User-Agent，有些網站會回 403，結果被當成全部禁止。robots.txt 允許也不等於合法，仍要看使用條款。
   - robots.txt 回 404（或其他 4xx）代表網站沒有限制，可以抓取；回 5xx 或連不上，視同全部禁止，停止並回報。
     - 為什麼：這是 RFC 9309 的規定；只有 robots.txt 本身適用這個例外，其他請求遇到 404 仍照第 4 條停止。
2. **logging**：寫入 `程式名.log`（`encoding="utf-8"`），同時印在螢幕；記錄開始、每頁筆數、錯誤、完成總數。
   - 為什麼：出問題時要能回頭查；log 也是交付成果時的佐證。
3. **節流**：每次請求之間 `time.sleep(1)` 以上；翻頁要有停止條件，加上 `MAX_PAGES` 之類的上限。
   - 為什麼：太快會造成網站負擔、可能被封鎖；但也不能無限等待或無限翻頁，所以同時設下限與上限。
4. **例外處理**：每個請求都要有 `timeout`，並呼叫 `raise_for_status()`；429／503 依 Retry-After 等待重試，403／404 不重試、直接停止；失敗要明確記錄並停止，不能假裝成功、不能用假資料頂替。
5. **存檔**：CSV 用 `encoding="utf-8-sig"`（Excel 開啟不亂碼）；需要重跑累積的資料用 SQLite，設主鍵並用 `INSERT OR IGNORE`。

### API 金鑰
- 金鑰放在 `.env`，用 `python-dotenv` 讀取；`.env` 必須列在 `.gitignore`。不得把金鑰寫進程式、log 或輸出檔。

### Selenium（只在前三條路都不行時使用）
- 驅動交給 Selenium Manager，不寫 `executable_path`；用 `find_element(By..., ...)`，不用 `find_element_by_*`。
- 等元素用 `WebDriverWait`，不用固定秒數的 sleep 來等；`time.sleep` 只用在節流。
- `driver.quit()` 放在 `finally`；出錯時保留三樣證據：截圖、page_source、log。
- 不繞過驗證碼或任何防護機制。
  - 為什麼：舊寫法在 Selenium 4 會直接報錯或無效（AI 很常給出舊寫法）；繞過防護違反使用條款。

### 資料來源
- 可用來源：Prompt 或規格明確指定的網站與 API（優先官方開放資料 API）；其他網站先問再抓。
- 不爬：條款禁止的網站、需要登入的個人資料、整篇受著作權保護的內文。不確定時先問。

## 7. 異常處理
- 如果找不到需求說的元素或欄位 → 停下來回報你看到的實際結構，不要自行替換成別的資料。
- 如果指令執行失敗 → 回報原始錯誤訊息與你判斷的原因，不要自行改用替代做法。
- 如果驗收條件和實際結果不符 → 照實回報「未通過」；不要為了通過而寫死數字或修改驗收程式。
- 如果需求本身互相矛盾或做不到 → 先說明，不要硬做。

## 8. 驗收標準
1. 用 `.venv\Scripts\python.exe` 實際執行程式，確認 log 有寫入、輸出檔有產生。
2. 有驗證程式就執行（例如 `check_code.py`、`verify_*.py`），貼上實際輸出。
3. 依「開工與收工」更新 notes。
4. 回報格式：
   - 驗收條件逐項列出「通過／未通過／無法確認」與實際輸出；沒有證據就寫「無法確認」，不要推測
   - 新增或修改的檔案清單
   - 過程中遇到的錯誤與處理方式
