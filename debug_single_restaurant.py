from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

options = Options()
# БЕЗ headless - чтобы видеть что происходит
options.add_argument('--lang=ru-RU')
options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

driver = webdriver.Chrome(options=options)

url = "https://wolt.com/ru/kaz/almaty/restaurant/sushibox-almaty"
print(f"Открываю: {url}")
driver.get(url)

print("Жду 10 секунд...")
time.sleep(10)

# Проверяем что на странице
page_source = driver.page_source
print(f"\nДлина HTML: {len(page_source)} символов")

# Ищем блюда
dishes = driver.find_elements(By.CSS_SELECTOR, '[data-test-id="horizontal-item-card"]')
print(f"Найдено блюд (data-test-id): {len(dishes)}")

dishes2 = driver.find_elements(By.TAG_NAME, 'h3')
print(f"Найдено h3 элементов: {len(dishes2)}")

# Проверяем наличие сообщений о закрытии
closed_texts = ['закрыт', 'недоступен', 'closed', 'unavailable', 'Temporarily', 'не работает']
for text in closed_texts:
    if text.lower() in page_source.lower():
        print(f"⚠️  Найден текст: '{text}'")

input("\n\nНажмите Enter чтобы закрыть браузер...")
driver.quit()
