"""
Парсинг каталога ресторанов Астаны из Wolt
ВАЖНО: В Wolt город называется 'nur-sultan', не 'astana'
"""
import json
import ssl
import urllib.request
import urllib.parse

# === КООРДИНАТЫ АСТАНЫ ===
ASTANA_LAT = 51.169392
ASTANA_LON = 71.449074

def fetch_wolt_restaurants():
    """Получить рестораны из Wolt для Астаны"""
    url = "https://restaurant-api.wolt.com/v1/pages/restaurants"
    
    # Параметры запроса
    params = {
        'lat': ASTANA_LAT,
        'lon': ASTANA_LON
    }
    
    # Формируем URL с параметрами
    query_string = urllib.parse.urlencode(params)
    full_url = f"{url}?{query_string}"
    
    print(f"[*] Загружаем каталог Wolt (Астана / Nur-Sultan)...")
    print(f"    URL: {full_url}")
    print(f"    Координаты: {ASTANA_LAT}, {ASTANA_LON}")
    
    # Создаём запрос с заголовками
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'ru-RU,ru;q=0.9',
        'Origin': 'https://wolt.com',
        'Referer': 'https://wolt.com/'
    }
    
    req = urllib.request.Request(full_url, headers=headers)
    
    try:
        # Отключаем проверку SSL
        context = ssl._create_unverified_context()
        
        with urllib.request.urlopen(req, context=context, timeout=30) as response:
            print(f"    Status: {response.status}")
            
            if response.status != 200:
                print(f"    [!] Ошибка HTTP {response.status}")
                return []
            
            data = json.loads(response.read().decode('utf-8'))
            
            # Извлекаем рестораны из структуры Wolt
            restaurants = []
            
            # Wolt возвращает данные в sections
            if 'sections' in data:
                for section in data['sections']:
                    items = section.get('items', [])
                    for item in items:
                        venue = item.get('venue', {})
                        if venue and 'slug' in venue:
                            # Извлекаем данные ресторана
                            delivers = venue.get('delivers', {})
                            delivery_price = ''
                            if isinstance(delivers, dict):
                                delivery_price = delivers.get('price', '')
                            
                            # Обработка тегов/кухонь
                            tags = venue.get('tags', [])
                            cuisines = []
                            if isinstance(tags, list):
                                for tag in tags:
                                    if isinstance(tag, dict):
                                        cuisines.append(tag.get('name', ''))
                                    elif isinstance(tag, str):
                                        cuisines.append(tag)
                            
                            restaurant = {
                                'id': venue.get('id', ''),
                                'name': venue.get('name', ''),
                                'slug': venue.get('slug', ''),
                                'address': venue.get('address', ''),
                                'city': 'Astana',
                                'latitude': venue.get('location', [0, 0])[1] if venue.get('location') else None,
                                'longitude': venue.get('location', [0, 0])[0] if venue.get('location') else None,
                                'rating': venue.get('rating', 0),
                                'delivery_price': delivery_price,
                                'estimate_range': venue.get('estimate_range', ''),
                                'image_url': venue.get('image', {}).get('url') if isinstance(venue.get('image'), dict) else None,
                                'cuisines': cuisines,
                                'is_open': venue.get('online', False),
                                # ВАЖНО: используем nur-sultan в URL!
                                'wolt_url': f"https://wolt.com/ru/kaz/nur-sultan/restaurant/{venue.get('slug', '')}"
                            }
                            restaurants.append(restaurant)
            
            print(f"    [✓] Найдено {len(restaurants)} ресторанов")
            return restaurants
            
    except Exception as e:
        print(f"    [X] Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return []

def main():
    print("="*70)
    print("СБОР КАТАЛОГА РЕСТОРАНОВ АСТАНЫ (NUR-SULTAN) ИЗ WOLT")
    print("="*70)
    
    # Получаем рестораны
    restaurants = fetch_wolt_restaurants()
    
    if not restaurants:
        print("\n[!] Не удалось загрузить рестораны из Wolt")
        return
    
    print(f"\n[✓] Получено {len(restaurants)} ресторанов")
    
    # Показываем примеры
    print("\nПримеры ресторанов:")
    for i, r in enumerate(restaurants[:5], 1):
        print(f"{i}. {r['name']}")
        print(f"   Slug: {r['slug']}")
        print(f"   URL: {r['wolt_url']}")
        print(f"   Координаты: {r['latitude']}, {r['longitude']}")
        print()
    
    # Сохраняем
    output_file = 'astana_wolt_restaurants_CORRECT.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    
    print(f"[✓] Каталог сохранён: {output_file}")
    print(f"[✓] Всего ресторанов: {len(restaurants)}")
    
    print("\n" + "="*70)
    print("ГОТОВО!")
    print("="*70)
    print(f"\nТеперь можно запустить парсинг меню:")
    print(f"python parse_astana_menus_selenium_CORRECT.py")

if __name__ == '__main__':
    main()
