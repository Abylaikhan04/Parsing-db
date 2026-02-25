#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch menus for all Yandex.Eda restaurants and generate MySQL inserts.
Uses API instead of web scraping - much faster and more reliable!
"""
import httpx
import json
import csv
import sys
import time
from pathlib import Path
from datetime import datetime

# Fix console encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


def fetch_menu_api(slug, lat=43.2005098942723, lon=76.87013243611658):
    """Fetch menu using Yandex.Eda API"""
    
    url = f"https://eda.yandex.kz/api/v2/menu/retrieve/{slug}"
    
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "ru",
        "user-agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1",
        "x-app-version": "18.8.9",
        "x-client-session": "mjy9952n-2ja1kzboaxo-senlrz4of8c-798z256m2kv",
        "x-device-id": "mjr5aama-apc6bvod2lk-6u99ixvuhau-n5pm88fow9h",
        "x-platform": "mobile_web",
        "x-ya-coordinates": f"latitude={lat},longitude={lon}",
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=30.0)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"    ❌ Ошибка: {e}")
    
    return None


def extract_menu_items(menu_data):
    """Extract dishes from API response"""
    items = []
    
    if not menu_data or 'payload' not in menu_data:
        return items
    
    payload = menu_data['payload']
    categories = payload.get('categories', [])
    
    for category in categories:
        category_name = category.get('name', '')
        category_items = category.get('items', [])
        
        for item in category_items:
            # Skip if not available
            if not item.get('available', True):
                continue
            
            # Extract dish data
            dish_id = item.get('id')
            name = item.get('name', '').strip()
            description = item.get('description', '')
            price = item.get('price', 0)
            
            # Get image URL
            picture = item.get('picture', {})
            if isinstance(picture, dict):
                image_url = picture.get('url', '')
                if image_url:
                    # Convert to full URL
                    if not image_url.startswith('http'):
                        image_url = f"https://eda.yandex{image_url}"
            else:
                image_url = ''
            
            # Skip invalid items
            if not name or price < 100 or price > 50000:
                continue
            
            # Filter junk items
            if is_junk_item(name):
                continue
            
            items.append({
                'id': dish_id,
                'name': name,
                'description': description,
                'category': category_name,
                'price': price,
                'image_url': image_url
            })
    
    return items


def is_junk_item(name):
    """Check if item name looks like junk/UI element"""
    name_lower = name.lower()
    
    # Junk patterns
    junk_patterns = [
        'показать все', 'скрыть', 'показать ещё', 'свернуть',
        'добавить', 'заказать', 'выбрать', 'подробнее',
        'закрыть', 'назад', 'далее', 'continue', 'next',
        'previous', 'back', 'close', 'hide', 'show',
    ]
    
    return any(pattern in name_lower for pattern in junk_patterns)


def sql_escape(s):
    """Escape string for MySQL"""
    if s is None:
        return 'NULL'
    s = str(s).replace("'", "''").replace('\\', '\\\\')
    return f"'{s}'"


def generate_sql(restaurants_with_menus, output_file):
    """Generate MySQL INSERT statements"""
    
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Collect all unique dishes
    all_dishes = {}  # dish_name -> dish_data
    restaurant_dishes = []  # (restaurant_id, dish_name)
    
    for r in restaurants_with_menus:
        restaurant_id = r['restaurant_id']
        for item in r['items']:
            dish_name = item['name']
            
            # Add to global dishes dict
            if dish_name not in all_dishes:
                all_dishes[dish_name] = item
            
            # Add to restaurant_dishes mapping
            restaurant_dishes.append((restaurant_id, dish_name))
    
    print(f"\n📊 Статистика:")
    print(f"  Рестораны с меню: {len(restaurants_with_menus)}")
    print(f"  Уникальные блюда: {len(all_dishes)}")
    print(f"  Связи ресторан-блюдо: {len(restaurant_dishes)}")
    
    # Generate SQL
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("-- Yandex.Eda menu import\n")
        f.write(f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Restaurants: {len(restaurants_with_menus)}\n")
        f.write(f"-- Dishes: {len(all_dishes)}\n\n")
        
        # Insert dishes
        f.write("-- Insert dishes\n")
        f.write("INSERT INTO dishes (name, category, cuisines, price, ingredients, image_url, created_at)\n")
        f.write("VALUES\n")
        
        dish_values = []
        for dish_name, item in all_dishes.items():
            values = (
                sql_escape(item['name']),
                sql_escape(item.get('category', '')),
                sql_escape(''),  # cuisines - empty for now
                item.get('price', 0),
                sql_escape(item.get('description', '')),
                sql_escape(item.get('image_url', '')),
                'NOW()'
            )
            dish_values.append(f"  ({', '.join(str(v) for v in values)})")
        
        f.write(',\n'.join(dish_values))
        f.write("\nON DUPLICATE KEY UPDATE\n")
        f.write("  category = VALUES(category),\n")
        f.write("  price = VALUES(price),\n")
        f.write("  ingredients = VALUES(ingredients),\n")
        f.write("  image_url = VALUES(image_url);\n\n")
        
        # Insert restaurant_dishes
        f.write("-- Insert restaurant_dishes mappings\n")
        f.write("INSERT INTO restaurant_dishes (restaurant_id, dish_id)\n")
        f.write("SELECT r_id, d_id FROM (\n")
        
        mapping_values = []
        for restaurant_id, dish_name in restaurant_dishes:
            mapping_values.append(
                f"  SELECT {restaurant_id} AS r_id, (SELECT id FROM dishes WHERE name = {sql_escape(dish_name)} LIMIT 1) AS d_id"
            )
        
        f.write("\n  UNION ALL\n".join(mapping_values))
        f.write("\n) AS temp\n")
        f.write("ON DUPLICATE KEY UPDATE restaurant_id = VALUES(restaurant_id);\n\n")
        
        # Update restaurants status
        f.write("-- Update restaurant status\n")
        restaurant_ids = [str(r['restaurant_id']) for r in restaurants_with_menus]
        f.write(f"UPDATE restaurants SET has_menu = TRUE WHERE id IN ({', '.join(restaurant_ids)});\n")
    
    print(f"\n✅ SQL сохранен в {output_path}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Fetch Yandex.Eda menus via API')
    parser.add_argument('--csv', required=True, help='CSV with restaurants')
    parser.add_argument('--out', required=True, help='Output SQL file')
    parser.add_argument('--max-restaurants', type=int, help='Limit number of restaurants')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests (seconds)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🍽️  YANDEX.EDA MENU FETCH (API)")
    print("=" * 60)
    
    # Load restaurants
    csv_path = Path(args.csv)
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        restaurants = list(reader)
    
    if args.max_restaurants:
        restaurants = restaurants[:args.max_restaurants]
    
    print(f"\n📋 Загружено {len(restaurants)} ресторанов")
    
    # Fetch menus
    restaurants_with_menus = []
    total_items = 0
    
    for i, r in enumerate(restaurants, 1):
        restaurant_id = r['restaurant_id']
        slug = r['slug']
        name = r['name']
        
        print(f"\n[{i}/{len(restaurants)}] {name}")
        print(f"  Slug: {slug}")
        
        # Fetch menu
        menu_data = fetch_menu_api(slug)
        
        if not menu_data:
            print(f"  ⚠️ Меню не найдено")
            continue
        
        # Extract items
        items = extract_menu_items(menu_data)
        
        if items:
            print(f"  ✅ Найдено {len(items)} блюд")
            restaurants_with_menus.append({
                'restaurant_id': restaurant_id,
                'slug': slug,
                'name': name,
                'items': items
            })
            total_items += len(items)
        else:
            print(f"  ⚠️ Меню пустое")
        
        # Delay
        if i < len(restaurants):
            time.sleep(args.delay)
    
    print(f"\n{'='*60}")
    print(f"🎉 Обработано: {len(restaurants_with_menus)}/{len(restaurants)} ресторанов")
    print(f"📊 Всего блюд: {total_items}")
    print('='*60)
    
    if restaurants_with_menus:
        generate_sql(restaurants_with_menus, args.out)
    else:
        print("⚠️ Не найдено ресторанов с меню")


if __name__ == "__main__":
    main()
