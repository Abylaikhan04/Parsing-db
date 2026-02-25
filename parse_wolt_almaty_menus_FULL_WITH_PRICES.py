from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import json
import time
import re
from datetime import datetime

def setup_driver():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--lang=ru-RU')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    return webdriver.Chrome(options=options)

def extract_price(item):
    """Извлекает цену разными способами"""
    # Сначала пробуем разные селекторы
    price_selectors = [
        '[data-test-id*="price"]',
        '[data-test-id="Price"]',
        'span[class*="Price"]',
        'div[class*="price"]',
    ]
    
    for selector in price_selectors:
        try:
            price_elem = item.find_element(By.CSS_SELECTOR, selector)
            price_text = price_elem.text.strip()
            if price_text and '₸' in price_text:
                # Извлекаем число
                price_num = re.sub(r'[^\d]', '', price_text)
                if price_num:
                    return float(price_num)
        except:
            continue
    
    # Если не нашли - ищем в тексте всего элемента
    try:
        full_text = item.text
        matches = re.findall(r'(\d+[\s,]?\d*)\s*₸', full_text)
        if matches:
            price_text = matches[0].replace(' ', '').replace(',', '')
            return float(price_text)
    except:
        pass
    
    # Если всё равно не нашли - ищем любые span с цифрами и ₸
    try:
        spans = item.find_elements(By.TAG_NAME, 'span')
        for span in spans:
            text = span.text.strip()
            if '₸' in text:
                price_num = re.sub(r'[^\d]', '', text)
                if price_num:
                    return float(price_num)
    except:
        pass
    
    return 0

def parse_menu(driver, restaurant):
    """Парсит меню с ПРАВИЛЬНЫМИ ценами и категориями"""
    url = restaurant.get('wolt_url', '')
    
    if not url:
        return []
    
    try:
        print(f"  URL: {url}")
        driver.get(url)
        
        # Ждем загрузки - 10 секунд
        print(f"  Загрузка страницы...")
        time.sleep(10)
        
        # ПРОКРУЧИВАЕМ СТРАНИЦУ
        print(f"  Прокрутка для загрузки всех блюд...")
        for i in range(30):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
        
        # Ищем ВСЕ блюда
        dishes = []
        
        selectors = [
            '[data-test-id="horizontal-item-card"]',
            '[data-test-id*="horizontal-item"]',
            'div[class*="ItemCard"]',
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
        print(f"  Парсинг с ЦЕНАМИ...")
        
        current_category = ""
        
        for idx, item in enumerate(menu_items):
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
                
                # ЦЕНА - УЛУЧШЕННЫЙ ПАРСИНГ
                dish['price'] = extract_price(item)
                
                # Описание
                try:
                    desc_elem = item.find_element(By.CSS_SELECTOR, 'p')
                    dish['description'] = desc_elem.text.strip()
                except:
                    dish['description'] = ''
                
                # Изображение
                try:
                    img_elem = item.find_element(By.TAG_NAME, 'img')
                    dish['image_url'] = img_elem.get_attribute('src') or ''
                except:
                    dish['image_url'] = ''
                
                # Категория (берем из cuisines ресторана)
                dish['category'] = restaurant.get('cuisines', [''])[0] if restaurant.get('cuisines') else ''
                
                dishes.append(dish)
                
            except Exception as e:
                continue
        
        print(f"  ✅ Собрано: {len(dishes)} блюд")
        
        # Показываем примеры с ценами
        if dishes:
            print(f"  Примеры с ценами:")
            for dish in dishes[:3]:
                print(f"    - {dish['name']} ({dish['price']}₸)")
        
        return dishes
        
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return []

def main():
    print("="*70)
    print("ПАРСИНГ МЕНЮ С ЦЕНАМИ - ALMATY WOLT")
    print("="*70)
    
    # Загружаем данные
    with open('almaty_wolt_restaurants.json', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    # Загружаем прогресс если есть
    try:
        with open('almaty_menus_progress.json', encoding='utf-8') as f:
            progress_data = json.load(f)
        print(f"\nПродолжаем с прогресса...")
    except:
        progress_data = restaurants.copy()
        for r in progress_data:
            r['menu'] = []
            r['menu_parsed'] = False
    
    total = len(restaurants)
    processed_count = len([r for r in progress_data if r.get('menu_parsed')])
    
    print(f"\nВсего ресторанов: {total}")
    print(f"Уже обработано: {processed_count}")
    print(f"Осталось: {total - processed_count}")
    print(f"\nЗапуск Chrome...\n")
    
    driver = setup_driver()
    restart_counter = 0
    save_counter = 0
    
    for idx, restaurant in enumerate(progress_data):
        if restaurant.get('menu_parsed'):
            continue
        
        print("="*70)
        print(f"[{idx+1}/{total}] {restaurant.get('name', 'Unknown')}")
        print("="*70)
        
        menu = parse_menu(driver, restaurant)
        restaurant['menu'] = menu
        restaurant['menu_parsed'] = True
        
        # СОХРАНЯЕМ ПОСЛЕ КАЖДОГО РЕСТОРАНА
        with open('almaty_menus_progress.json', 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, ensure_ascii=False, indent=2)
        
        save_counter += 1
        
        # Перезапуск Chrome каждые 5 ресторанов (уменьшено из-за крашей)
        restart_counter += 1
        if restart_counter >= 5:
            print(f"\n🔄 Перезапуск Chrome (каждые 5 ресторанов)...\n")
            driver.quit()
            time.sleep(3)
            driver = setup_driver()
            restart_counter = 0
        
        if save_counter % 10 == 0:
            total_dishes = sum(len(r.get('menu', [])) for r in progress_data)
            with_menu = len([r for r in progress_data if len(r.get('menu', [])) > 0])
            avg = total_dishes / with_menu if with_menu > 0 else 0
            print(f"\n💾 Сохранено: {save_counter} ресторанов | Блюд: {total_dishes} | Средн: {avg:.1f}\n")
        
        time.sleep(2)
    
    driver.quit()
    
    # Финальная статистика
    total_dishes = sum(len(r.get('menu', [])) for r in progress_data)
    with_menu = len([r for r in progress_data if len(r.get('menu', [])) > 0])
    
    print("\n" + "="*70)
    print("ПАРСИНГ ЗАВЕРШЁН!")
    print(f"Ресторанов с меню: {with_menu}/{total}")
    print(f"Всего блюд: {total_dishes}")
    print(f"Среднее: {total_dishes/with_menu if with_menu > 0 else 0:.1f} блюд/ресторан")
    print("="*70)

if __name__ == "__main__":
    main()
