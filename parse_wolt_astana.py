"""
Парсер ресторанов Wolt для Астаны
Собирает все рестораны с координатами и базовой информацией
Адаптировано из успешных парсеров для Алматы и Шымкента
"""
import json
import ssl
import time
from urllib.request import urlopen, Request
from urllib.parse import quote

def fetch_wolt_data(city='astana'):
    """Получает данные о ресторанах Wolt для указанного города"""
    
    # URL API Wolt для получения списка ресторанов
    base_url = f'https://restaurant-api.wolt.com/v1/pages/restaurants'
    
    # Координаты центра Астаны
    lat = 51.1694
    lon = 71.4491
    
    url = f'{base_url}?lat={lat}&lon={lon}'
    
    print(f"🔍 Загружаю рестораны Wolt для Астаны...")
    print(f"URL: {url}")
    
    context = ssl._create_unverified_context()
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=30, context=context) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except Exception as e:
        print(f"❌ Ошибка загрузки: {e}")
        return None

def parse_restaurants(data):
    """Парсит данные ресторанов из ответа API"""
    restaurants = []
    
    if not data:
        return restaurants
    
    # Структура ответа Wolt: sections -> items -> venue
    try:
        sections = data.get('sections', [])
        
        for section in sections:
            items = section.get('items', [])
            
            for item in items:
                venue = item.get('venue', {})
                
                if not venue:
                    continue
                
                # Извлекаем основные данные
                restaurant = {
                    'id': venue.get('id', ''),
                    'name': venue.get('name', ''),
                    'slug': venue.get('slug', ''),
                    'address': venue.get('address', ''),
                    'city': 'Astana',
                    'latitude': venue.get('location', [0, 0])[1] if venue.get('location') else None,
                    'longitude': venue.get('location', [0, 0])[0] if venue.get('location') else None,
                    'rating': venue.get('rating', {}).get('score'),
                    'delivery_price': venue.get('delivery_price', ''),
                    'estimate_range': venue.get('estimate_range', ''),
                    'image_url': venue.get('image', {}).get('url') if venue.get('image') else None,
                    'cuisines': venue.get('tags', []),
                    'is_open': venue.get('online', True),
                    'wolt_url': f"https://wolt.com/ru/kaz/astana/restaurant/{venue.get('slug', '')}"
                }
                
                restaurants.append(restaurant)
                
    except Exception as e:
        print(f"❌ Ошибка парсинга: {e}")
    
    return restaurants

def save_to_json(restaurants, filename='astana_wolt_restaurants.json'):
    """Сохраняет рестораны в JSON файл"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    print(f"💾 Сохранено в {filename}")

def main():
    print("=" * 70)
    print("ПАРСИНГ РЕСТОРАНОВ WOLT - АСТАНА")
    print("=" * 70)
    print()
    
    # Получаем данные
    data = fetch_wolt_data()
    
    if not data:
        print("❌ Не удалось получить данные")
        return
    
    # Парсим рестораны
    restaurants = parse_restaurants(data)
    
    # Статистика
    print()
    print("=" * 70)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 70)
    print(f"📊 Всего ресторанов: {len(restaurants)}")
    
    # Подсчет ресторанов с координатами
    with_coords = sum(1 for r in restaurants if r.get('latitude') and r.get('longitude'))
    print(f"🗺️  С координатами: {with_coords} ({with_coords*100//len(restaurants) if restaurants else 0}%)")
    
    # Подсчет ресторанов с рейтингами
    with_rating = sum(1 for r in restaurants if r.get('rating'))
    print(f"⭐ С рейтингами: {with_rating} ({with_rating*100//len(restaurants) if restaurants else 0}%)")
    
    if with_rating > 0:
        avg_rating = sum(r.get('rating', 0) for r in restaurants if r.get('rating')) / with_rating
        print(f"📈 Средний рейтинг: {avg_rating:.2f}/10")
    
    # Сохраняем
    if restaurants:
        save_to_json(restaurants)
        print()
        print("✅ ГОТОВО! Данные сохранены в astana_wolt_restaurants.json")
        print()
        print("🔄 Следующий шаг: запустите парсинг меню")
        print("   python parse_wolt_astana_menus_selenium.py")
    else:
        print("⚠️  Рестораны не найдены")

if __name__ == '__main__':
    main()
