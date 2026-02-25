"""
ТЕСТОВЫЙ ПАРСИНГ - проверяем почему не парсятся цены
Запуск БЕЗ headless, с подробными логами
"""
import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

def setup_driver_visible():
    """Настройка Chrome - ВИДИМЫЙ БРАУЗЕР"""
    chrome_options = Options()
    # НЕ headless - видим что происходит
    chrome_options.add_argument('--start-maximized')
    chrome_options.add_argument('--lang=ru')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

# Тестируем на KFC
test_url = "https://wolt.com/ru/kaz/nur-sultan/restaurant/kfc-green"

print("="*70)
print("ТЕСТ ПАРСИНГА ЦЕН - KFC Green")
print("="*70)

driver = setup_driver_visible()

try:
    print(f"\nОткрываем: {test_url}")
    driver.get(test_url)
    print("Жду 10 секунд для загрузки...")
    time.sleep(10)
    
    print("\nПрокручиваю страницу...")
    for i in range(3):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
    
    print("\n" + "="*70)
    print("ПОИСК БЛЮД")
    print("="*70)
    
    # Пробуем найти карточки
    items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id="horizontal-item-card"]')
    print(f"Найдено карточек: {len(items)}")
    
    if not items:
        items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id*="item-card"]')
        print(f"Альтернативный поиск: {len(items)} карточек")
    
    if not items:
        print("\nПОПЫТКА 3: любые h3")
        items = driver.find_elements(By.TAG_NAME, 'h3')
        print(f"Найдено h3: {len(items)}")
    
    print("\n" + "="*70)
    print("АНАЛИЗ ПЕРВЫХ 5 БЛЮД")
    print("="*70)
    
    for idx, item in enumerate(items[:5], 1):
        print(f"\n--- БЛЮДО {idx} ---")
        
        try:
            # Название
            name_elem = item.find_element(By.TAG_NAME, 'h3') if item.tag_name != 'h3' else item
            dish_name = name_elem.text.strip()
            print(f"Название: {dish_name}")
            
            # HTML структура
            html = item.get_attribute('outerHTML')[:500]
            print(f"HTML (первые 500 символов):\n{html}")
            
            # Ищем цену - метод 1
            print("\nМетод 1: data-test-id*=price")
            try:
                price_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="price"]')
                print(f"  Найден элемент: {price_elem.text}")
            except Exception as e:
                print(f"  НЕ НАЙДЕН: {e}")
            
            # Метод 2: XPath с ₸
            print("\nМетод 2: XPath с ₸")
            try:
                price_elems = item.find_elements(By.XPATH, ".//*[contains(text(), '₸')]")
                print(f"  Найдено элементов: {len(price_elems)}")
                for pe in price_elems:
                    print(f"    - {pe.text}")
            except Exception as e:
                print(f"  ОШИБКА: {e}")
            
            # Метод 3: XPath с KZT
            print("\nМетод 3: XPath с KZT")
            try:
                price_elems = item.find_elements(By.XPATH, ".//*[contains(text(), 'KZT')]")
                print(f"  Найдено элементов: {len(price_elems)}")
                for pe in price_elems:
                    print(f"    - {pe.text}")
            except Exception as e:
                print(f"  ОШИБКА: {e}")
            
            # Метод 4: все span элементы
            print("\nМетод 4: все SPAN")
            try:
                spans = item.find_elements(By.TAG_NAME, 'span')
                print(f"  Найдено SPAN: {len(spans)}")
                for s in spans[:10]:  # первые 10
                    text = s.text.strip()
                    if text and len(text) < 50:  # короткий текст
                        print(f"    - {text}")
            except Exception as e:
                print(f"  ОШИБКА: {e}")
            
        except Exception as e:
            print(f"ОШИБКА обработки блюда: {e}")
    
    print("\n" + "="*70)
    print("ОЖИДАНИЕ - ПРОВЕРЬ БРАУЗЕР ВИЗУАЛЬНО!")
    print("Нажми Enter для продолжения...")
    print("="*70)
    input()

finally:
    driver.quit()
    print("\nБраузер закрыт")
