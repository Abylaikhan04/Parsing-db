#!/usr/bin/env python3
"""
Поиск информации о меню через 2GIS API
Ищем рестораны в Шымкенте и получаем их контакты/сайты
"""

import httpx
import json
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
API_KEY = "f405caee-425c-48c4-8b7d-d18128b938f0"
CATALOG_FILE = BASE_DIR / "exports" / "shymkent_wolt_catalog.json"
OUTPUT_FILE = BASE_DIR / "exports" / "shymkent_2gis_enhanced.json"

def search_restaurant_2gis(name, lat=42.3417, lon=69.5901):
    """Ищет ресторан в 2GIS и получает детали"""
    
    # Поиск
    search_url = "https://catalog.api.2gis.com/3.0/items"
    params = {
        "q": name,
        "lat": lat,
        "lon": lon,
        "radius": 5000,  # 5 км
        "type": "branch",
        "fields": "items.reviews,items.links,items.contact_groups,items.schedules,items.rubrics",
        "key": API_KEY,
        "locale": "ru_KZ"
    }
    
    try:
        with httpx.Client(timeout=10) as client:
            resp = client.get(search_url, params=params)
            if resp.status_code != 200:
                return None
            
            data = resp.json()
            items = data.get('result', {}).get('items', [])
            
            if not items:
                return None
            
            # Берем первый результат
            item = items[0]
            
            return {
                "id": item.get('id'),
                "name": item.get('name'),
                "address": item.get('address_name'),
                "phones": [c.get('text') for c in item.get('contact_groups', [{}])[0].get('contacts', []) if c.get('type') == 'phone'],
                "website": next((l.get('href') for l in item.get('links', []) if l.get('type') == 'website'), None),
                "social_links": [l.get('href') for l in item.get('links', []) if l.get('type') in ['social', 'instagram', 'facebook']],
                "reviews_count": item.get('reviews', {}).get('general_review_count', 0),
                "rating": item.get('reviews', {}).get('general_rating', 0)
            }
    
    except Exception as e:
        print(f"    Ошибка: {e}")
        return None

def main():
    print("=" * 80)
    print("ПОИСК ИНФОРМАЦИИ О РЕСТОРАНАХ В 2GIS")
    print("=" * 80)
    print()
    
    # Загружаем каталог Wolt
    with open(CATALOG_FILE, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # Фильтруем рестораны БЕЗ preview меню
    restaurants_without_menu = [
        r for r in catalog 
        if not r.get('venue_preview_items') or len(r.get('venue_preview_items', [])) == 0
    ]
    
    print(f"[*] Всего ресторанов в Wolt: {len(catalog)}")
    print(f"[*] Без preview меню: {len(restaurants_without_menu)}")
    print()
    
    # Ограничим поиск для теста
    limit = 50  # Только первые 50 для теста
    print(f"[!] Ищем первые {limit} для теста")
    print()
    
    results = []
    found_count = 0
    
    for idx, restaurant in enumerate(restaurants_without_menu[:limit], 1):
        name = restaurant.get('name', '')
        location = restaurant.get('location', [])
        lat = location[0] if len(location) > 0 else 42.3417
        lon = location[1] if len(location) > 1 else 69.5901
        
        print(f"[{idx}/{limit}] {name}")
        
        gis_data = search_restaurant_2gis(name, lat, lon)
        
        if gis_data:
            print(f"  ✓ Найдено в 2GIS")
            if gis_data['website']:
                print(f"    Website: {gis_data['website']}")
            if gis_data['social_links']:
                print(f"    Social: {', '.join(gis_data['social_links'])}")
            if gis_data['phones']:
                print(f"    Phones: {', '.join(gis_data['phones'])}")
            
            results.append({
                "wolt_data": {
                    "slug": restaurant.get('slug'),
                    "name": name,
                    "location": location
                },
                "gis_data": gis_data
            })
            found_count += 1
        else:
            print(f"  ✗ Не найдено")
        
        # Пауза
        time.sleep(0.5)
    
    # Сохраняем
    print(f"\n[*] Сохраняю результаты...")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Статистика
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Проверено: {limit}")
    print(f"Найдено в 2GIS: {found_count} ({found_count/limit*100:.1f}%)")
    print(f"С website: {sum(1 for r in results if r['gis_data']['website'])}")
    print(f"С соцсетями: {sum(1 for r in results if r['gis_data']['social_links'])}")
    print(f"С телефонами: {sum(1 for r in results if r['gis_data']['phones'])}")
    print(f"\nФайл: {OUTPUT_FILE}")
    print()

if __name__ == "__main__":
    main()
