"""
Продвинутый парсер с Selenium для сайта shym.restoran.kz
Используется для сайтов с динамической загрузкой контента
"""
import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

def setup_driver():
    """Настройка Chrome драйвера"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Без GUI
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def parse_restaurant_list(driver, url):
    """Парсит список ресторанов со страницы"""
    print(f"Загрузка: {url}")
    driver.get(url)
    
    # Ждем загрузки страницы
    time.sleep(3)
    
    # Прокручиваем страницу для загрузки всех элементов
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height
    
    restaurants = []
    
    # Ищем карточки ресторанов
    try:
        cards = driver.find_elements(By.CSS_SELECTOR, '.place-card, .restaurant-card, .cafe-card')
        print(f"Найдено карточек: {len(cards)}")
        
        for card in cards:
            try:
                restaurant = {}
                
                # Название и ссылка
                try:
                    link = card.find_element(By.CSS_SELECTOR, 'a[href*="/restaurant/"], a[href*="/cafe/"]')
                    restaurant['name'] = link.text.strip()
                    restaurant['url'] = link.get_attribute('href')
                except:
                    pass
                
                # Изображение
                try:
                    img = card.find_element(By.TAG_NAME, 'img')
                    restaurant['image_url'] = img.get_attribute('src')
                except:
                    pass
                
                # Адрес
                try:
                    address = card.find_element(By.CSS_SELECTOR, '.address, .location')
                    restaurant['address'] = address.text.strip()
                except:
                    pass
                
                # Рейтинг
                try:
                    rating = card.find_element(By.CSS_SELECTOR, '.rating, .rate')
                    restaurant['rating'] = float(rating.text.strip())
                except:
                    pass
                
                if restaurant.get('name'):
                    restaurants.append(restaurant)
            
            except Exception as e:
                print(f"Ошибка парсинга карточки: {e}")
                continue
    
    except Exception as e:
        print(f"Ошибка поиска карточек: {e}")
    
    return restaurants

def parse_restaurant_detail(driver, url):
    """Парсит детальную страницу ресторана"""
    print(f"  Загрузка деталей: {url}")
    driver.get(url)
    time.sleep(2)
    
    details = {}
    
    try:
        # Название
        try:
            title = driver.find_element(By.TAG_NAME, 'h1')
            details['name'] = title.text.strip()
        except:
            pass
        
        # Адрес
        try:
            address = driver.find_element(By.CSS_SELECTOR, '.address, .location')
            details['address'] = address.text.strip()
        except:
            pass
        
        # Телефон
        try:
            phone = driver.find_element(By.CSS_SELECTOR, '.phone, a[href^="tel:"]')
            details['phone'] = phone.text.strip()
        except:
            pass
        
        # Описание
        try:
            description = driver.find_element(By.CSS_SELECTOR, '.description, .about')
            details['description'] = description.text.strip()
        except:
            pass
        
        # Рейтинг
        try:
            rating = driver.find_element(By.CSS_SELECTOR, '.rating, .rate')
            details['rating'] = float(rating.text.strip())
        except:
            pass
        
        # Режим работы
        try:
            hours = driver.find_element(By.CSS_SELECTOR, '.working-hours, .schedule')
            details['working_hours'] = hours.text.strip()
        except:
            pass
        
        # Меню (если есть)
        try:
            menu_items = []
            dishes = driver.find_elements(By.CSS_SELECTOR, '.menu-item, .dish')
            for dish in dishes[:10]:  # Берем первые 10 блюд
                try:
                    dish_name = dish.find_element(By.CSS_SELECTOR, '.name, .title').text.strip()
                    try:
                        dish_price = dish.find_element(By.CSS_SELECTOR, '.price').text.strip()
                    except:
                        dish_price = None
                    
                    menu_items.append({
                        'name': dish_name,
                        'price': dish_price
                    })
                except:
                    continue
            
            if menu_items:
                details['menu'] = menu_items
        except:
            pass
    
    except Exception as e:
        print(f"  Ошибка парсинга деталей: {e}")
    
    return details

def main():
    print("Парсинг ресторанов с Selenium...")
    print("ВНИМАНИЕ: Требуется установленный ChromeDriver!")
    print("Установка: pip install selenium")
    print("Скачать ChromeDriver: https://chromedriver.chromium.org/")
    print()
    
    try:
        driver = setup_driver()
    except Exception as e:
        print(f"Ошибка инициализации драйвера: {e}")
        print("\nДля использования Selenium нужно:")
        print("1. pip install selenium")
        print("2. Скачать ChromeDriver и добавить в PATH")
        return
    
    try:
        categories = [
            ('restaurant', 'Рестораны'),
            ('cafe', 'Кафе'),
            ('coffee', 'Кофейни'),
        ]
        
        all_restaurants = []
        
        for category, name in categories:
            print(f"\n{'='*60}")
            print(f"Парсинг категории: {name}")
            print(f"{'='*60}")
            
            url = f'https://shym.restoran.kz/{category}'
            restaurants = parse_restaurant_list(driver, url)
            
            print(f"Найдено: {len(restaurants)} ресторанов")
            
            # Опционально загружаем детали
            load_details = input("Загрузить детали? (y/n): ").lower() == 'y'
            
            if load_details:
                for i, restaurant in enumerate(restaurants, 1):
                    print(f"{i}/{len(restaurants)}: {restaurant.get('name', 'Unknown')}")
                    if restaurant.get('url'):
                        details = parse_restaurant_detail(driver, restaurant['url'])
                        restaurant.update(details)
                    
                    # Сохраняем промежуточные результаты
                    if i % 10 == 0:
                        with open(f'selenium_partial_{category}.json', 'w', encoding='utf-8') as f:
                            json.dump(restaurants[:i], f, ensure_ascii=False, indent=2)
            
            all_restaurants.extend(restaurants)
        
        # Сохраняем все данные
        output_file = 'selenium_restoran_kz_all.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_restaurants, f, ensure_ascii=False, indent=2)
        
        print(f"\n{'='*60}")
        print(f"Готово!")
        print(f"Всего ресторанов: {len(all_restaurants)}")
        print(f"Данные сохранены в: {output_file}")
        print(f"{'='*60}")
    
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
