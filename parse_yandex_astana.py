"""
Парсер ресторанов и меню из Яндекс.Еда для Астаны
Аналогично успешному парсеру для Алматы
"""

import json
import ssl
import time
from urllib.request import urlopen, Request
from urllib.parse import quote

# Координаты Астаны
ASTANA_LAT = 51.169392
ASTANA_LON = 71.449074

def fetch_yandex_eda_restaurants():
    """Получает список ресторанов Астаны из Яндекс.Еда"""
    
    print("🔍 Загружаю каталог ресторанов из Яндекс.Еда...")
    
    # API endpoint Яндекс.Еды - пробуем разные варианты
    urls = [
        f'https://eda.yandex.kz/api/v1/places?latitude={ASTANA_LAT}&longitude={ASTANA_LON}&shippingType=delivery',
        f'https://eda.yandex.kz/api/v2/catalog?latitude={ASTANA_LAT}&longitude={ASTANA_LON}',
        f'https://eda.yandex.kz/api/v2/menu/places?latitude={ASTANA_LAT}&longitude={ASTANA_LON}'
    ]
    
    url = urls[0]  # Пробуем первый
    
    context = ssl._create_unverified_context()
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8'
    }
    
    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=30, context=context) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

def parse_restaurants_from_catalog(data):
    """Извлекает рестораны из каталога"""
    restaurants = []
    
    if not data:
        return restaurants
    
    try:
        # Ищем блоки с ресторанами
        blocks = data.get('payload', {}).get('blocks', [])
        
        for block in blocks:
            places = block.get('payload', {}).get('places', [])
            
            for place in places:
                place_data = place.get('data', {})
                
                restaurant = {
                    'id': place_data.get('slug', ''),
                    'name': place_data.get('name', ''),
                    'slug': place_data.get('slug', ''),
                    'address': place_data.get('address', {}).get('short', ''),
                    'city': 'Astana',
                    'rating': place_data.get('rating'),
                    'delivery_time': place_data.get('delivery_time'),
                    'price_category': place_data.get('price_category'),
                    'cuisines': place_data.get('cuisines', []),
                    'is_open': place_data.get('is_available', True),
                    'yandex_url': f"https://eda.yandex.kz/restaurant/{place_data.get('slug', '')}"
                }
                
                restaurants.append(restaurant)
        
    except Exception as e:
        print(f"⚠️ Ошибка парсинга: {e}")
    
    return restaurants

def fetch_restaurant_menu(slug):
    """Получает меню ресторана"""
    
    url = f'https://eda.yandex.kz/api/v2/menu/retrieve/{slug}'
    
    context = ssl._create_unverified_context()
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=15, context=context) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except Exception as e:
        return None

def parse_menu_from_api(data):
    """Извлекает блюда из меню"""
    dishes = []
    
    if not data:
        return dishes
    
    try:
        payload = data.get('payload', {})
        categories = payload.get('categories', [])
        
        for category in categories:
            category_name = category.get('name', '')
            items = category.get('items', [])
            
            for item in items:
                name = item.get('name', '')
                description = item.get('description', '')
                price = item.get('price')
                
                # Изображение
                image_url = None
                if 'picture' in item:
                    picture = item['picture']
                    if isinstance(picture, dict):
                        image_url = picture.get('uri', '')
                    elif isinstance(picture, str):
                        image_url = picture
                
                if name:
                    dish = {
                        'name': name,
                        'description': description if description else None,
                        'price': price,
                        'category': category_name,
                        'image_url': image_url
                    }
                    dishes.append(dish)
    
    except Exception as e:
        print(f"   ⚠️ Ошибка парсинга меню: {e}")
    
    return dishes

def main():
    print("=" * 80)
    print("🍽️  ПАРСИНГ АСТАНЫ: ЯНДЕКС.ЕДА")
    print("=" * 80)
    print()
    
    # Получаем каталог
    catalog_data = fetch_yandex_eda_restaurants()
    
    if not catalog_data:
        print("❌ Не удалось загрузить каталог")
        return
    
    restaurants = parse_restaurants_from_catalog(catalog_data)
    
    print(f"✅ Найдено ресторанов: {len(restaurants)}")
    print()
    
    # Сохраняем каталог
    with open('astana_yandex_restaurants.json', 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    
    print(f"📁 Каталог сохранён: astana_yandex_restaurants.json")
    print()
    
    # Парсим меню
    print("=" * 80)
    print("📋 ПАРСИНГ МЕНЮ...")
    print("=" * 80)
    print()
    
    results = []
    total_dishes = 0
    with_menu = 0
    
    for idx, restaurant in enumerate(restaurants, 1):
        slug = restaurant['slug']
        name = restaurant['name']
        
        print(f"[{idx}/{len(restaurants)}] {name}")
        
        menu_data = fetch_restaurant_menu(slug)
        time.sleep(0.5)
        
        if menu_data:
            dishes = parse_menu_from_api(menu_data)
            
            if dishes:
                print(f"   ✅ Блюд: {len(dishes)}")
                with_menu += 1
                total_dishes += len(dishes)
            else:
                print(f"   ⚠️ Меню пустое")
            
            restaurant['menu_items'] = dishes
            results.append(restaurant)
        else:
            print(f"   ❌ Не удалось получить меню")
            restaurant['menu_items'] = []
            results.append(restaurant)
        
        # Автосохранение каждые 10 ресторанов
        if idx % 10 == 0:
            with open('astana_yandex_menus.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            print()
            print(f"💾 Прогресс: {idx}/{len(restaurants)} | С меню: {with_menu} | Блюд: {total_dishes}")
            print()
    
    # Финальное сохранение
    with open('astana_yandex_menus.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print()
    print("=" * 80)
    print("✅ ГОТОВО!")
    print("=" * 80)
    print(f"📊 Ресторанов: {len(restaurants)}")
    print(f"✅ С меню: {with_menu}")
    print(f"🍽️ Всего блюд: {total_dishes}")
    print(f"📁 Файл: astana_yandex_menus.json")
    print("=" * 80)

if __name__ == '__main__':
    main()
