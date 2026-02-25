#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch all restaurants from Yandex.Eda catalog using the search API.
Uses real browser headers from Network tab inspection.
"""
import httpx
import json
import csv
import time
import sys
from pathlib import Path

# Fix console encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


def fetch_yandex_restaurants(lat=43.2005098942723, lon=76.87013243611658, search_text=""):
    """Fetch restaurants from Yandex.Eda search API"""
    
    url = "https://eda.yandex.kz/eats/v1/full-text-search/v1/search"
    
    # Headers from actual browser request (Network tab)
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "ru",
        "cache-control": "no-cache",
        "content-type": "application/json;charset=UTF-8",
        "origin": "https://eda.yandex.kz",
        "pragma": "no-cache",
        "referer": "https://eda.yandex.kz/ru-kz/search",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1",
        "x-app-version": "18.8.9",
        "x-client-session": "mjy9952n-2ja1kzboaxo-senlrz4of8c-798z256m2kv",
        "x-device-id": "mjr5aama-apc6bvod2lk-6u99ixvuhau-n5pm88fow9h",
        "x-platform": "mobile_web",
        "x-retpath-y": "https://eda.yandex.kz/ru-kz/search",
        "x-taxi": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1 platform=eats_mobile_web",
        "x-ya-coordinates": f"latitude={lat},longitude={lon}",
        "x-ya-user-location": f"latitude={lat},longitude={lon}",
        "y-browser-experiments": "MTI3NDkwOCwwLC0x",
    }
    
    # Request body
    payload = {
        "text": search_text,
        "filters": [],
        "location": {
            "longitude": lon,
            "latitude": lat
        }
    }
    
    print(f"🔍 Запрос к API: {url}")
    print(f"📍 Координаты: {lat}, {lon}")
    print(f"🔎 Поисковый запрос: '{search_text}' (пусто = все рестораны)")
    
    try:
        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=30.0
        )
        
        print(f"📡 Статус ответа: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Успешный ответ, размер: {len(response.text)} bytes")
            return data
        else:
            print(f"❌ Ошибка: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка запроса: {e}")
        return None


def extract_restaurants_from_response(data, max_depth=15, current_depth=0):
    """Recursively extract restaurant data from API response"""
    restaurants = []
    
    if current_depth > max_depth:
        return restaurants
    
    if isinstance(data, dict):
        # Check if this looks like a restaurant object
        if looks_like_restaurant(data):
            restaurants.append(normalize_restaurant(data))
        
        # Recurse into dict values
        for value in data.values():
            restaurants.extend(extract_restaurants_from_response(value, max_depth, current_depth + 1))
    
    elif isinstance(data, list):
        for item in data:
            restaurants.extend(extract_restaurants_from_response(item, max_depth, current_depth + 1))
    
    return restaurants


def looks_like_restaurant(obj):
    """Check if dict looks like a restaurant object"""
    if not isinstance(obj, dict):
        return False
    
    # Must have name and some identifier
    has_name = any(k in obj for k in ['name', 'title', 'restaurant_name', 'place_name'])
    has_id = any(k in obj for k in ['id', 'slug', 'place_id', 'restaurant_id', 'placeSlug'])
    
    # Check for typical restaurant fields
    restaurant_fields = {'address', 'rating', 'cuisine', 'delivery', 'price', 'category', 'categories'}
    field_count = sum(1 for k in obj.keys() if any(rf in k.lower() for rf in restaurant_fields))
    
    return has_name and has_id and field_count >= 1


def normalize_restaurant(obj):
    """Extract standard fields from restaurant object"""
    
    # Try different field name variations
    name = (obj.get('name') or obj.get('title') or 
            obj.get('restaurant_name') or obj.get('place_name') or 'Unknown')
    
    slug = (obj.get('slug') or obj.get('placeSlug') or 
            obj.get('id') or obj.get('place_id') or obj.get('restaurant_id') or '')
    
    # Build URL from slug
    if slug:
        url = f"https://eda.yandex.kz/almaty/r/{slug}"
    else:
        url = ""
    
    # Extract other useful fields
    address = obj.get('address', {})
    if isinstance(address, dict):
        address = address.get('full', '') or address.get('short', '')
    
    rating = obj.get('rating', {})
    if isinstance(rating, dict):
        rating = rating.get('value', '')
    
    # Get cuisine types
    cuisines = []
    if 'categories' in obj:
        categories = obj['categories']
        if isinstance(categories, list):
            cuisines = [c.get('name', '') for c in categories if isinstance(c, dict) and c.get('name')]
    elif 'cuisine' in obj:
        cuisine = obj['cuisine']
        if isinstance(cuisine, list):
            cuisines = cuisine
        elif isinstance(cuisine, str):
            cuisines = [cuisine]
    
    return {
        'restaurant_id': '',  # Will be assigned later
        'slug': slug,
        'name': name,
        'url': url,
        'platform': 'yandex',
        'status': 'ready',
        'address': address,
        'rating': rating,
        'cuisines': ', '.join(cuisines) if cuisines else '',
        'raw_data': obj  # Keep for debugging
    }


def save_to_csv(restaurants, output_file):
    """Save restaurants to CSV"""
    
    if not restaurants:
        print("⚠️ Нет ресторанов для сохранения")
        return
    
    # Assign sequential IDs
    for i, r in enumerate(restaurants, 1):
        r['restaurant_id'] = i
    
    # Write CSV
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        # Standard fields for SQL import
        fieldnames = ['restaurant_id', 'slug', 'name', 'url', 'platform', 'status']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for r in restaurants:
            writer.writerow({k: r.get(k, '') for k in fieldnames})
    
    print(f"✅ Сохранено {len(restaurants)} ресторанов в {output_path}")
    
    # Also save detailed JSON for inspection
    json_path = output_path.with_suffix('.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    
    print(f"📄 Детальные данные в {json_path}")


def main():
    print("=" * 60)
    print("🍽️  YANDEX.EDA CATALOG API FETCH")
    print("=" * 60)
    
    # Almaty coordinates (center)
    almaty_lat = 43.2005098942723
    almaty_lon = 76.87013243611658
    
    # Search with multiple keywords to get broader coverage
    search_queries = [
        "",  # Empty search = nearby restaurants
        "кафе",  # cafe
        "ресторан",  # restaurant
        "пицца",  # pizza
        "суши",  # sushi
        "бургер",  # burger
        "шашлык",  # kebab
        "азиатская",  # asian
        "итальянская",  # italian
        "казахская",  # kazakh
        "fastfood",
        "coffee",
        "китайская",  # chinese
        "корейская",  # korean
        "японская",  # japanese
        "европейская",  # european
        "мясо",  # meat
        "десерт",  # dessert
        "завтрак",  # breakfast
        "обед",  # lunch
    ]
    
    all_restaurants = {}  # Use dict to avoid duplicates
    
    for i, query in enumerate(search_queries, 1):
        print(f"\n{'='*60}")
        print(f"🔍 Запрос {i}/{len(search_queries)}: '{query}'")
        print('='*60)
        
        data = fetch_yandex_restaurants(almaty_lat, almaty_lon, search_text=query)
        
        if not data:
            print(f"⚠️ Не удалось получить данные для '{query}'")
            continue
        
        # Extract restaurants from this search
        restaurants = extract_restaurants_from_response(data)
        
        # Add to global dict (deduplication by slug)
        for r in restaurants:
            slug = r['slug']
            if slug and slug not in all_restaurants:
                all_restaurants[slug] = r
        
        print(f"✅ Найдено {len(restaurants)} ресторанов (всего уникальных: {len(all_restaurants)})")
        
        # Small delay to avoid rate limiting
        if i < len(search_queries):
            time.sleep(1)
    
    # Convert to list
    restaurants = list(all_restaurants.values())
    
    print(f"\n{'='*60}")
    print(f"🎉 ИТОГО: {len(restaurants)} уникальных ресторанов")
    print('='*60)
    
    if restaurants:
        # Show sample
        print("\n📋 Примеры (первые 10):")
        for r in restaurants[:10]:
            print(f"  - {r['name']}")
            print(f"    Slug: {r['slug']}")
            print(f"    URL: {r['url']}")
            if r.get('cuisines'):
                print(f"    Кухня: {r['cuisines']}")
            print()
        
        # Save to CSV
        output_file = "exports/yandex_eda_all_restaurants.csv"
        save_to_csv(restaurants, output_file)
        
        # Save raw data for last search (for debugging)
        raw_path = Path("exports/yandex_api_response_raw.json")
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        with open(raw_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 Последний ответ API в {raw_path}")
    else:
        print("⚠️ Не найдено ресторанов")
        print("💡 Проверьте структуру JSON")


if __name__ == "__main__":
    main()
