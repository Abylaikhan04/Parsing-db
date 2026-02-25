from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import time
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

def parse_menu(driver, restaurant):
    """Парсит меню одного ресторана с УВЕЛИЧЕННЫМ ОЖИДАНИЕМ"""
    url = restaurant.get('wolt_url', '')
    if not url:
        return []
    
    try:
        print(f"\n  Загружаю: {url}")
        driver.get(url)
        
        # УВЕЛИЧЕННОЕ ОЖИДАНИЕ - 15 секунд
        print(f"  Ожидание 15 сек...")
        time.sleep(15)
        
        # Проверяем, не закрыт ли ресторан
        try:
            page_text = driver.page_source.lower()
            closed_keywords = ['temporarily closed', 'временно закрыт', 'недоступен', 'unavailable', 'currently closed']
            if any(keyword in page_text for keyword in closed_keywords):
                print(f"  ⚠️  Ресторан закрыт или недоступен")
                return []
        except:
            pass
        
        # Скроллим БОЛЬШЕ раз
        print(f"  Скроллинг...")
        for i in range(30):  # Было 20, стало 30
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(0.5)
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight - 500);")
            time.sleep(0.3)
        
        # Ищем блюда
        dishes = []
        selectors = [
            '[data-test-id="horizontal-item-card"]',
            '[data-test-id*="horizontal-item"]',
            '[data-test-id*="menu-item"]',
            'div[class*="ItemCard"]',
            'div[class*="item-card"]'
        ]
        
        menu_items = []
        for selector in selectors:
            try:
                items = driver.find_elements(By.CSS_SELECTOR, selector)
                if items and len(items) > len(menu_items):
                    menu_items = items
                    print(f"  Найдено элементов с '{selector}': {len(items)}")
            except:
                continue
        
        if not menu_items:
            print(f"  ⚠️  Меню не найдено (возможно закрыт)")
            return []
        
        print(f"  Парсинг {len(menu_items)} блюд...")
        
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
                
                # Цена
                try:
                    price_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="price"]')
                    price_text = price_elem.text.strip().replace('₸', '').replace(' ', '').replace(',', '')
                    dish['price'] = float(price_text) if price_text else 0
                except:
                    dish['price'] = 0
                
                # Описание
                try:
                    desc_elem = item.find_element(By.CSS_SELECTOR, 'p')
                    dish['description'] = desc_elem.text.strip()
                except:
                    dish['description'] = ''
                
                # Изображение
                try:
                    img_elem = item.find_element(By.CSS_SELECTOR, 'img')
                    dish['image_url'] = img_elem.get_attribute('src') or ''
                except:
                    dish['image_url'] = ''
                
                dish['category'] = ''
                dishes.append(dish)
                
            except Exception as e:
                continue
        
        print(f"  ✅ Собрано: {len(dishes)} блюд")
        return dishes
        
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return []

def main():
    print("="*60)
    print("ПОВТОРНЫЙ ПАРСИНГ РЕСТОРАНОВ С ПУСТЫМ МЕНЮ")
    print("="*60)
    
    # Загружаем данные
    with open('almaty_menus_progress.json', encoding='utf-8') as f:
        data = json.load(f)
    
    # Находим рестораны с пустым меню
    empty_restaurants = [r for r in data if r.get('menu_parsed') and len(r.get('menu', [])) == 0]
    
    print(f"\nНайдено ресторанов с пустым меню: {len(empty_restaurants)}")
    print(f"Начинаю повторный парсинг...")
    print(f"Время старта: {datetime.now().strftime('%H:%M:%S')}\n")
    
    driver = setup_driver()
    processed = 0
    dishes_found = 0
    restart_counter = 0
    
    for idx, restaurant in enumerate(empty_restaurants):
        print(f"\n[{idx+1}/{len(empty_restaurants)}] {restaurant.get('name', 'Unknown')}")
        
        menu = parse_menu(driver, restaurant)
        
        if menu:
            # Обновляем данные
            # Находим этот ресторан в исходном массиве и обновляем
            for r in data:
                if r.get('slug') == restaurant.get('slug'):
                    r['menu'] = menu
                    r['menu_parsed'] = True
                    dishes_found += len(menu)
                    break
            
            # Сохраняем каждые 10 успешных парсингов
            processed += 1
            if processed % 10 == 0:
                with open('almaty_menus_progress.json', 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f"\n💾 Прогресс сохранён: +{processed} ресторанов, +{dishes_found} блюд")
        
        # Перезапуск Chrome каждые 20 ресторанов
        restart_counter += 1
        if restart_counter >= 20:
            print(f"\n🔄 Перезапуск Chrome...")
            driver.quit()
            time.sleep(3)
            driver = setup_driver()
            restart_counter = 0
        
        time.sleep(2)  # Пауза между ресторанами
    
    driver.quit()
    
    # Финальное сохранение
    with open('almaty_menus_progress.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print("\n" + "="*60)
    print("ПОВТОРНЫЙ ПАРСИНГ ЗАВЕРШЁН!")
    print(f"Успешно обработано: {processed} ресторанов")
    print(f"Собрано дополнительно: {dishes_found} блюд")
    print("="*60)

if __name__ == "__main__":
    main()
