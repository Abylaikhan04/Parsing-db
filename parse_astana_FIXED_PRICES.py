"""
ПАРСИНГ АСТАНЫ С ЦЕНАМИ - ИСПРАВЛЕННАЯ ВЕРСИЯ
Использует ПРАВИЛЬНЫЕ селекторы для текущей версии Wolt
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

def setup_driver():
    """Настройка Chrome драйвера"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--lang=ru')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def extract_price(text):
    """Извлекает цену из текста"""
    if not text:
        return 0
    
    # Убираем все кроме цифр, пробелов и разделителей
    text = text.replace('₸', '').replace('KZT', '').replace('тг', '')
    text = text.replace('\u202f', ' ').replace('\xa0', ' ')
    
    # Ищем число
    match = re.search(r'([\d\s]+)', text)
    if match:
        number_str = match.group(1).replace(' ', '').strip()
        if number_str and number_str.isdigit():
            return float(number_str)
    
    return 0

def parse_menu_advanced(driver, restaurant):
    """Улучшенный парсинг меню - все возможные методы"""
    slug = restaurant.get('slug', '')
    name = restaurant.get('name', 'Unknown')
    wolt_url = restaurant.get('wolt_url', '')
    
    if not slug:
        return []
    
    if not wolt_url:
        wolt_url = f"https://wolt.com/ru/kaz/nur-sultan/restaurant/{slug}"
    
    try:
        print(f"\n{'='*70}")
        print(f"РЕСТОРАН: {name}")
        print(f"URL: {wolt_url}")
        
        driver.get(wolt_url)
        
        # Ждем загрузки контента
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
        except:
            pass
        
        time.sleep(5)
        
        # Прокрутка
        for i in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.5)
        
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)
        
        dishes = []
        
        # МЕТОД 1: Ищем по data-test-id
        items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id*="item-card"], [data-test-id*="menu-item"]')
        
        # МЕТОД 2: Если не нашли, ищем по структуре (li с блюдами)
        if len(items) < 5:
            items = driver.find_elements(By.CSS_SELECTOR, 'li[class*="Item"], li[data-test-id*="item"]')
        
        # МЕТОД 3: Поиск по button с role
        if len(items) < 5:
            items = driver.find_elements(By.CSS_SELECTOR, 'button[role="button"]')
            # Фильтруем - берем только те что содержат h3
            items = [item for item in items if item.find_elements(By.TAG_NAME, 'h3')]
        
        print(f"Найдено потенциальных блюд: {len(items)}")
        
        for idx, item in enumerate(items, 1):
            try:
                # Название блюда
                dish_name = None
                try:
                    name_elem = item.find_element(By.TAG_NAME, 'h3')
                    dish_name = name_elem.text.strip()
                except:
                    try:
                        name_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="name"]')
                        dish_name = name_elem.text.strip()
                    except:
                        continue
                
                if not dish_name:
                    continue
                
                # ЦЕНА - пробуем ВСЕ методы
                dish_price = 0
                item_text = item.text
                
                # Метод 1: Извлекаем из всего текста элемента
                if item_text:
                    price = extract_price(item_text)
                    if price > 0:
                        dish_price = price
                
                # Метод 2: Ищем span/div с ценой
                if dish_price == 0:
                    try:
                        # Все span элементы
                        price_candidates = item.find_elements(By.TAG_NAME, 'span')
                        for candidate in price_candidates:
                            text = candidate.text.strip()
                            if text and ('₸' in text or 'KZT' in text or 'тг' in text or text.replace(' ', '').isdigit()):
                                price = extract_price(text)
                                if price > 0:
                                    dish_price = price
                                    break
                    except:
                        pass
                
                # Метод 3: data-test-id с price
                if dish_price == 0:
                    try:
                        price_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="price"]')
                        price = extract_price(price_elem.text)
                        if price > 0:
                            dish_price = price
                    except:
                        pass
                
                # Метод 4: Ищем текст с символом валюты через XPath
                if dish_price == 0:
                    try:
                        xpath_queries = [
                            ".//*[contains(text(), '₸')]",
                            ".//*[contains(text(), 'KZT')]",
                            ".//*[contains(text(), 'тг')]"
                        ]
                        for xpath in xpath_queries:
                            elems = item.find_elements(By.XPATH, xpath)
                            for elem in elems:
                                price = extract_price(elem.text)
                                if price > 0:
                                    dish_price = price
                                    break
                            if dish_price > 0:
                                break
                    except:
                        pass
                
                # Описание
                dish_desc = ''
                try:
                    # Ищем p после h3
                    paras = item.find_elements(By.TAG_NAME, 'p')
                    for p in paras:
                        text = p.text.strip()
                        # Пропускаем цены
                        if text and '₸' not in text and 'KZT' not in text and len(text) > 10:
                            dish_desc = text
                            break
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
                
                # Логирование каждые 20 блюд
                if idx % 20 == 0:
                    print(f"  Обработано: {idx}, с ценами: {sum(1 for d in dishes if d['price'] > 0)}")
            
            except Exception as e:
                continue
        
        # Статистика
        total = len(dishes)
        with_prices = sum(1 for d in dishes if d['price'] > 0)
        print(f"\n✅ СОБРАНО: {total} блюд, {with_prices} с ценами ({with_prices*100/total:.1f}% если есть)" if total > 0 else "❌ Блюд не найдено")
        
        # Показываем примеры
        if with_prices > 0:
            print("\nПРИМЕРЫ С ЦЕНАМИ:")
            examples = [d for d in dishes if d['price'] > 0][:3]
            for d in examples:
                print(f"  - {d['name']}: {d['price']:.0f}₸")
        
        return dishes
        
    except Exception as e:
        print(f"❌ ОШИБКА: {e}")
        return []

