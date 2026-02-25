"""
ПОЛНЫЙ парсер меню Wolt Almaty - ВСЕ блюда без ограничений
Собирает данные для таблицы dishes
"""
import json
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

def setup_driver():
    """Настройка Chrome"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--lang=ru')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def parse_menu(driver, restaurant):
    """Парсит ВСЕ меню ресторана"""
    url = restaurant.get('wolt_url')
    name = restaurant.get('name', 'Unknown')
    
    if not url:
        return []
    
    try:
        print(f"  URL: {url}")
        driver.get(url)
        
        # Ждем загрузки - УВЕЛИЧЕНО до 10 секунд
        print(f"  Загрузка страницы...")
        time.sleep(10)
        
        # ПРОКРУЧИВАЕМ СТРАНИЦУ ДО КОНЦА чтобы загрузить ВСЕ блюда
        print(f"  Прокрутка для загрузки всех блюд...")
        last_height = driver.execute_script("return document.body.scrollHeight")
        scroll_attempts = 0
        max_scrolls = 30  # Увеличено с 20 до 30 прокруток
        
        while scroll_attempts < max_scrolls:
            # Прокручиваем вниз
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)  # Увеличено с 1.5 до 2 секунд
            
            # Проверяем высоту
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
            scroll_attempts += 1
        
        print(f"  Прокручено {scroll_attempts} раз")
        
        # Ищем ВСЕ блюда
        dishes = []
        
        # Попробуем разные селекторы
        selectors = [
            '[data-test-id="horizontal-item-card"]',
            '[data-test-id*="horizontal-item"]',
            'div[class*="ItemCard"]',
            'div[class*="item-card"]'
        ]
        
        menu_items = []
        for selector in selectors:
            try:
                items = driver.find_elements(By.CSS_SELECTOR, selector)
                if items and len(items) > len(menu_items):
                    menu_items = items
            except:
                continue
        
        if not menu_items:
            print(f"  ⚠️  Меню не найдено")
            return []
        
        print(f"  Найдено элементов: {len(menu_items)}")
        print(f"  Парсинг ВСЕХ блюд (без ограничений)...")
        
        # БЕЗ ОГРАНИЧЕНИЙ - обрабатываем ВСЕ элементы
        for idx, item in enumerate(menu_items):
            if idx % 50 == 0 and idx > 0:
                print(f"    Обработано: {idx}/{len(menu_items)}")
            
            try:
                dish = {}
                
                # Название
                try:
                    name_elem = item.find_element(By.CSS_SELECTOR, 'h3')
                    dish['name'] = name_elem.text.strip()
                except:
                    continue
                
                if not dish['name']:
                    continue
                
                # Цена
                try:
                    price_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="price"]')
                    price_text = price_elem.text.strip().replace('₸', '').replace(' ', '').replace(',', '')
                    dish['price'] = float(price_text) if price_text else 0
                except:
                    dish['price'] = 0
                
                # Описание (ingredients + description)
                try:
                    desc_elem = item.find_element(By.CSS_SELECTOR, 'p')
                    dish['description'] = desc_elem.text.strip()
                except:
                    dish['description'] = ''
                
                # Фото
                try:
                    img_elem = item.find_element(By.TAG_NAME, 'img')
                    dish['image_url'] = img_elem.get_attribute('src')
                except:
                    dish['image_url'] = None
                
                # Категория (попробуем найти)
                dish['category'] = None
                
                dishes.append(dish)
                
            except Exception as e:
                continue
        
        print(f"  ✅ Собрано: {len(dishes)} блюд")
        if dishes:
            print(f"  Примеры:")
            for d in dishes[:3]:
                print(f"    - {d['name']} ({d['price']}₸)")
        
        return dishes
        
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return []

def main():
    print("="*70)
    print("ПАРСИНГ ВСЕХ МЕНЮ WOLT ALMATY")
    print("="*70)
    print()
    
    # Загружаем рестораны
    with open('almaty_wolt_restaurants.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Всего ресторанов: {len(restaurants)}")
    
    # Проверяем прогресс
    progress_file = 'almaty_menus_progress.json'
    if os.path.exists(progress_file):
        with open(progress_file, 'r', encoding='utf-8') as f:
            progress = json.load(f)
        restaurants = progress
        done = sum(1 for r in restaurants if r.get('menu_parsed'))
        print(f"Продолжаем с {done} ресторана")
    else:
        for r in restaurants:
            r['menu'] = []
            r['menu_parsed'] = False
    
    print()
    print("Запуск Chrome...")
    driver = setup_driver()
    
    try:
        total = len(restaurants)
        processed = 0
        
        for i, restaurant in enumerate(restaurants, 1):
            if restaurant.get('menu_parsed'):
                continue
            
            print(f"\n{'='*70}")
            print(f"[{i}/{total}] {restaurant.get('name')}")
            print(f"{'='*70}")
            
            # Парсим меню
            menu = parse_menu(driver, restaurant)
            restaurant['menu'] = menu
            restaurant['menu_parsed'] = True
            processed += 1
            
            # Сохранение каждые 10 ресторанов
            if processed % 10 == 0:
                with open(progress_file, 'w', encoding='utf-8') as f:
                    json.dump(restaurants, f, ensure_ascii=False, indent=2)
                print(f"\n💾 Прогресс сохранен: {processed} обработано")
            
            # Перезапуск Chrome каждые 20 ресторанов
            if processed % 20 == 0:
                print("\n🔄 Перезапуск Chrome...")
                try:
                    driver.quit()
                except:
                    pass
                time.sleep(5)
                driver = setup_driver()
                print("✅ Chrome перезапущен")
            
            time.sleep(2)
        
        # Финальное сохранение
        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        
        # Статистика
        total_dishes = sum(len(r.get('menu', [])) for r in restaurants)
        with_menu = sum(1 for r in restaurants if len(r.get('menu', [])) > 0)
        
        print("\n" + "="*70)
        print("ИТОГОВАЯ СТАТИСТИКА")
        print("="*70)
        print(f"Ресторанов: {len(restaurants)}")
        print(f"С меню: {with_menu}")
        print(f"ВСЕГО БЛЮД: {total_dishes}")
        print(f"Среднее: {total_dishes / with_menu:.1f} блюд/ресторан")
        print("="*70)
        
    finally:
        try:
            driver.quit()
        except:
            pass

if __name__ == '__main__':
    main()
