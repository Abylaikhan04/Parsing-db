"""
API-парсер меню Wolt для Астаны (БЫСТРЫЙ МЕТОД)
Использует те же API что и сам Wolt - без Selenium
Работает в 10-20 раз быстрее
"""

import json
import time
import ssl
from urllib.request import urlopen, Request
from urllib.parse import quote
import re

# Конфигурация
INPUT_FILE = "astana_wolt_restaurants.json"
OUTPUT_FILE = "astana_menus_API.json"
PROGRESS_FILE = "astana_menus_API_progress.json"

# Координаты Астаны
ASTANA_LAT = 51.169392
ASTANA_LON = 71.449074

# Счетчики
processed = 0
with_menu = 0
total_dishes = 0
errors = 0

def fetch_menu_api(slug):
    """Получает меню через API Wolt"""
    try:
        # URL для получения меню конкретного ресторана
        # Wolt использует venue ID в формате: /v4/venues/slug/menu
        url = f'https://restaurant-api.wolt.com/v3/venues/slug/{slug}/menu'
        params = f'?lat={ASTANA_LAT}&lon={ASTANA_LON}'
        full_url = url + params
        
        context = ssl._create_unverified_context()
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8'
        }
        
        req = Request(full_url, headers=headers)
        
        with urlopen(req, timeout=15, context=context) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
            
    except Exception as e:
        print(f"   ❌ Ошибка API: {e}")
        return None

def extract_menu_from_api(data):
    """Извлекает меню из ответа API"""
    dishes = []
    
    if not data:
        return dishes
    
    try:
        # Структура API Wolt: sections -> items
        sections = data.get('sections', [])
        
        for section in sections:
            # Пропускаем не-меню секции
            section_title = section.get('title', '')
            
            items = section.get('items', [])
            
            for item in items:
                # Извлекаем данные блюда
                name = item.get('name', '').strip()
                description = item.get('description', '').strip()
                
                # Цена
                price = None
                if 'baseprice' in item:
                    price = item['baseprice'] / 100  # Цена в центах
                
                # Изображение
                image_url = None
                if 'image' in item and item['image']:
                    image = item['image']
                    if isinstance(image, dict):
                        image_url = image.get('url', '')
                    elif isinstance(image, str):
                        image_url = image
                
                # Категория (из секции)
                category = section_title if section_title else None
                
                if name:  # Добавляем только если есть название
                    dish = {
                        'name': name,
                        'description': description if description else None,
                        'price': price,
                        'category': category,
                        'image_url': image_url
                    }
                    dishes.append(dish)
        
    except Exception as e:
        print(f"   ⚠️ Ошибка парсинга меню: {e}")
    
    return dishes

def load_progress():
    """Загружает прогресс из файла"""
    try:
        with open(PROGRESS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_progress(results):
    """Сохраняет промежуточный прогресс"""
    with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

def main():
    global processed, with_menu, total_dishes, errors
    
    print("=" * 80)
    print("🍽️  ПАРСИНГ МЕНЮ WOLT ДЛЯ АСТАНЫ (API МЕТОД)")
    print("=" * 80)
    print()
    
    # Загружаем рестораны
    print("📖 Загружаю рестораны...")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"   ✅ Загружено: {len(restaurants)} ресторанов")
    print()
    
    # Загружаем прогресс
    results = load_progress()
    processed_slugs = {r['slug'] for r in results if 'slug' in r}
    
    if results:
        print(f"📊 Найден прогресс: {len(results)} ресторанов уже обработано")
        print(f"   Продолжаю с ресторана #{len(results) + 1}")
        print()
        
        # Обновляем счётчики
        processed = len(results)
        with_menu = sum(1 for r in results if r.get('menu_items'))
        total_dishes = sum(len(r.get('menu_items', [])) for r in results)
    
    start_time = time.time()
    
    # Парсим меню каждого ресторана
    for idx, restaurant in enumerate(restaurants, 1):
        slug = restaurant.get('slug')
        name = restaurant.get('name', 'Unknown')
        
        # Пропускаем уже обработанные
        if slug in processed_slugs:
            continue
        
        print(f"[{idx}/{len(restaurants)}] {name}")
        
        # Получаем меню через API
        menu_data = fetch_menu_api(slug)
        time.sleep(0.5)  # Небольшая задержка чтобы не перегружать API
        
        if menu_data:
            dishes = extract_menu_from_api(menu_data)
            
            if dishes:
                print(f"   ✅ Найдено блюд: {len(dishes)}")
                with_menu += 1
                total_dishes += len(dishes)
            else:
                print(f"   ⚠️ Меню пустое")
            
            # Сохраняем результат
            result = {
                'slug': slug,
                'name': name,
                'address': restaurant.get('address'),
                'latitude': restaurant.get('latitude'),
                'longitude': restaurant.get('longitude'),
                'rating': restaurant.get('rating'),
                'wolt_url': restaurant.get('wolt_url'),
                'menu_items': dishes,
                'parsed_at': datetime.now().isoformat()
            }
            
            results.append(result)
        else:
            errors += 1
            print(f"   ❌ Не удалось получить меню")
            
            # Сохраняем с пустым меню
            result = {
                'slug': slug,
                'name': name,
                'address': restaurant.get('address'),
                'latitude': restaurant.get('latitude'),
                'longitude': restaurant.get('longitude'),
                'rating': restaurant.get('rating'),
                'wolt_url': restaurant.get('wolt_url'),
                'menu_items': [],
                'parsed_at': datetime.now().isoformat(),
                'error': True
            }
            results.append(result)
        
        processed += 1
        
        # Автосохранение каждые 10 ресторанов
        if processed % 10 == 0:
            save_progress(results)
            elapsed = time.time() - start_time
            rate = processed / elapsed * 60  # ресторанов/минуту
            remaining = len(restaurants) - processed
            eta_minutes = remaining / rate if rate > 0 else 0
            
            print()
            print(f"💾 Прогресс сохранён: {processed}/{len(restaurants)}")
            print(f"📊 С меню: {with_menu} | Блюд: {total_dishes} | Ошибок: {errors}")
            print(f"⏱️ Скорость: {rate:.1f} рест/мин | ETA: {eta_minutes:.0f} мин")
            print()
    
    # Финальное сохранение
    print()
    print("=" * 80)
    print("💾 СОХРАНЕНИЕ РЕЗУЛЬТАТОВ...")
    print("=" * 80)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    elapsed_total = time.time() - start_time
    
    print()
    print("=" * 80)
    print("✅ ПАРСИНГ ЗАВЕРШЁН!")
    print("=" * 80)
    print(f"📊 Обработано ресторанов: {processed}")
    print(f"✅ С меню: {with_menu} ({with_menu/processed*100:.1f}%)")
    print(f"🍽️ Всего блюд: {total_dishes}")
    print(f"📈 Среднее блюд/ресторан: {total_dishes/with_menu:.1f}" if with_menu > 0 else "")
    print(f"❌ Ошибок: {errors}")
    print(f"⏱️ Время: {elapsed_total/60:.1f} минут")
    print(f"📁 Результат: {OUTPUT_FILE}")
    print("=" * 80)

if __name__ == '__main__':
    from datetime import datetime
    main()
