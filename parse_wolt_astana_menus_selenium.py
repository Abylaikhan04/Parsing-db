"""
Selenium-парсер меню Wolt для Астаны
Собирает полные меню всех ресторанов с ценами и фото
Адаптировано из успешных парсеров для Алматы и Шымкента
"""

import json
import time
import re
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Конфигурация
INPUT_FILE = "astana_wolt_restaurants.json"
OUTPUT_FILE = "astana_menus_selenium.json"
PROGRESS_FILE = "astana_menus_progress.json"
BASE_URL = "https://wolt.com/ru/kaz/astana/restaurant/"

# Счетчики
processed = 0
with_menu = 0
total_dishes = 0

def setup_driver():
    """Настройка Chrome WebDriver в headless режиме"""
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    driver = webdriver.Chrome(options=options)
    return driver

def extract_price(price_text):
    """Извлечение цены из текста"""
    if not price_text:
        return None
    price_text = price_text.strip().replace(' ', '').replace('\u00a0', '')
    match = re.search(r'(\d+(?:[.,]\d+)?)', price_text)
    if match:
        price = float(match.group(1).replace(',', '.'))
        return price
    return None

def scrape_restaurant_menu(driver, restaurant):
    """Скрапинг меню одного ресторана"""
    slug = restaurant.get('slug')
    name = restaurant.get('name', 'Unknown')
    
    if not slug:
        print(f"⚠️ Нет slug для {name}")
        return None
    
    url = BASE_URL + slug
    
    try:
        print(f"🔍 Загрузка: {name} ({url})")
        driver.get(url)
        
        wait = WebDriverWait(driver, 10)
        
        # Прокручиваем страницу для ленивой загрузки
        last_height = driver.execute_script("return document.body.scrollHeight")
        scroll_attempts = 0
        max_scrolls = 5
        
        while scroll_attempts < max_scrolls:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
            scroll_attempts += 1
        
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)
        
        # Ищем блюда в меню
        dishes = []
        
        selectors = [
            "[data-test-id*='horizontal-item-card']",
            "[data-test-id*='menu-item']",
            "[class*='ItemCard']",
            "[class*='MenuItem']"
        ]
        
        menu_items = []
        for selector in selectors:
            try:
                items = driver.find_elements(By.CSS_SELECTOR, selector)
                if items:
                    menu_items = items
                    print(f"   ✓ Найдено {len(items)} элементов меню (селектор: {selector})")
                    break
            except:
                continue
        
        if not menu_items:
            print(f"   ⚠️ Меню не найдено")
            return None
        
        # Ограничиваем количество элементов
        menu_items = menu_items[:100]
        
        for item in menu_items:
            try:
                # Название блюда
                name_selectors = [
                    "[data-test-id*='name']",
                    "h3", "h4",
                    "[class*='ItemCard'] [class*='name']",
                    "[class*='title']"
                ]
                
                dish_name = None
                for sel in name_selectors:
                    try:
                        elem = item.find_element(By.CSS_SELECTOR, sel)
                        dish_name = elem.text.strip()
                        if dish_name:
                            break
                    except:
                        continue
                
                if not dish_name:
                    continue
                
                # Цена
                price_selectors = [
                    "[data-test-id*='price']",
                    "[class*='price']",
                    "[class*='Price']"
                ]
                
                price_text = None
                for sel in price_selectors:
                    try:
                        elem = item.find_element(By.CSS_SELECTOR, sel)
                        price_text = elem.text.strip()
                        if price_text:
                            break
                    except:
                        continue
                
                price = extract_price(price_text) if price_text else None
                
                # Описание
                description = None
                try:
                    desc_elem = item.find_element(By.CSS_SELECTOR, "[class*='description'], p")
                    description = desc_elem.text.strip()
                except:
                    pass
                
                # Фото
                image_url = None
                try:
                    img_elem = item.find_element(By.CSS_SELECTOR, "img")
                    image_url = img_elem.get_attribute('src')
                except:
                    pass
                
                dish = {
                    'name': dish_name,
                    'price': price,
                    'description': description,
                    'image_url': image_url
                }
                
                dishes.append(dish)
                
            except Exception as e:
                continue
        
        if dishes:
            print(f"   ✅ Собрано {len(dishes)} блюд")
            return {
                'slug': slug,
                'name': name,
                'url': url,
                'menu_items': dishes
            }
        else:
            print(f"   ⚠️ Блюда не найдены")
            return None
            
    except Exception as e:
        print(f"   ❌ Ошибка: {e}")
        return None

def load_progress():
    """Загрузка прогресса из файла"""
    try:
        with open(PROGRESS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {'processed': 0, 'results': []}

def save_progress(progress):
    """Сохранение прогресса"""
    with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)

def main():
    global processed, with_menu, total_dishes
    
    print("=" * 70)
    print("ПАРСИНГ МЕНЮ WOLT - АСТАНА (SELENIUM)")
    print("=" * 70)
    print()
    
    # Загружаем рестораны
    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            restaurants = json.load(f)
    except FileNotFoundError:
        print(f"❌ Файл {INPUT_FILE} не найден!")
        print("   Сначала запустите: python parse_wolt_astana.py")
        return
    
    print(f"📖 Загружено ресторанов: {len(restaurants)}")
    
    # Загружаем прогресс
    progress = load_progress()
    processed = progress.get('processed', 0)
    results = progress.get('results', [])
    
    if processed > 0:
        print(f"🔄 Продолжаем с ресторана #{processed + 1}")
    
    # Настраиваем Selenium
    print("🌐 Запуск Chrome WebDriver...")
    driver = setup_driver()
    
    try:
        start_time = time.time()
        
        # Обрабатываем рестораны
        for i in range(processed, len(restaurants)):
            restaurant = restaurants[i]
            
            print(f"\n[{i+1}/{len(restaurants)}] {restaurant.get('name', 'Unknown')}")
            
            menu_data = scrape_restaurant_menu(driver, restaurant)
            
            if menu_data:
                results.append(menu_data)
                with_menu += 1
                total_dishes += len(menu_data['menu_items'])
            
            processed = i + 1
            
            # Автосохранение каждые 10 ресторанов
            if processed % 10 == 0:
                progress['processed'] = processed
                progress['results'] = results
                save_progress(progress)
                
                # Сохраняем финальный файл
                with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
                
                elapsed = time.time() - start_time
                avg_time = elapsed / processed
                remaining = (len(restaurants) - processed) * avg_time
                
                print(f"\n💾 Прогресс сохранён: {processed}/{len(restaurants)}")
                print(f"📊 С меню: {with_menu}, Блюд: {total_dishes}")
                print(f"⏱️  Осталось ~{remaining/60:.1f} минут")
            
            # Задержка между запросами
            time.sleep(2)
        
        # Финальное сохранение
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print("\n" + "=" * 70)
        print("✅ ПАРСИНГ ЗАВЕРШЁН!")
        print("=" * 70)
        print(f"📊 Обработано ресторанов: {processed}")
        print(f"📋 С меню: {with_menu}")
        print(f"🍽️  Всего блюд: {total_dishes}")
        print(f"📁 Результат: {OUTPUT_FILE}")
        
    finally:
        driver.quit()
        print("\n🛑 WebDriver остановлен")

if __name__ == '__main__':
    main()
