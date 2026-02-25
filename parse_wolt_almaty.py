"""
Парсер ресторанов Wolt для Алматы
Собирает все рестораны с координатами и базовой информацией
Адаптировано из успешного парсера для Шымкента
"""
import json
import ssl
import time
from urllib.request import urlopen, Request
from urllib.parse import quote

def fetch_wolt_data(city='almaty'):
    """Получает данные о ресторанах Wolt для указанного города"""
    
    # URL API Wolt для получения списка ресторанов
    # Используем тот же endpoint что и для Шымкента
    base_url = f'https://restaurant-api.wolt.com/v1/pages/restaurants'
    
    # Координаты центра Алматы
    lat = 43.238949
    lon = 76.889709
    
    url = f'{base_url}?lat={lat}&lon={lon}'
    
    print(f"🔍 Загружаю рестораны Wolt для Алматы...")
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
                    'city': 'Almaty',
                    'latitude': venue.get('location', [0, 0])[1] if venue.get('location') else None,
                    'longitude': venue.get('location', [0, 0])[0] if venue.get('location') else None,
                    'rating': venue.get('rating', {}).get('score'),
                    'delivery_price': venue.get('delivery_price', ''),
                    'estimate_range': venue.get('estimate_range', ''),
                    'image_url': venue.get('image', {}).get('url') if venue.get('image') else None,
                    'cuisines': venue.get('tags', []),
                    'is_open': venue.get('online', True),
                    'wolt_url': f"https://wolt.com/ru/kaz/almaty/restaurant/{venue.get('slug', '')}"
                }
                
                # Извлекаем preview меню если есть
                menu_items = venue.get('menu_items', [])
                if menu_items:
                    restaurant['menu_preview'] = []
                    for menu_item in menu_items:
                        dish = {
                            'name': menu_item.get('name', ''),
                            'description': menu_item.get('description', ''),
                            'price': menu_item.get('baseprice', 0) / 100,  # цена в тенге
                            'image_url': menu_item.get('image', {}).get('url') if menu_item.get('image') else None
                        }
                        restaurant['menu_preview'].append(dish)
                
                if restaurant['name']:
                    restaurants.append(restaurant)
    
    except Exception as e:
        print(f"❌ Ошибка парсинга: {e}")
    
    return restaurants

def save_results(restaurants, filename='almaty_wolt_restaurants.json'):
    """Сохраняет результаты в JSON файл"""
    
    # Убираем дубликаты по ID
    unique_restaurants = {}
    for rest in restaurants:
        rest_id = rest.get('id')
        if rest_id and rest_id not in unique_restaurants:
            unique_restaurants[rest_id] = rest
    
    restaurants_list = list(unique_restaurants.values())
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(restaurants_list, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Сохранено: {filename}")
    return restaurants_list

def print_stats(restaurants):
    """Выводит статистику по собранным данным"""
    print("\n" + "="*50)
    print("📊 СТАТИСТИКА")
    print("="*50)
    print(f"Всего ресторанов: {len(restaurants)}")
    print(f"С координатами: {sum(1 for r in restaurants if r.get('latitude'))}")
    print(f"С рейтингом: {sum(1 for r in restaurants if r.get('rating'))}")
    print(f"С preview меню: {sum(1 for r in restaurants if r.get('menu_preview'))}")
    
    total_dishes = sum(len(r.get('menu_preview', [])) for r in restaurants)
    print(f"Всего блюд в preview: {total_dishes}")
    
    if restaurants:
        avg_rating = sum(r.get('rating', 0) for r in restaurants if r.get('rating')) / max(sum(1 for r in restaurants if r.get('rating')), 1)
        print(f"Средний рейтинг: {avg_rating:.2f}")
    
    print("="*50)

def main():
    print("🍽️  ПАРСЕР WOLT АЛМАТЫ")
    print("="*50)
    
    # Получаем данные
    data = fetch_wolt_data('almaty')
    
    if not data:
        print("❌ Не удалось получить данные")
        return
    
    # Парсим рестораны
    restaurants = parse_restaurants(data)
    
    if not restaurants:
        print("❌ Не удалось распарсить рестораны")
        return
    
    # Выводим статистику
    print_stats(restaurants)
    
    # Сохраняем результаты
    save_results(restaurants)
    
    print("\n✅ Готово! Файл: almaty_wolt_restaurants.json")
    print("\n📝 Следующий шаг: Запустите parse_wolt_almaty_menus.py для сбора полных меню")

if __name__ == '__main__':
    main()
