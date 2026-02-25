#!/usr/bin/env python3
"""
Генератор тестового набора SQL (5 ресторанов Шымкента)
"""

import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent.parent
EXPORTS_DIR = BASE_DIR / "exports"
SELENIUM_FILE = EXPORTS_DIR / "shymkent_wolt_menus_selenium.json"
MERGED_FILE = EXPORTS_DIR / "shymkent_wolt_2gis_merged.json"

# Выбираем 5 ресторанов для теста
TEST_SLUGS = [
    'coffee-boom-zheltoksan',      # Coffee BOOM Желтоксан (большое меню)
    'burger-king-hyper-house',     # Burger King
    'kfc-lemon',                   # KFC
    'shef-doner-baytursynova',     # Шеф Донер
    'teadot-ilyaeva'               # TEADOT (напитки)
]

# Стартовые ID (после существующих данных)
START_RESTAURANT_ID = 475  # После Алматы (был 51)
START_DISH_ID = 14643      # После существующих блюд (было 1)


def escape_sql(text):
    if text is None:
        return ""
    return str(text).replace("'", "''").replace("\\", "\\\\")


def normalize_dish_name(name):
    if not name:
        return ""
    return name.lower().strip()


def parse_price(price_str):
    if not price_str:
        return None
    import re
    from decimal import Decimal
    price_clean = re.sub(r'[^\d]', '', str(price_str))
    if not price_clean:
        return None
    price_num = int(price_clean)
    if price_num > 0 and price_num < 100:
        price_num *= 100
    return Decimal(str(price_num))


# Загружаем данные
print("📖 Загружаю данные...")
with open(SELENIUM_FILE, 'r', encoding='utf-8') as f:
    selenium_data = json.load(f)

with open(MERGED_FILE, 'r', encoding='utf-8') as f:
    merged_data = json.load(f)

# Индексируем Selenium по slug
selenium_index_full = {r.get('slug'): r for r in selenium_data}

# Ищем 5 ресторанов с большими меню
test_restaurants = []
test_selenium = []

for restaurant in merged_data:
    slug = restaurant.get('wolt_slug')
    if slug in selenium_index_full:
        menu_count = len(selenium_index_full[slug].get('menu_items', []))
        if menu_count > 30:  # Только с большими меню
            test_restaurants.append(restaurant)
            test_selenium.append(selenium_index_full[slug])
            
            if len(test_restaurants) >= 5:
                break

print(f"   ✓ Тестовых ресторанов: {len(test_restaurants)}")
print(f"   ✓ С меню из Selenium: {len(test_selenium)}")
print(f"\n📝 Выбранные рестораны:")
for i, r in enumerate(test_restaurants, 1):
    slug = r.get('wolt_slug')
    menu_count = len(selenium_index_full.get(slug, {}).get('menu_items', []))
    print(f"   {i}. {r.get('name')} ({menu_count} блюд)")

# Создаём директорию
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
export_dir = EXPORTS_DIR / f"shymkent_test_5_restaurants_{timestamp}"
export_dir.mkdir(parents=True, exist_ok=True)

print(f"\n📁 Директория: {export_dir.relative_to(BASE_DIR)}\n")

# Индексируем
merged_index = {r.get('wolt_slug'): r for r in test_restaurants}
selenium_index = {r.get('slug'): r for r in test_selenium}

# ============================================
# 1. РЕСТОРАНЫ
# ============================================
print("🏪 Генерирую рестораны...")
restaurants_file = export_dir / "01_restaurants_test.sql"

restaurant_map = {}  # slug -> restaurant_id
restaurant_id = START_RESTAURANT_ID

with open(restaurants_file, 'w', encoding='utf-8') as f:
    f.write(f"-- ТЕСТОВЫЕ РЕСТОРАНЫ ШЫМКЕНТ (5 шт.)\n")
    f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    
    for restaurant in test_restaurants:
        name = escape_sql(restaurant.get('name', ''))
        address = escape_sql(restaurant.get('address', ''))
        phone_raw = restaurant.get('phone', '')
        rating_raw = restaurant.get('rating')
        lat_raw = restaurant.get('latitude')
        lon_raw = restaurant.get('longitude')
        two_gis_id_raw = restaurant.get('two_gis_id', '')
        wolt_slug = restaurant.get('wolt_slug', '')
        
        # Извлекаем рейтинг
        if isinstance(rating_raw, dict):
            rating_value = rating_raw.get('score')
        else:
            rating_value = rating_raw
        
        # Форматируем
        phone_sql = f"'{escape_sql(phone_raw)}'" if phone_raw else 'NULL'
        rating_sql = f"{rating_value}" if rating_value else 'NULL'
        lat_sql = f"{lat_raw}" if lat_raw else 'NULL'
        lon_sql = f"{lon_raw}" if lon_raw else 'NULL'
        two_gis_sql = f"'{escape_sql(two_gis_id_raw)}'" if two_gis_id_raw else 'NULL'
        
        sql = f"INSERT INTO restaurants (id, name, address, city, phone, rating, latitude, longitude, two_gis_id, created_at) VALUES "
        sql += f"({restaurant_id}, '{name}', '{address}', 'Shymkent', {phone_sql}, {rating_sql}, {lat_sql}, {lon_sql}, {two_gis_sql}, NOW());\n"
        
        f.write(sql)
        
        restaurant_map[wolt_slug] = restaurant_id
        restaurant_id += 1

