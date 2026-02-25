"""
КРИТИЧЕСКИЙ ТЕСТ: Есть ли ЦЕНЫ на Wolt для Алматы?
Открывает браузер БЕЗ headless чтобы увидеть реальную страницу
"""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time

options = Options()
# БЕЗ headless чтобы видеть страницу
options.add_argument('--lang=ru-RU')

driver = webdriver.Chrome(options=options)
url = "https://wolt.com/ru/kaz/almaty/restaurant/popeyes-rozybakieva"

print(f"Открываю: {url}")
print("Проверьте ВИЗУАЛЬНО - есть ли ЦЕНЫ у блюд на странице?")
driver.get(url)

input("\n\nНажмите Enter когда проверите цены...")
driver.quit()
