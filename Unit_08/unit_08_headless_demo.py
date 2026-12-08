from selenium import webdriver

URL = "https://www.google.com/?hl=zh_TW"

# Headed Mode（有瀏覽器視窗）
driver = webdriver.Chrome()
driver.get(URL)
driver.quit()


# Headless Mode（無瀏覽器視窗）
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--window-size=1280,900")

driver = webdriver.Chrome(options=options)
driver.get(URL)
driver.quit()