print(f"   ✓ Сгенерировано {len(test_restaurants)} ресторанов")

# ============================================
# 2. БЛЮДА
# ============================================
print("\n📋 Генерирую блюда...")

dish_map = {}
next_dish_id = START_DISH_ID  # Начинаем с 14643
all_menu_items = []

for rest_data in test_selenium:
    slug = rest_data.get('slug', '')
    if slug not in restaurant_map:
        continue
    
    restaurant_id = restaurant_map[slug]
    menu_items = rest_data.get('menu_items', [])
    
    for item in menu_items:
        dish_name = item.get('name', '').strip()
        if not dish_name:
            continue
        
        normalized_name = normalize_dish_name(dish_name)
        
        if normalized_name not in dish_map:
            dish_map[normalized_name] = {
                'id': next_dish_id,
                'name': dish_name,
                'description': item.get('description', ''),
                'image_url': item.get('image_url', ''),
                'price': parse_price(item.get('price'))
            }
            next_dish_id += 1
        
        all_menu_items.append({
            'restaurant_id': restaurant_id,
            'dish_id': dish_map[normalized_name]['id']
        })

print(f"   ✓ Уникальных блюд: {len(dish_map)}")
print(f"   ✓ Позиций меню: {len(all_menu_items)}")

# Пишем блюда
dishes_file = export_dir / "02_dishes_test.sql"
with open(dishes_file, 'w', encoding='utf-8') as f:
    f.write(f"-- ТЕСТОВЫЕ БЛЮДА\n")
    f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write(f"-- Всего блюд: {len(dish_map)}\n\n")
    
    for dish_data in dish_map.values():
        name = escape_sql(dish_data['name'])
        description = escape_sql(dish_data['description'])
        image_url = escape_sql(dish_data['image_url'])
        price = dish_data['price'] if dish_data['price'] else 'NULL'
        
        sql = f"INSERT INTO dishes (id, city, name, description, image_url, price, created_at) VALUES "
        sql += f"({dish_data['id']}, 'Shymkent', '{name}', '{description}', '{image_url}', {price}, NOW());\n"
        
        f.write(sql)

# ============================================
# 3. СВЯЗИ
# ============================================
print("\n🔗 Генерирую связи...")
rd_file = export_dir / "03_restaurant_dishes_test.sql"

with open(rd_file, 'w', encoding='utf-8') as f:
    f.write(f"-- ТЕСТОВЫЕ СВЯЗИ РЕСТОРАНЫ-БЛЮДА\n")
    f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write(f"-- Всего связей: {len(all_menu_items)}\n\n")
    
    rd_id = 1
    for item in all_menu_items:
        sql = f"INSERT INTO restaurant_dishes (id, restaurant_id, city, dish_id) VALUES "
        sql += f"({rd_id}, {item['restaurant_id']}, 'Shymkent', {item['dish_id']});\n"
        f.write(sql)
        rd_id += 1

print(f"   ✓ Сгенерировано {len(all_menu_items)} связей")

# ============================================
# СТАТИСТИКА
# ============================================
print(f"\n{'='*60}")
print("✅ ТЕСТОВЫЙ НАБОР ГОТОВ")
print(f"{'='*60}")
print(f"Ресторанов: {len(test_restaurants)}")
print(f"Блюд: {len(dish_map)}")
print(f"Позиций меню: {len(all_menu_items)}")
print(f"\nДиректория: {export_dir.relative_to(BASE_DIR)}")
print(f"\n{'='*60}")
print("СПИСОК РЕСТОРАНОВ:")
print(f"{'='*60}")
for i, rest in enumerate(test_restaurants, 1):
    slug = rest.get('wolt_slug', '')
    rest_id = restaurant_map.get(slug, '?')
    menu_count = len([m for m in all_menu_items if m['restaurant_id'] == rest_id])
    print(f"{i}. {rest.get('name')} (ID {rest_id}, {menu_count} блюд)")

print(f"\n{'='*60}")
print("ПОРЯДОК ИМПОРТА:")
print(f"{'='*60}")
print("1. 01_restaurants_test.sql")
print("2. 02_dishes_test.sql")
print("3. 03_restaurant_dishes_test.sql")
print(f"{'='*60}\n")

# Размеры файлов
for sql_file in export_dir.glob("*.sql"):
    size_kb = sql_file.stat().st_size / 1024
    print(f"📄 {sql_file.name:<35} {size_kb:>8.1f} KB")
