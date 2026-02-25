#!/usr/bin/env python3
"""
Скрапинг меню ресторанов Wolt через Selenium
Открывает каждую страницу ресторана в браузере и извлекает полное меню
"""

import json
import time
import sys
from pathlib import Path
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# Пути
BASE_DIR = Path(__file__).parent.parent
CATALOG_FILE = BASE_DIR / "exports" / "shymkent_wolt_catalog.json"
OUTPUT_FILE = BASE_DIR / "exports" / "shymkent_wolt_menus_selenium.json"

def setup_driver(headless=True):
    """Настройка Chrome WebDriver"""
    options = Options()
    if headless:
        options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    return driver

def scrape_menu(driver, slug, restaurant_name):
    """Извлекает меню из страницы ресторана"""
    url = f"https://wolt.com/ru/kaz/shymkent/restaurant/{slug}"
    
    try:
        print(f"  [*] Открываю: {url}")
        driver.get(url)
        
        # Ждем загрузки меню (ищем блюда)
        print(f"  [*] Жду загрузки меню...")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "[data-test-id*='horizontal-item-card']"))
        )
        
        # Дополнительная задержка для полной загрузки
        time.sleep(3)
        
        # Прокручиваем вниз чтобы загрузить все блюда
        print(f"  [*] Прокручиваю страницу...")
        last_height = driver.execute_script("return document.body.scrollHeight")
        scroll_attempts = 0
        max_scrolls = 5
        
        while scroll_attempts < max_scrolls:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
            scroll_attempts += 1
        
        # Извлекаем блюда
        print(f"  [*] Парсю блюда...")
        menu_items = []
        
        # Ищем карточки блюд по разным селекторам
        dish_elements = driver.find_elements(By.CSS_SELECTOR, "[data-test-id*='horizontal-item-card'], [data-test-id*='venue.item']")
        
        if not dish_elements:
            # Пробуем альтернативные селекторы
            dish_elements = driver.find_elements(By.CSS_SELECTOR, "article, [role='article']")
        
        print(f"  [*] Найдено элементов: {len(dish_elements)}")
        
        for elem in dish_elements:
            try:
                # Извлекаем название
                name_elem = elem.find_elements(By.TAG_NAME, "h3")
                if not name_elem:
                    name_elem = elem.find_elements(By.CSS_SELECTOR, "[data-test-id*='item-name']")
                if not name_elem:
                    continue
                    
                name = name_elem[0].text.strip()
                if not name:
                    continue
                
                # Извлекаем цену
                price_text = None
                price_elements = elem.find_elements(By.CSS_SELECTOR, "[data-test-id*='price']")
                if not price_elements:
                    # Ищем по паттерну (цифры + ₸)
                    price_elements = elem.find_elements(By.XPATH, ".//*[contains(text(), '₸')]")
                
                if price_elements:
                    price_text = price_elements[0].text.strip()
                    # Извлекаем число из строки типа "1 990 ₸"
                    price_text = price_text.replace('₸', '').replace(' ', '').strip()
                
                # Извлекаем описание
                description = ""
                desc_elements = elem.find_elements(By.TAG_NAME, "p")
                if desc_elements:
                    description = desc_elements[0].text.strip()
                
                # Извлекаем изображение
                image_url = ""
                img_elements = elem.find_elements(By.TAG_NAME, "img")
                if img_elements:
                    image_url = img_elements[0].get_attribute("src")
                
                menu_items.append({
                    "name": name,
                    "price": price_text,
                    "description": description,
                    "image_url": image_url
                })
                
            except Exception as e:
                continue
        
        return menu_items
        
    except Exception as e:
        print(f"  [!] Ошибка: {e}")
        return []

def main():
    print("=" * 80)
    print("СКРАПИНГ МЕНЮ WOLT ЧЕРЕЗ SELENIUM")
    print("=" * 80)
    print()
    
    # Загружаем каталог
    print("[1] Загружаю каталог...")
    with open(CATALOG_FILE, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # Фильтруем рестораны БЕЗ preview меню
    restaurants_without_menu = [
        r for r in catalog 
        if not r.get('venue_preview_items') or len(r.get('venue_preview_items', [])) == 0
    ]
    
    print(f"[*] Всего ресторанов: {len(catalog)}")
    print(f"[*] Без preview меню: {len(restaurants_without_menu)}")
    print(f"[!] Это займет примерно {len(restaurants_without_menu) * 15 // 60} минут")
    print()
    
    # Настройка драйвера
    print("\n[2] Настраиваю браузер...")
    driver = setup_driver(headless=True)
    
    # Результаты
    results = []
    success_count = 0
    failed_count = 0
    
    try:
        # Обрабатываем рестораны
        print(f"\n[3] Начинаю скрапинг ({len(restaurants_without_menu)} ресторанов)...")
        print()
        
        for idx, restaurant in enumerate(restaurants_without_menu, 1):
            slug = restaurant.get('slug', '')
            name = restaurant.get('name', 'Unknown')
            
            print(f"[{idx}/{len(restaurants_without_menu)}] {name}")
            
            if not slug:
                print(f"  [!] Нет slug, пропускаю")
                failed_count += 1
                continue
            
            menu_items = scrape_menu(driver, slug, name)
            
            if menu_items:
                print(f"  [✓] Найдено блюд: {len(menu_items)}")
                results.append({
                    "slug": slug,
                    "name": name,
                    "wolt_id": restaurant.get('venue', {}).get('id'),
                    "menu_items": menu_items,
                    "scraped_at": datetime.now().isoformat()
                })
                success_count += 1
            else:
                print(f"  [✗] Меню не найдено")
                failed_count += 1
            
            # Пауза между запросами
            if idx < len(restaurants_without_menu):
                time.sleep(2)
            
            # Промежуточное сохранение каждые 10 ресторанов
            if idx % 10 == 0:
                print(f"\n  [*] Промежуточное сохранение ({len(results)} ресторанов)...")
                with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
        
    finally:
        driver.quit()
    
    # Сохраняем результаты
    print(f"\n[4] Сохраняю результаты...")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Статистика
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Обработано: {len(restaurants_without_menu)}")
    print(f"Успешно: {success_count} ({success_count/len(restaurants_without_menu)*100:.1f}%)")
    print(f"Ошибки: {failed_count}")
    print(f"\nВсего блюд: {sum(len(r['menu_items']) for r in results)}")
    print(f"Среднее на ресторан: {sum(len(r['menu_items']) for r in results)/len(results):.1f}" if results else "0")
    print(f"\nФайл: {OUTPUT_FILE}")
    print()

if __name__ == "__main__":
    main()
