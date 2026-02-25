"""
Selenium-парсер меню Wolt для Алматы (ПРОДОЛЖЕНИЕ)
Продолжает с последнего обработанного ресторана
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
INPUT_FILE = "almaty_wolt_restaurants.json"
OUTPUT_FILE = "almaty_menus_selenium.json"
TEMP_FILE = "almaty_menus_selenium_TEMP.json"
BASE_URL = "https://wolt.com/ru/kaz/almaty/restaurant/"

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
                    print(f"  ✓ Найдено элементов: {len(items)}")
                    break
            except:
                continue
        
        if not menu_items:
            print(f"  ⚠️ Меню не найдено")
            return {
                'restaurant_name': name,
                'slug': slug,
                'url': url,
                'dishes': [],
                'scraped_at': datetime.now().isoformat()
            }
        
        # Парсим каждое блюдо
        for item in menu_items:
            try:
                dish_name = None
                name_selectors = [
                    "[data-test-id*='item-name']",
                    "[class*='ItemName']",
                    "h3", "h4"
                ]
                for sel in name_selectors:
                    try:
                        name_elem = item.find_element(By.CSS_SELECTOR, sel)
                        dish_name = name_elem.text.strip()
                        if dish_name:
                            break
                    except:
                        continue
                
                if not dish_name:
                    continue
                
                price = None
                price_selectors = [
                    "[data-test-id*='price']",
                    "[class*='Price']",
                    "[class*='price']"
                ]
                for sel in price_selectors:
                    try:
                        price_elem = item.find_element(By.CSS_SELECTOR, sel)
                        price_text = price_elem.text.strip()
                        price = extract_price(price_text)
                        if price:
                            break
                    except:
                        continue
                
                description = None
                desc_selectors = [
                    "[data-test-id*='item-description']",
                    "[class*='Description']",
                    "p"
                ]
                for sel in desc_selectors:
                    try:
                        desc_elem = item.find_element(By.CSS_SELECTOR, sel)
                        description = desc_elem.text.strip()
                        if description and description != dish_name:
                            break
                    except:
                        continue
                
                image_url = None
                try:
                    img_elem = item.find_element(By.TAG_NAME, "img")
                    image_url = img_elem.get_attribute("src")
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
        
        print(f"  ✅ Извлечено блюд: {len(dishes)}")
        
        return {
            'restaurant_name': name,
            'slug': slug,
            'url': url,
            'dishes': dishes,
            'scraped_at': datetime.now().isoformat()
        }
        
    except TimeoutException:
        print(f"  ⏱️ Timeout")
        return None
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return None

def main():
    global processed, with_menu, total_dishes
    
    print("="*60)
    print("🚀 SELENIUM ПАРСЕР МЕНЮ WOLT ДЛЯ АЛМАТЫ (ПРОДОЛЖЕНИЕ)")
    print("="*60)
    
    # Загружаем рестораны
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    # Загружаем уже обработанные
    existing_results = []
    start_index = 0
    
    try:
        with open(TEMP_FILE, 'r', encoding='utf-8') as f:
            existing_results = json.load(f)
        start_index = len(existing_results)
        print(f"✅ Найдено {start_index} уже обработанных ресторанов")
    except FileNotFoundError:
        print("⚠️ Temp файл не найден, начинаем с начала")
    
    print(f"📊 Всего ресторанов: {len(restaurants)}")
    print(f"🔄 Продолжаем с: {start_index + 1}")
    print(f"⏳ Осталось: {len(restaurants) - start_index}")
    print(f"⏱️ Примерное время: {(len(restaurants) - start_index) * 15 / 60:.1f} минут")
    print()
    
    # Настраиваем драйвер
    print("🔧 Настройка Chrome WebDriver...")
    driver = setup_driver()
    print("✅ WebDriver готов")
    print()
    
    results = existing_results.copy()
    save_interval = 20
    
    try:
        for i in range(start_index, len(restaurants)):
            restaurant = restaurants[i]
            print(f"\n[{i+1}/{len(restaurants)}] ", end="")
            
            result = scrape_restaurant_menu(driver, restaurant)
            
            if result:
                results.append(result)
                processed += 1
                
                if result['dishes']:
                    with_menu += 1
                    total_dishes += len(result['dishes'])
            
            # Сохраняем промежуточные результаты
            if (i + 1) % save_interval == 0:
                with open(TEMP_FILE, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
                total_with_menu = len([r for r in results if r.get('dishes')])
                total_all_dishes = sum(len(r.get('dishes', [])) for r in results)
                print(f"\n💾 Промежуточное сохранение: {len(results)} ресторанов")
                print(f"📊 С меню: {total_with_menu}, Всего блюд: {total_all_dishes}")
            
            time.sleep(0.5)
        
        # Финальное сохранение
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        total_with_menu = len([r for r in results if r.get('dishes')])
        total_all_dishes = sum(len(r.get('dishes', [])) for r in results)
        
        print("\n" + "="*60)
        print("✅ ПАРСИНГ ЗАВЕРШЕН!")
        print("="*60)
        print(f"📊 Обработано ресторанов: {len(results)}/{len(restaurants)}")
        print(f"🍽️ С меню: {total_with_menu} ({total_with_menu/len(results)*100:.1f}%)")
        print(f"📋 Всего блюд: {total_all_dishes}")
        if total_with_menu > 0:
            print(f"📈 Среднее: {total_all_dishes/total_with_menu:.1f} блюд на ресторан")
        print(f"💾 Результаты: {OUTPUT_FILE}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Прервано пользователем")
        with open(TEMP_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"✅ Сохранено: {TEMP_FILE}")
        
    finally:
        driver.quit()
        print("\n🏁 WebDriver закрыт")

if __name__ == "__main__":
    main()
