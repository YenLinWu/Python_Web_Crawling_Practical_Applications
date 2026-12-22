## 任務
為這個爬蟲專案建立 Windows 開發環境：專案內的 .venv、安裝套件、鎖定版本、VS Code 設定。
只做環境初始化，不要撰寫任何程式。
分兩階段進行：先偵測 Python 3.12 的路徑並等我確認，我確認後才開始建立環境。

## 背景
- 目前的工作目錄就是專案根目錄（看得到 requirements.txt），直接在這裡建立，不要再多建一層資料夾。
- requirements.txt 目前只列出直接使用的套件名稱。
- 這是一個 Python 爬蟲專案，之後會用 requests、BeautifulSoup、pandas、Selenium 撰寫爬蟲程式。
- 開始前先記錄初始狀態：專案裡既有檔案的清單與 SHA-256，以及 requirements.txt 原本列出的套件名稱（驗收第 2 項要用；requirements.txt 之後會被 pip freeze 覆寫，其餘檔案不得改變）。

## 規格
1. 偵測 Python 3.12（這一步只偵測，不建立任何東西）：
   - 執行 py -3.12 -c "import sys; print(sys.executable)" 取得完整路徑。
   - 若失敗，再執行 py -0p 列出已安裝的 Python。
   - 回報找到的 Python 3.12 完整路徑與版本號；找到多個就全部列出。
   - 回報後停下來，等我回覆「確認」或提供正確路徑後，才繼續第 2 步。
   - 找不到 3.12 也停下來，請我提供路徑。不要用 python 指令判斷版本，也不要改用其他版本。
2. 建立虛擬環境：用我確認的路徑（以下稱 PY312）執行 "<PY312>" -m venv .venv。若 .venv 已存在，停止並回報。
   之後一律用 .venv\Scripts\python.exe 執行指令，不需要 activate。
3. 安裝套件：.venv\Scripts\python.exe -m pip install -r requirements.txt
4. 鎖定版本：cmd /c ".venv\Scripts\python.exe -m pip freeze > requirements.txt"
   （交給 cmd 執行重新導向，避免 Windows PowerShell 把檔案寫成 UTF-16。）
5. 建立 .vscode/settings.json（不存在才建立）：
   {
     "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
     "python.terminal.activateEnvironment": true
   }
6. 建立 .gitignore（不存在才建立），內容至少包含：.venv/、.env、__pycache__/

## 驗收條件（逐項實際執行並回報結果）
1. .venv\Scripts\python.exe --version 是 3.12.x
2. requirements.txt 原本列出的每個套件都印得出版本號（套件名稱用開始前記錄的清單代入；不要用 pip show，Windows 主控台可能遇到 cp950 編碼問題）：
   .venv\Scripts\python.exe -c "from importlib.metadata import version; [print(p, version(p)) for p in ('<套件1>','<套件2>')]"
3. .venv\Scripts\python.exe -m pip check 沒有相依衝突
4. requirements.txt 能用 UTF-8 讀取，且每一個套件行都是「套件==版本」格式；列出不符合的行：
   .venv\Scripts\python.exe -c "t=open('requirements.txt',encoding='utf-8').read().splitlines(); bad=[l for l in t if l.strip() and not l.startswith('#') and '==' not in l]; print(len(t),'行；不符合：',bad or '無')"
5. .vscode/settings.json 與 .gitignore 存在，內容符合規格
6. 除了 requirements.txt，既有檔案的 SHA-256 都沒有改變

## 限制
- 不撰寫任何程式，不安裝 requirements.txt 以外的套件。
- 遇到錯誤就停止，回報原始錯誤訊息與你判斷的原因，不要自行改用替代做法。

## 回報格式
- 驗收條件：逐項列出「通過／未通過／未執行」與實際輸出（「未通過」只用在指令有執行、但結果不符合時）
- 新建立的檔案與資料夾清單
- 過程中遇到的錯誤，以及哪些步驟請我核准過