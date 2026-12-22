## 任務
寫 love_quotes_crawler.py，爬 https://quotes.toscrape.com/ 網站上全部有 love 標籤的名言，存成 love_quotes.csv。

## 背景
你是這個專案的爬蟲開發助手，請遵守 AGENTS.md。
網址格式是 /page/1/、/page/2/ …；選擇器以 samples/Quotes to Scrape.html 為準，存檔裡找不到就停下來問我。
這份 CSV 要用 Excel 開。

## 規格
- 欄位依序：page, quote, author, tags；tags 用 ; 串接
- 取得與解析分開：fetch_page() 只連網，parse_quotes() 只解析
- 逐頁抓取，每頁之間 sleep 1 秒以上

## 限制
- 如果某一頁沒有名言，就停止翻頁；另設 MAX_PAGES = 30 上限
- 如果請求失敗，記錄錯誤並停止，不要用假資料
- 不要修改 samples/

## 驗收條件（逐項實際執行）
1. .venv\Scripts\python.exe love_quotes_crawler.py 執行成功，log 有每頁筆數、停止原因、完成總數
2. 讀回 love_quotes.csv：印出總筆數、每頁筆數、第一列的 author、tags 不含 love 的筆數

## 回報格式
- 驗收條件逐項：通過／未通過／無法確認，附上實際輸出
- 新增或修改的檔案清單