"""
Парсинг меню ресторанов Астаны через Selenium
Собирает блюда: название, цена, описание, фото
ВАЖНО: В Wolt город называется 'nur-sultan', не 'astana'
"""
import json
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

def setup_driver():
    """Настройка Chrome драйвера"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--lang=ru')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def parse_menu(driver, restaurant):
    """Парсит меню ресторана"""
    slug = restaurant.get('slug', '')
    name = restaurant.get('name', 'Unknown')
    wolt_url = restaurant.get('wolt_url', '')
    
    if not slug:
        print(f"  ПРОПУСК: нет slug")
        return []
    
    # Используем готовый URL из каталога (уже с nur-sultan)
    if not wolt_url:
        wolt_url = f"https://wolt.com/ru/kaz/nur-sultan/restaurant/{slug}"
    
    url = wolt_url
    
    try:
        print(f"\n{'='*70}")
        print(f"РЕСТОРАН: {name}")
        print(f"URL: {url}")
        print(f"{'='*70}")
        
        driver.get(url)
        print("Загрузка страницы...")
        time.sleep(5)
        print("Страница загружена!")
        
        # Прокрутка для загрузки контента
        print("Прокрутка страницы...")
        for i in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)
        print("Прокрутка завершена!")
        
        # Поиск блюд
        print("Поиск блюд на странице...")
        dishes = []
        
        # Ищем карточки блюд
        try:
            # Пробуем разные селекторы
            items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id="horizontal-item-card"]')
            if not items:
                items = driver.find_elements(By.CSS_SELECTOR, '[data-test-id*="item-card"]')
            
            print(f"Найдено карточек: {len(items)}")
            
            # Собираем ВСЕ блюда (без ограничений)
            
            for idx, item in enumerate(items, 1):
                try:
                    # Название
                    try:
                        name_elem = item.find_element(By.TAG_NAME, 'h3')
                        dish_name = name_elem.text.strip()
                    except:
                        continue
                    
                    if not dish_name:
                        continue
                    
                    # Цена - пробуем разные способы
                    dish_price = 0
                    
                    # Способ 1: data-test-id price
                    try:
                        price_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="price"]')
                        price_text = price_elem.text.strip().replace('₸', '').replace('KZT', '').replace(' ', '').replace(',', '').replace('\u202f', '')
                        if price_text and price_text.replace('.', '').isdigit():
                            dish_price = float(price_text)
                    except:
                        pass
                    
                    # Способ 2: ищем текст с ₸ или KZT
                    if dish_price == 0:
                        try:
                            # Сначала ищем ₸
                            price_elems = item.find_elements(By.XPATH, ".//*[contains(text(), '₸') or contains(text(), 'KZT')]")
                            for price_el in price_elems:
                                text = price_el.text.strip()
                                # Извлекаем число перед ₸ или KZT
                                import re
                                match = re.search(r'([\d\s,\.]+)\s*(₸|KZT)', text)
                                if match:
                                    price_text = match.group(1).replace(' ', '').replace(',', '').replace('\u202f', '')
                                    if price_text.replace('.', '').isdigit():
                                        dish_price = float(price_text)
                                        break
                        except:
                            pass
                    
                    # Способ 3: ищем по классам
                    if dish_price == 0:
                        try:
                            price_selectors = [
                                '[class*="price"]',
                                '[class*="Price"]',
                                'span[class*="sc-"]',  # styled-components
                            ]
                            for selector in price_selectors:
                                try:
                                    price_elem = item.find_element(By.CSS_SELECTOR, selector)
                                    text = price_elem.text.strip()
                                    if '₸' in text:
                                        import re
                                        match = re.search(r'([\d\s,\.]+)\s*₸', text)
                                        if match:
                                            price_text = match.group(1).replace(' ', '').replace(',', '').replace('\u202f', '')
                                            if price_text.replace('.', '').isdigit():
                                                dish_price = float(price_text)
                                                break
                                except:
                                    continue
                        except:
                            pass
                    
                    # Описание
                    dish_desc = ''
                    try:
                        desc_elem = item.find_element(By.TAG_NAME, 'p')
                        dish_desc = desc_elem.text.strip()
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
                    
                    # Показываем прогресс каждые 10 блюд
                    if idx % 10 == 0:
                        print(f"  Обработано блюд: {idx}")
                
                except Exception as e:
                    continue
            
            print(f"\nСОБРАНО БЛЮД: {len(dishes)}")
            
            # Показываем примеры
            if dishes:
                print("\nПРИМЕРЫ БЛЮД:")
                for dish in dishes[:3]:
                    print(f"  - {dish['name']} ({dish['price']:.0f}₸)")
            
            return dishes
            
        except Exception as e:
            print(f"ОШИБКА при поиске блюд: {e}")
            return []
        
    except Exception as e:
        print(f"ОШИБКА: {e}")
        return []

def main():
    print("="*70)
    print("ПАРСИНГ МЕНЮ РЕСТОРАНОВ АСТАНЫ (NUR-SULTAN)")
    print("="*70)
    
    # Загружаем рестораны из ПРАВИЛЬНОГО файла
    restaurants_file = 'astana_wolt_restaurants_CORRECT.json'
    if not os.path.exists(restaurants_file):
        print(f"ОШИБКА: файл {restaurants_file} не найден!")
        print("Сначала запустите: python parse_wolt_astana_CORRECT.py")
        return
    
    with open(restaurants_file, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Всего ресторанов: {len(restaurants)}")
    
    # Проверяем прогресс
    progress_file = 'astana_menus_selenium.json'
    if os.path.exists(progress_file):
        print("Найден файл прогресса, продолжаем...")
        with open(progress_file, 'r', encoding='utf-8') as f:
            progress_data = json.load(f)
        done = sum(1 for r in progress_data if r.get('menu_parsed'))
        print(f"Уже обработано: {done}/{len(progress_data)}")
        restaurants = progress_data
    else:
        for r in restaurants:
            r['menu'] = []
            r['menu_parsed'] = False
    
    # Запуск Chrome
    print("\nЗапуск Chrome...")
    driver = setup_driver()
    print("Chrome запущен!")
    
    try:
        total = len(restaurants)
        processed = 0
        success = 0
        
        for i, restaurant in enumerate(restaurants, 1):
            # Пропускаем обработанные
            if restaurant.get('menu_parsed'):
                continue
            
            print(f"\n\n[{i}/{total}] НАЧАЛО ПАРСИНГА")
            print(f"Всего обработано на данный момент: {sum(1 for r in restaurants if r.get('menu_parsed'))}/{total}")
            
            # Парсим меню
            menu = parse_menu(driver, restaurant)
            restaurant['menu'] = menu
            restaurant['menu_parsed'] = True
            processed += 1
            
            if len(menu) > 0:
                success += 1
            
            # Сохраняем прогресс каждые 5 ресторанов
            if processed % 5 == 0:
                with open(progress_file, 'w', encoding='utf-8') as f:
                    json.dump(restaurants, f, ensure_ascii=False, indent=2)
                print(f"\nПРОГРЕСС СОХРАНЕН: {processed} обработано, {success} с меню")
            
            # Перезапуск Chrome каждые 20 ресторанов
            if processed % 20 == 0:
                print("\nПЕРЕЗАПУСК CHROME...")
                try:
                    driver.quit()
                except:
                    pass
                time.sleep(3)
                driver = setup_driver()
                print("Chrome перезапущен!")
            
            time.sleep(2)
        
        # Финальное сохранение
        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        
        # Статистика
        total_dishes = sum(len(r.get('menu', [])) for r in restaurants)
        restaurants_with_menu = sum(1 for r in restaurants if len(r.get('menu', [])) > 0)
        
        print("\n" + "="*70)
        print("ИТОГОВАЯ СТАТИСТИКА")
        print("="*70)
        print(f"Всего ресторанов: {len(restaurants)}")
        print(f"С меню: {restaurants_with_menu}")
        print(f"Без меню: {len(restaurants) - restaurants_with_menu}")
        print(f"Всего блюд: {total_dishes}")
        print(f"Среднее блюд/ресторан: {total_dishes/len(restaurants):.1f}")
        print("="*70)
        
    finally:
        driver.quit()
        print("\nChrome закрыт")

if __name__ == '__main__':
    main()
