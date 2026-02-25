from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import re

options = Options()
options.add_argument('--headless')
options.add_argument('--lang=ru-RU')

driver = webdriver.Chrome(options=options)
url = "https://wolt.com/ru/kaz/almaty/restaurant/popeyes-rozybakieva"

print(f"Открываю: {url}")
driver.get(url)
time.sleep(10)

# Скроллим
for i in range(5):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(1)

# Находим первое блюдо
items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id="horizontal-item-card"]')
print(f"\nНайдено блюд: {len(items)}")

if items:
    print("\n" + "="*60)
    print("АНАЛИЗ ПЕРВОГО БЛЮДА - ПОИСК ЦЕНЫ")
    print("="*60)
    
    first_item = items[0]
    
    # Название
    try:
        name = first_item.find_element(By.TAG_NAME, 'h3').text
        print(f"\nНазвание: {name}")
    except:
        print("\nНазвание: НЕ НАЙДЕНО")
    
    # Весь текст блюда
    full_text = first_item.text
    print(f"\nВесь текст блюда:\n{full_text}")
    
    # Ищем цену регулярным выражением
    print("\n" + "="*60)
    print("ПОИСК ЦЕНЫ В ТЕКСТЕ")
    print("="*60)
    
    matches = re.findall(r'(\d+[\s,]?\d*)\s*₸', full_text)
    print(f"Найдено цен (regex): {matches}")
    
    # Пробуем разные селекторы
    print("\n" + "="*60)
    print("ПОИСК ЧЕРЕЗ СЕЛЕКТОРЫ")
    print("="*60)
    
    price_selectors = [
        '[data-test-id*="price"]',
        '[data-test-id="Price"]',
        'span[class*="Price"]',
        'div[class*="price"]',
        'span',
        'div'
    ]
    
    for selector in price_selectors:
        try:
            elements = first_item.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"\nСелектор '{selector}': найдено {len(elements)} элементов")
                for i, elem in enumerate(elements[:3]):
                    text = elem.text.strip()
                    if text and ('₸' in text or text.isdigit()):
                        print(f"  {i+1}. '{text}' | data-test-id: {elem.get_attribute('data-test-id')}")
        except Exception as e:
            pass

driver.quit()
print("\n" + "="*60)
