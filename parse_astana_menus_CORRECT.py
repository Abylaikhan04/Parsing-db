"""
Парсер меню через API Wolt для Астаны (без Selenium)
Адаптировано из успешного парсера Алматы
"""
import json
import ssl
import time
from urllib.request import urlopen, Request
from urllib.parse import quote
from datetime import datetime

INPUT_FILE = "astana_wolt_restaurants.json"
OUTPUT_FILE = "astana_menus_API.json"
PROGRESS_FILE = "astana_menus_API_progress.json"

def fetch_menu(slug):
    """Получает меню ресторана через API"""
    # Пробуем разные endpoints (как для Алматы)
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
            category = section.get('title', '')
            
            for item in items:
                # Пропускаем не-блюда (баннеры, заголовки и т.д.)
                if not item.get('name'):
                    continue
                
                dish = {
                    'name': item.get('name', ''),
                    'description': item.get('description', ''),
                    'price': item.get('baseprice', 0) / 100,  # цена в тенге
                    'category': category,
                    'image_url': None
                }
                
                # Извлекаем URL фото
                if item.get('image'):
                    dish['image_url'] = item['image'].get('url')
                
                # Пропускаем если нет названия или цены
                if dish['name'] and dish['price'] > 0:
                    dishes.append(dish)
    
    except Exception as e:
        pass
    
    return dishes

def load_progress():
    """Загружает прогресс"""
    try:
        with open(PROGRESS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_progress(results):
    """Сохраняет прогресс"""
    with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

def main():
    print("🍽️  API ПАРСЕР МЕНЮ WOLT АСТАНЫ")
    print("="*80)
    
    # Загружаем рестораны
    print("\n📖 Читаю рестораны...")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"   ✅ Загружено: {len(restaurants)} ресторанов\n")
    
    # Загружаем прогресс
    results = load_progress()
    processed_slugs = {r['slug'] for r in results if 'slug' in r}
    
    if results:
        print(f"📊 Найден прогресс: {len(results)} ресторанов уже обработано")
        print(f"   Продолжаю с ресторана #{len(results) + 1}\n")
    
    start_time = time.time()
    with_menu = len([r for r in results if len(r.get('menu_items', [])) > 0])
    total_dishes = sum(len(r.get('menu_items', [])) for r in results)
    errors = len([r for r in results if r.get('error')])
    
    # Парсим меню
    for idx, restaurant in enumerate(restaurants, 1):
        name = restaurant.get('name', 'Unknown')
        slug = restaurant.get('slug')
        
        # Пропускаем уже обработанные
        if slug in processed_slugs:
            continue
        
        print(f"[{idx}/{len(restaurants)}] {name}")
        
        if not slug:
            print("   ⚠️ Нет slug")
            result = {**restaurant, 'menu_items': [], 'error': 'no_slug', 'parsed_at': datetime.now().isoformat()}
            results.append(result)
            errors += 1
            continue
        
        # Получаем меню через API
        data = fetch_menu(slug)
        menu = parse_menu_data(data)
        
        if menu:
            print(f"   ✅ Блюд: {len(menu)}")
            with_menu += 1
            total_dishes += len(menu)
        else:
            if data:
                print(f"   ⚠️ Меню пустое")
            else:
                print(f"   ❌ Не удалось получить меню")
                errors += 1
        
        # Сохраняем результат
        result = {
            'slug': slug,
            'name': name,
            'address': restaurant.get('address'),
            'latitude': restaurant.get('latitude'),
            'longitude': restaurant.get('longitude'),
            'rating': restaurant.get('rating'),
            'wolt_url': restaurant.get('wolt_url'),
            'menu_items': menu,
            'parsed_at': datetime.now().isoformat()
        }
        
        if not data:
            result['error'] = 'api_failed'
        
        results.append(result)
        
        # Автосохранение каждые 10 ресторанов
        if len(results) % 10 == 0:
            save_progress(results)
            elapsed = time.time() - start_time
            rate = len(results) / elapsed * 60 if elapsed > 0 else 0
            remaining = len(restaurants) - len(results)
            eta_minutes = remaining / rate if rate > 0 else 0
            
            print()
            print(f"💾 Прогресс сохранён: {len(results)}/{len(restaurants)}")
            print(f"📊 С меню: {with_menu} | Блюд: {total_dishes} | Ошибок: {errors}")
            print(f"⏱️ Скорость: {rate:.1f} рест/мин | ETA: {eta_minutes:.0f} мин")
            print()
        
        # Пауза между запросами
        time.sleep(0.5)
    
    # Финальное сохранение
    print()
    print("=" * 80)
    print("💾 СОХРАНЕНИЕ РЕЗУЛЬТАТОВ...")
    print("=" * 80)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    elapsed_total = time.time() - start_time
    
    # Статистика
    print()
    print("=" * 80)
    print("✅ ПАРСИНГ ЗАВЕРШЁН!")
    print("=" * 80)
    print(f"📊 Обработано ресторанов: {len(results)}")
    print(f"✅ С меню: {with_menu} ({with_menu/len(results)*100:.1f}%)")
    print(f"🍽️ Всего блюд: {total_dishes}")
    print(f"📈 Среднее блюд/ресторан: {total_dishes/with_menu:.1f}" if with_menu > 0 else "")
    print(f"❌ Ошибок: {errors}")
    print(f"⏱️ Время: {elapsed_total/60:.1f} минут")
    print(f"📁 Результат: {OUTPUT_FILE}")
    print("=" * 80)

if __name__ == '__main__':
    main()
