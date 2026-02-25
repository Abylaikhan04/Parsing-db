"""
ИСПРАВЛЕННЫЙ ПАРСЕР - С ПРАВИЛЬНЫМИ СЕЛЕКТОРАМИ ДЛЯ ЦЕН
Сначала тестируем на 3 ресторанах, потом запускаем на всех 969
"""
import json
import time
import os
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def setup_driver(headless=True):
    """Настройка Chrome"""
    chrome_options = Options()
    if headless:
        chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--lang=ru')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def extract_price_from_text(text):
    """Извлекает цену из текста"""
    if not text:
        return 0
    
    # Убираем пробелы между цифрами: "2 800" -> "2800"
    text = re.sub(r'(\d)\s+(\d)', r'\1\2', text)
    
    # Ищем число перед ₸ или KZT
    patterns = [
        r'([\d,\.]+)\s*₸',
        r'([\d,\.]+)\s*KZT',
        r'([\d,\.]+)\s*тг',
        r'₸\s*([\d,\.]+)',
        r'KZT\s*([\d,\.]+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            price_str = match.group(1).replace(',', '').replace(' ', '')
            try:
                return float(price_str)
            except:
                continue
    
    return 0

def parse_menu(driver, restaurant):
    """Парсит меню с ПРАВИЛЬНЫМИ селекторами для цен"""
    slug = restaurant.get('slug', '')
    name = restaurant.get('name', 'Unknown')
    
    if not slug:
        return []
    
    url = f"https://wolt.com/ru/kaz/nur-sultan/restaurant/{slug}"
    
    try:
        print(f"\n{'='*70}")
        print(f"РЕСТОРАН: {name}")
        print(f"URL: {url}")
        
        driver.get(url)
        time.sleep(8)  # Увеличено время ожидания
        
        # Прокрутка
        for i in range(5):  # Больше прокруток
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
        
        dishes = []
        
        # УЛУЧШЕННЫЙ поиск карточек блюд
        selectors = [
            '[data-test-id="horizontal-item-card"]',
            '[data-test-id*="item-card"]',
            'article',
            '[class*="ItemCard"]',
        ]
        
        items = []
        for selector in selectors:
            items = driver.find_elements(By.CSS_SELECTOR, selector)
            if items:
                print(f"Найдено {len(items)} карточек (селектор: {selector})")
                break
        
        if not items:
            print("❌ Карточки блюд не найдены")
            return []
        
        for idx, item in enumerate(items, 1):
            try:
                # Название
                dish_name = None
                for tag in ['h3', 'h4', 'h2']:
                    try:
                        name_elem = item.find_element(By.TAG_NAME, tag)
                        dish_name = name_elem.text.strip()
                        if dish_name:
                            break
                    except:
                        continue
                
                if not dish_name:
                    continue
                
                # ЦЕНА - УЛУЧШЕННЫЙ ПОИСК
                dish_price = 0
                
                # Метод 1: Весь текст элемента
                full_text = item.text
                dish_price = extract_price_from_text(full_text)
                
                # Метод 2: Ищем все span/div с текстом
                if dish_price == 0:
                    try:
                        all_spans = item.find_elements(By.TAG_NAME, 'span')
                        all_divs = item.find_elements(By.TAG_NAME, 'div')
                        
                        for elem in all_spans + all_divs:
                            text = elem.text.strip()
                            if any(x in text for x in ['₸', 'KZT', 'тг']):
                                price = extract_price_from_text(text)
                                if price > 0:
                                    dish_price = price
                                    break
                    except:
                        pass
                
                # Метод 3: XPath поиск
                if dish_price == 0:
                    try:
                        price_elements = item.find_elements(By.XPATH, ".//*[contains(text(), '₸') or contains(text(), 'KZT')]")
                        for pe in price_elements:
                            price = extract_price_from_text(pe.text)
                            if price > 0:
                                dish_price = price
                                break
                    except:
                        pass
                
                # Описание
                dish_desc = ''
                try:
                    p_elem = item.find_element(By.TAG_NAME, 'p')
                    dish_desc = p_elem.text.strip()
                except:
                    pass
                
                # Фото
                dish_img = None
                try:
                    img_elem = item.find_element(By.TAG_NAME, 'img')
                    dish_img = img_elem.get_attribute('src')
                except:
                    pass
                
                dish = {
                    'name': dish_name,
                    'price': dish_price,
                    'description': dish_desc,
                    'image_url': dish_img
                }
                
                dishes.append(dish)
                
                # Показываем каждое блюдо
                if idx <= 10 or idx % 20 == 0:
                    price_status = f"✅ {dish_price}₸" if dish_price > 0 else "❌ 0₸"
                    print(f"  [{idx}] {dish_name[:40]} - {price_status}")
            
            except Exception as e:
                continue
        
        # Статистика
        with_prices = sum(1 for d in dishes if d['price'] > 0)
        print(f"\n📊 СОБРАНО: {len(dishes)} блюд, с ценами: {with_prices}")
        
        if dishes and with_prices > 0:
            print("\n✅ ПРИМЕРЫ С ЦЕНАМИ:")
            for dish in [d for d in dishes if d['price'] > 0][:3]:
                print(f"  - {dish['name']}: {dish['price']}₸")
        
        return dishes
        
    except Exception as e:
        print(f"❌ ОШИБКА: {e}")
        return []

def main():
    print("="*70)
    print("ПАРСИНГ АСТАНЫ - ИСПРАВЛЕННАЯ ВЕРСИЯ С ЦЕНАМИ")
    print("="*70)
    
    # Загружаем рестораны
    with open('astana_wolt_restaurants_CORRECT.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Всего ресторанов: {len(restaurants)}")
    
    print("\n🚀 ПОЛНЫЙ РЕЖИМ - все 969 ресторанов")
    print("⏱️ Примерное время: 8-10 часов")
    print("💾 Прогресс сохраняется каждые 5 ресторанов")
    
    # Загружаем прогресс если есть
    progress_file = 'astana_menus_WITH_PRICES.json'
    test_mode = 'FULL'
    
    if os.path.exists(progress_file):
        print("\n✅ Найден файл прогресса, продолжаем с того места где остановились...")
        with open(progress_file, 'r', encoding='utf-8') as f:
            restaurants = json.load(f)
        done = sum(1 for r in restaurants if r.get('menu_parsed'))
        print(f"Уже обработано: {done}/{len(restaurants)}")
        print(f"Осталось: {len(restaurants) - done}")
    else:
        print("\n🆕 Начинаем с нуля...")
        for r in restaurants:
            r['menu'] = []
            r['menu_parsed'] = False
    
    print("\n▶️ СТАРТ через 3 секунды...")
    time.sleep(3)
    
    # Запуск (БЕЗ headless чтобы видеть что происходит)
    driver = setup_driver(headless=False)
    
    try:
        output_file = 'astana_menus_WITH_PRICES.json'
        
        for i, restaurant in enumerate(restaurants, 1):
            if restaurant.get('menu_parsed'):
                continue
            
            print(f"\n\n{'='*70}")
            print(f"[{i}/{len(restaurants)}]")
            
            menu = parse_menu(driver, restaurant)
            restaurant['menu'] = menu
            restaurant['menu_parsed'] = True
            
            # Сохраняем каждые 5 ресторанов
            if i % 5 == 0 or test_mode == 'TEST':
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(restaurants, f, ensure_ascii=False, indent=2)
                print(f"\n💾 ПРОГРЕСС СОХРАНЕН")
            
            # Перезапуск Chrome каждые 20
            if i % 20 == 0:
                driver.quit()
                time.sleep(2)
                driver = setup_driver(headless=False)
            
            time.sleep(2)
        
        # Финал
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        
        # Статистика
        total_dishes = sum(len(r.get('menu', [])) for r in restaurants)
        dishes_with_prices = sum(sum(1 for d in r.get('menu', []) if d.get('price', 0) > 0) for r in restaurants)
        
        print("\n" + "="*70)
        print("ИТОГОВАЯ СТАТИСТИКА")
        print("="*70)
        print(f"Ресторанов: {len(restaurants)}")
        print(f"Всего блюд: {total_dishes}")
        print(f"Блюд с ценами: {dishes_with_prices} ({dishes_with_prices/total_dishes*100:.1f}%)")
        print(f"Файл: {output_file}")
        print("="*70)
        
    finally:
        driver.quit()

if __name__ == '__main__':
    main()
