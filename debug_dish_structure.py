from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

options = Options()
options.add_argument('--headless')
options.add_argument('--lang=ru-RU')

driver = webdriver.Chrome(options=options)
url = "https://wolt.com/ru/kaz/almaty/restaurant/sushibox-almaty"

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
    print("АНАЛИЗ ПЕРВОГО БЛЮДА:")
    print("="*60)
    
    first_item = items[0]
    
    # Название
    try:
        name = first_item.find_element(By.TAG_NAME, 'h3').text
        print(f"\nНазвание: {name}")
    except:
        print("\nНазвание: НЕ НАЙДЕНО")
    
    # Все возможные селекторы для цены
    price_selectors = [
        '[data-test-id*="price"]',
        '[data-test-id="Price"]',
        'span[data-test-id]',
        'div[data-test-id*="Price"]',
        'p:has-text("₸")',
    ]
    
    print("\nПоиск ЦЕНЫ:")
    for selector in price_selectors:
        try:
            price_elem = first_item.find_element(By.CSS_SELECTOR, selector)
            print(f"  ✅ Селектор '{selector}': '{price_elem.text}'")
            print(f"     HTML: {price_elem.get_attribute('outerHTML')[:200]}")
        except:
            print(f"  ❌ Селектор '{selector}': не найден")
    
    # Попробуем найти любой элемент с ₸
    print("\nПоиск элементов с '₸':")
    all_text = first_item.text
    print(f"Весь текст блюда:\n{all_text}\n")
    
    # Все span элементы
    spans = first_item.find_elements(By.TAG_NAME, 'span')
    print(f"\nВсе SPAN элементы ({len(spans)}):")
    for i, span in enumerate(spans[:10]):
        text = span.text.strip()
        if text:
            print(f"  {i+1}. {text} | data-test-id: {span.get_attribute('data-test-id')}")
    
    # Описание
    print("\nОПИСАНИЕ:")
    try:
        desc = first_item.find_element(By.CSS_SELECTOR, 'p').text
        print(f"  {desc}")
    except:
        print("  НЕ НАЙДЕНО")

driver.quit()
print("\n" + "="*60)
