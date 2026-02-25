"""
ФИНАЛЬНАЯ ВЕРСИЯ - С ОБРАБОТКОЙ ОШИБОК И RETRY
Максимально надежный парсинг с ценами
"""
import json
import time
import os
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException, TimeoutException

def setup_driver():
    """Настройка Chrome - максимально стабильная конфигурация"""
    chrome_options = Options()
    chrome_options.add_argument('--headless=new')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.set_page_load_timeout(30)
    return driver

def extract_price(text):
    """Извлекает цену из текста"""
    if not text:
        return 0
    text = re.sub(r'(\d)\s+(\d)', r'\1\2', text)
    patterns = [r'([\d,\.]+)\s*₸', r'([\d,\.]+)\s*KZT', r'₸\s*([\d,\.]+)']
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            try:
                return float(match.group(1).replace(',', '').replace(' ', ''))
            except:
                continue
    return 0

def parse_menu_safe(driver, restaurant, attempt=1):
    """Парсинг с retry механизмом"""
    slug = restaurant.get('slug', '')
    name = restaurant.get('name', 'Unknown')
    
    if not slug:
        return []
    
    url = f"https://wolt.com/ru/kaz/nur-sultan/restaurant/{slug}"
    max_attempts = 3
    
    for retry in range(max_attempts):
        try:
            print(f"\n{'='*70}")
            print(f"РЕСТОРАН: {name}")
            print(f"Попытка: {retry + 1}/{max_attempts}")
            
            driver.get(url)
            time.sleep(10)
            
            # Прокрутка
            for i in range(4):
                try:
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
                except:
                    pass
            
            # Поиск блюд
            dishes = []
            items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id="horizontal-item-card"]')
            
            if not items:
                items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id*="item-card"]')
            
            print(f"Найдено карточек: {len(items)}")
            
            if len(items) == 0:
                if retry < max_attempts - 1:
                    print("⚠️ Карточки не найдены, повтор через 5 сек...")
                    time.sleep(5)
                    continue
                else:
                    print("❌ Карточки не найдены после всех попыток")
                    return []
            
            for idx, item in enumerate(items, 1):
                try:
                    # Название
                    name_elem = item.find_element(By.TAG_NAME, 'h3')
                    dish_name = name_elem.text.strip()
                    
                    if not dish_name:
                        continue
                    
                    # Цена - из полного текста
                    full_text = item.text
                    dish_price = extract_price(full_text)
                    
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
                    
                    dishes.append({
                        'name': dish_name,
                        'price': dish_price,
                        'description': dish_desc,
                        'image_url': dish_img
                    })
                    
                    if idx <= 5:
                        status = f"✅ {dish_price}₸" if dish_price > 0 else "⚠️ 0₸"
                        print(f"  [{idx}] {dish_name[:40]} - {status}")
                
                except Exception as e:
                    continue
            
            with_prices = sum(1 for d in dishes if d['price'] > 0)
            print(f"\n📊 Собрано: {len(dishes)} блюд, с ценами: {with_prices}")
            
            return dishes
            
        except (WebDriverException, TimeoutException) as e:
            print(f"⚠️ Ошибка: {str(e)[:100]}")
            if retry < max_attempts - 1:
                print("Повторная попытка...")
                time.sleep(5)
            else:
                print("❌ Не удалось после всех попыток")
                return []
        except Exception as e:
            print(f"❌ Неожиданная ошибка: {str(e)[:100]}")
            return []
    
    return []

def main():
    print("="*70)
    print("ПАРСИНГ АСТАНЫ - ФИНАЛЬНАЯ ВЕРСИЯ")
    print("="*70)
    
    with open('astana_wolt_restaurants_CORRECT.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Всего ресторанов: {len(restaurants)}")
    print("⏱️ Примерное время: 10-12 часов")
    print("💾 Автосохранение каждые 3 ресторана")
    print("🔄 Авторестарт Chrome каждые 15 ресторанов\n")
    
    output_file = 'astana_menus_WITH_PRICES.json'
    
    if os.path.exists(output_file):
        print("✅ Продолжаем с сохраненного прогресса")
        with open(output_file, 'r', encoding='utf-8') as f:
            restaurants = json.load(f)
        done = sum(1 for r in restaurants if r.get('menu_parsed'))
        print(f"Обработано: {done}/{len(restaurants)}\n")
    else:
        for r in restaurants:
            r['menu'] = []
            r['menu_parsed'] = False
    
    driver = None
    processed = 0
    
    try:
        for i, restaurant in enumerate(restaurants, 1):
            if restaurant.get('menu_parsed'):
                continue
            
            # Создаем driver при необходимости
            if driver is None:
                print("🚀 Запуск Chrome...")
                driver = setup_driver()
            
            print(f"\n{'='*70}")
            print(f"[{i}/{len(restaurants)}]")
            
            menu = parse_menu_safe(driver, restaurant)
            restaurant['menu'] = menu
            restaurant['menu_parsed'] = True
            processed += 1
            
            # Сохранение каждые 3
            if processed % 3 == 0:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(restaurants, f, ensure_ascii=False, indent=2)
                print(f"\n💾 Сохранено (обработано: {sum(1 for r in restaurants if r.get('menu_parsed'))}/{len(restaurants)})")
            
            # Перезапуск каждые 15
            if processed % 15 == 0:
                print("\n🔄 Перезапуск Chrome...")
                try:
                    driver.quit()
                except:
                    pass
                driver = None
                time.sleep(3)
            
            time.sleep(2)
        
        # Финальное сохранение
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        
        # Статистика
        total_dishes = sum(len(r.get('menu', [])) for r in restaurants)
        with_prices = sum(sum(1 for d in r.get('menu', []) if d.get('price', 0) > 0) for r in restaurants)
        
        print("\n" + "="*70)
        print("ЗАВЕРШЕНО!")
        print("="*70)
        print(f"Ресторанов: {len(restaurants)}")
        print(f"Всего блюд: {total_dishes}")
        print(f"С ценами: {with_prices} ({with_prices/total_dishes*100:.1f}%)" if total_dishes > 0 else "С ценами: 0")
        print("="*70)
        
    except KeyboardInterrupt:
        print("\n\n⚠️ ОСТАНОВЛЕНО ПОЛЬЗОВАТЕЛЕМ")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        print("💾 Прогресс сохранен")
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == '__main__':
    main()
