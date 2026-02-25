"""
Парсинг меню ресторанов Алматы через Selenium
Собирает блюда: название, цена, описание, фото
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
    url = restaurant.get('wolt_url')
    name = restaurant.get('name', 'Unknown')
    
    if not url:
        print(f"  ПРОПУСК: нет URL")
        return []
    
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
            
            # Ограничиваем 50 блюдами
            items = items[:50]
            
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
                    
                    # Цена
                    dish_price = 0
                    try:
                        price_elem = item.find_element(By.CSS_SELECTOR, '[data-test-id*="price"]')
                        price_text = price_elem.text.strip().replace('₸', '').replace(' ', '').replace(',', '')
                        dish_price = float(price_text)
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
    print("ПАРСИНГ МЕНЮ РЕСТОРАНОВ АЛМАТЫ")
    print("="*70)
    
    # Загружаем рестораны
    with open('almaty_wolt_restaurants.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Всего ресторанов: {len(restaurants)}")
    
    # Проверяем прогресс
    progress_file = 'almaty_menus_progress.json'
    if os.path.exists(progress_file):
        print("Найден файл прогресса, продолжаем...")
        with open(progress_file, 'r', encoding='utf-8') as f:
            restaurants = json.load(f)
        done = sum(1 for r in restaurants if r.get('menu_parsed') and len(r.get('menu', [])) > 0)
        print(f"Уже обработано: {done}/{len(restaurants)}")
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
        
        for i, restaurant in enumerate(restaurants, 1):
            # Пропускаем обработанные
            if restaurant.get('menu_parsed') and len(restaurant.get('menu', [])) > 0:
                continue
            
            print(f"\n\n[{i}/{total}] НАЧАЛО ПАРСИНГА")
            
            # Парсим меню
            menu = parse_menu(driver, restaurant)
            restaurant['menu'] = menu
            restaurant['menu_parsed'] = True
            processed += 1
            
            # Сохраняем прогресс каждые 5 ресторанов
            if processed % 5 == 0:
                with open(progress_file, 'w', encoding='utf-8') as f:
                    json.dump(restaurants, f, ensure_ascii=False, indent=2)
                print(f"\nПРОГРЕСС СОХРАНЕН: {processed} обработано")
            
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
        print(f"Всего блюд: {total_dishes}")
        print(f"Среднее блюд/ресторан: {total_dishes/len(restaurants):.1f}")
        print("="*70)
        
    finally:
        driver.quit()
        print("\nChrome закрыт")

if __name__ == '__main__':
    main()