def main():
    print("="*70)
    print("RE-SCRAPE АСТАНЫ - ИСПРАВЛЕННАЯ ВЕРСИЯ")
    print("="*70)
    
    # Загружаем рестораны
    restaurants_file = 'astana_wolt_restaurants_CORRECT.json'
    with open(restaurants_file, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Всего ресторанов: {len(restaurants)}")
    
    # Файл для сохранения
    output_file = 'astana_menus_WITH_PRICES.json'
    
    # Проверяем прогресс
    if os.path.exists(output_file):
        print(f"\nНайден файл прогресса: {output_file}")
        with open(output_file, 'r', encoding='utf-8') as f:
            progress_data = json.load(f)
        
        done = sum(1 for r in progress_data if r.get('menu_parsed'))
        print(f"Уже обработано: {done}/{len(progress_data)}")
        restaurants = progress_data
    else:
        for r in restaurants:
            r['menu'] = []
            r['menu_parsed'] = False
    
    print("\nЗапуск Chrome...")
    driver = setup_driver()
    print("✅ Chrome запущен!\n")
    
    try:
        total = len(restaurants)
        processed = 0
        
        for i, restaurant in enumerate(restaurants, 1):
            if restaurant.get('menu_parsed'):
                continue
            
            print(f"\n[{i}/{total}] Прогресс: {processed} обработано")
            
            menu = parse_menu_advanced(driver, restaurant)
            restaurant['menu'] = menu
            restaurant['menu_parsed'] = True
            processed += 1
            
            # Сохраняем каждые 5 ресторанов
            if processed % 5 == 0:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(restaurants, f, ensure_ascii=False, indent=2)
                
                total_dishes = sum(len(r['menu']) for r in restaurants if r.get('menu_parsed'))
                dishes_with_prices = sum(sum(1 for d in r['menu'] if d.get('price', 0) > 0) for r in restaurants if r.get('menu_parsed'))
                
                print(f"\n💾 ПРОГРЕСС СОХРАНЕН")
                print(f"   Обработано: {processed}/{total}")
                print(f"   Всего блюд: {total_dishes}")
                print(f"   С ценами: {dishes_with_prices} ({dishes_with_prices*100/total_dishes:.1f}%)")
            
            # Перезапуск Chrome каждые 25 ресторанов
            if processed % 25 == 0:
                print("\n🔄 ПЕРЕЗАПУСК CHROME...")
                try:
                    driver.quit()
                except:
                    pass
                time.sleep(3)
                driver = setup_driver()
                print("✅ Chrome перезапущен!")
            
            time.sleep(2)
        
        # Финальное сохранение
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        
        # Итоговая статистика
        total_dishes = sum(len(r['menu']) for r in restaurants)
        dishes_with_prices = sum(sum(1 for d in r['menu'] if d.get('price', 0) > 0) for r in restaurants)
        restaurants_with_menu = sum(1 for r in restaurants if len(r['menu']) > 0)
        
        print("\n" + "="*70)
        print("🎉 ПАРСИНГ ЗАВЕРШЕН!")
        print("="*70)
        print(f"Ресторанов всего: {total}")
        print(f"С меню: {restaurants_with_menu}")
        print(f"Всего блюд: {total_dishes}")
        print(f"Блюд с ценами: {dishes_with_prices} ({dishes_with_prices*100/total_dishes:.1f}%)")
        print(f"\n📁 Файл: {output_file}")
        print("="*70)
        
    finally:
        driver.quit()
        print("\nChrome закрыт")

if __name__ == '__main__':
    main()
