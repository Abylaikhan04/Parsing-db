"""
ТЕСТОВЫЙ скрипт для отладки парсинга цен
Парсит только ОДИН ресторан и показывает детальную информацию
"""
import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

def setup_driver():
    """Настройка Chrome драйвера"""
    chrome_options = Options()
    # БЕЗ headless чтобы видеть что происходит
    # chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--lang=ru')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def main():
    # ТЕСТОВЫЙ URL - KFC Green
    url = "https://wolt.com/ru/kaz/nur-sultan/restaurant/kfc-green"
    
    print("="*70)
    print("ТЕСТ ПАРСИНГА ЦЕНЫ НА ОДНОМ РЕСТОРАНЕ")
    print("="*70)
    print(f"URL: {url}")
    print()
    
    driver = setup_driver()
    
    try:
        print("[1] Загрузка страницы...")
        driver.get(url)
        time.sleep(5)  # Меньше времени
        print("✓ Страница загружена")
        
        print("\n[2] Прокрутка...")
        for i in range(2):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)
        print("✓ Прокручено")
        
        print("\n[3] Поиск карточек блюд...")
        items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id="horizontal-item-card"]')
        if not items:
            items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id*="item-card"]')
        
        print(f"✓ Найдено карточек: {len(items)}")
        
        if len(items) == 0:
            print("\n⚠️ Не найдено ни одной карточки!")
            print("\nПопробуем поиск всех элементов с h3:")
            h3_elements = driver.find_elements(By.TAG_NAME, 'h3')
            print(f"Найдено h3 элементов: {len(h3_elements)}")
            return
        
        print("\n" + "="*70)
        print("ПАРСИНГ ПЕРВОГО БЛЮДА")
        print("="*70)
        
        item = items[0]
        
        # Название
        print("\n[НАЗВАНИЕ]")
        try:
            name_elem = item.find_element(By.TAG_NAME, 'h3')
            dish_name = name_elem.text.strip()
            print(f"✓ Название: {dish_name}")
        except Exception as e:
            print(f"✗ Ошибка: {e}")
            return
        
        # Весь текст карточки
        print("\n[ТЕКСТ КАРТОЧКИ]")
        full_text = item.text
        print(full_text)
        print()
        
        # Цена - разные методы
        print("\n[ЦЕНА - МЕТОД 1: data-test-id*=price]")
        try:
            price_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="price"]')
            price_text = price_elem.text.strip()
            print(f"Найден элемент: {price_text}")
            price_clean = price_text.replace('₸', '').replace(' ', '').replace(',', '').replace('\u202f', '')
            print(f"Очищено: {price_clean}")
            if price_clean and price_clean.replace('.', '').isdigit():
                print(f"✓ Цена: {float(price_clean)}₸")
            else:
                print("✗ Не удалось преобразовать в число")
        except Exception as e:
            print(f"✗ Не найдено: {e}")
        
        print("\n[ЦЕНА - МЕТОД 2: XPath с ₸]")
        try:
            price_elems = item.find_elements(By.XPATH, ".//*[contains(text(), '₸')]")
            print(f"Найдено элементов с ₸: {len(price_elems)}")
            for i, pel in enumerate(price_elems[:5], 1):  # Первые 5
                text = pel.text.strip()
                print(f"  {i}. {text}")
                import re
                match = re.search(r'([\d\s,\.]+)\s*₸', text)
                if match:
                    price_text = match.group(1).replace(' ', '').replace(',', '').replace('\u202f', '')
                    print(f"     Извлечено: {price_text}")
                    if price_text.replace('.', '').isdigit():
                        print(f"     ✓ Цена: {float(price_text)}₸")
                        break
        except Exception as e:
            print(f"✗ Ошибка: {e}")
        
        print("\n[ЦЕНА - МЕТОД 3: HTML атрибуты]")
        try:
            html = item.get_attribute('outerHTML')
            print("HTML первых 500 символов:")
            print(html[:500])
        except Exception as e:
            print(f"✗ Ошибка: {e}")
        
        print("\n" + "="*70)
        print("ГОТОВО!")
        print("="*70)
        
        input("\nНажмите Enter чтобы закрыть браузер...")
        
    finally:
        driver.quit()

if __name__ == '__main__':
    main()
