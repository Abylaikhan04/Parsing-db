"""
Парсер меню через API Wolt (без Selenium)
Намного быстрее и надежнее
"""
import json
import ssl
import time
from urllib.request import urlopen, Request
from urllib.parse import quote

def fetch_menu(slug):
    """Получает меню ресторана через API"""
    # Пробуем разные endpoints
    endpoints = [
        f'https://restaurant-api.wolt.com/v3/venues/slug/{slug}/menu',
        f'https://restaurant-api.wolt.com/v1/venues/slug/{slug}',
        f'https://consumer-api.wolt.com/v1/pages/restaurants/{slug}/menu'
    ]
    
    context = ssl._create_unverified_context()
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'ru'
    }
    
    for url in endpoints:
        try:
            req = Request(url, headers=headers)
            with urlopen(req, timeout=15, context=context) as response:
                data = json.loads(response.read().decode('utf-8'))
                return data
        except Exception as e:
            continue
    
    print(f"    ❌ Ни один API endpoint не сработал")
    return None

def parse_menu_data(data):
    """Парсит меню из ответа API"""
    dishes = []
    
    if not data:
        return dishes
    
    try:
        # Ищем секции меню
        sections = data.get('sections', [])
        
        for section in sections:
            # Пропускаем не-меню секции
            if section.get('type') not in ['list', 'menu']:
                continue
            
            items = section.get('items', [])
            
            for item in items:
                # Пропускаем не-блюда (баннеры, заголовки и т.д.)
                if not item.get('name'):
                    continue
                
                dish = {
                    'name': item.get('name', ''),
                    'description': item.get('description', ''),
                    'price': item.get('baseprice', 0) / 100,  # цена в тенге
                    'image_url': None
                }
                
                # Извлекаем URL фото
                if item.get('image'):
                    dish['image_url'] = item['image'].get('url')
                
                # Пропускаем если нет названия или цены
                if dish['name'] and dish['price'] > 0:
                    dishes.append(dish)
    
    except Exception as e:
        print(f"    ❌ Ошибка парсинга: {e}")
    
    return dishes

def main():
    print("🍽️  API ПАРСЕР МЕНЮ WOLT АЛМАТЫ")
    print("="*70)
    
    # Загружаем рестораны
    with open('almaty_wolt_restaurants.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"📊 Всего ресторанов: {len(restaurants)}")
    
    # Тестируем на первых 10
    test_restaurants = restaurants[:10]
    print(f"🧪 Тестируем на {len(test_restaurants)} ресторанах\n")
    
    for i, restaurant in enumerate(test_restaurants, 1):
        name = restaurant.get('name', 'Unknown')
        slug = restaurant.get('slug')
        
        print(f"[{i}/{len(test_restaurants)}] {name}")
        
        if not slug:
            print("    ⚠️  Нет slug")
            restaurant['menu'] = []
            continue
        
        # Получаем меню через API
        data = fetch_menu(slug)
        menu = parse_menu_data(data)
        
        restaurant['menu'] = menu
        print(f"    ✅ Собрано блюд: {len(menu)}")
        
        # Пауза между запросами
        time.sleep(0.5)
    
    # Сохраняем результаты
    with open('almaty_menus_API_TEST.json', 'w', encoding='utf-8') as f:
        json.dump(test_restaurants, f, ensure_ascii=False, indent=2)
    
    # Статистика
    print("\n" + "="*70)
    print("📊 РЕЗУЛЬТАТЫ")
    print("="*70)
    print(f"Обработано ресторанов: {len(test_restaurants)}")
    
    total_dishes = sum(len(r.get('menu', [])) for r in test_restaurants)
    print(f"Всего блюд: {total_dishes}")
    print(f"Среднее: {total_dishes / len(test_restaurants):.1f} блюд/ресторан")
    print("="*70)
    
    print(f"\n✅ Результаты в: almaty_menus_API_TEST.json")
    print(f"⚡ Время работы: ~{len(test_restaurants) * 0.5:.0f} секунд (вместо 5+ минут с Selenium!)")

if __name__ == '__main__':
    main()
