#!/usr/bin/env python3
"""
Генератор SQL для импорта ресторанов Шымкента (версия 2)
Совместимость с существующей структурой БД:
- dishes имеет price
- restaurant_dishes БЕЗ price (только связи)
"""

import json
import re
from datetime import datetime
from pathlib import Path
from decimal import Decimal

# Константы
BASE_DIR = Path(__file__).parent.parent
EXPORTS_DIR = BASE_DIR / "exports"
SELENIUM_FILE = EXPORTS_DIR / "shymkent_wolt_menus_selenium.json"
MERGED_FILE = EXPORTS_DIR / "shymkent_with_restaurant_photos.json"  # С координатами и фото

# Стартовый ID для ресторанов (после Алматы)
START_RESTAURANT_ID = 475
START_DISH_ID = 14643
START_RESTAURANT_DISHES_ID = 1  # Свой счётчик для связей


def escape_sql(text):
    """Экранирование для SQL"""
    if text is None:
        return ""
    return str(text).replace("'", "''").replace("\\", "\\\\")


def normalize_dish_name(name):
    """Нормализация названия блюда для дедупликации"""
    if not name:
        return ""
    return name.lower().strip()


def parse_price(price_str):
    """Извлечение цены из строки"""
    if not price_str:
        return None
    
    # Если уже число
    if isinstance(price_str, (int, float, Decimal)):
        return Decimal(str(price_str))
    
    # Удаляем все кроме цифр
    price_clean = re.sub(r'[^\d]', '', str(price_str))
    if not price_clean:
        return None
    
    # Конвертируем в тенге
    price_num = int(price_clean)
    # Если цена < 100, вероятно это формат с делением на 100
    if price_num > 0 and price_num < 100:
        price_num *= 100
    
    return Decimal(str(price_num))


def load_selenium_data():
    """Загрузка данных Selenium"""
    print(f"📖 Читаю {SELENIUM_FILE}")
    with open(SELENIUM_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"   ✓ Загружено {len(data)} ресторанов из Selenium")
    return data


def load_merged_data():
    """Загрузка merged данных (с координатами)"""
    print(f"📖 Читаю {MERGED_FILE}")
    with open(MERGED_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"   ✓ Загружено {len(data)} ресторанов из merged")
    return data


def generate_sql_files():
    """Генерация SQL файлов"""
    
    # Создаём директорию для экспорта
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_dir = EXPORTS_DIR / f"shymkent_full_import_v2_{timestamp}"
    export_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n📁 Директория: {export_dir.relative_to(BASE_DIR)}\n")
    
    # Загружаем данные
    selenium_data = load_selenium_data()
    merged_data = load_merged_data()
    
    # Индексируем merged по wolt_slug
    merged_index = {r.get('wolt_slug', ''): r for r in merged_data}
    
    # Словарь для дедупликации блюд
    # Ключ: normalize_dish_name, Значение: dish_id
    dish_map = {}
    next_dish_id = START_DISH_ID  # Начинаем с 14643
    
    # Счётчики
    total_restaurants = 0
    total_menu_positions = 0
    selenium_positions = 0
    
    # ============================================
    # 1. ФАЙЛ: Рестораны
    # ============================================
    print("🏪 Генерирую рестораны...")
    restaurants_file = export_dir / "01_restaurants_shymkent.sql"
    
    with open(restaurants_file, 'w', encoding='utf-8') as f:
        f.write(f"-- РЕСТОРАНЫ ШЫМКЕНТ\n")
        f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Всего ресторанов: {len(merged_data)}\n\n")
        
        restaurant_id = START_RESTAURANT_ID
        
        for restaurant in merged_data:
            name = escape_sql(restaurant.get('name', ''))
            address = escape_sql(restaurant.get('address', ''))
            phone_raw = restaurant.get('phone', '')
            rating_raw = restaurant.get('rating')
            lat_raw = restaurant.get('latitude')
            lon_raw = restaurant.get('longitude')
            two_gis_id_raw = restaurant.get('two_gis_id', '')
            restaurant_image_raw = restaurant.get('restaurant_image_url', '')
            
            # Извлекаем реальный рейтинг из словаря
            if isinstance(rating_raw, dict):
                rating_value = rating_raw.get('score')
            else:
                rating_value = rating_raw
            
            # Форматируем значения для SQL
            phone_sql = f"'{escape_sql(phone_raw)}'" if phone_raw else 'NULL'
            rating_sql = f"{rating_value}" if rating_value else 'NULL'
            lat_sql = f"{lat_raw}" if lat_raw else 'NULL'
            lon_sql = f"{lon_raw}" if lon_raw else 'NULL'
            two_gis_sql = f"'{escape_sql(two_gis_id_raw)}'" if two_gis_id_raw else 'NULL'
            restaurant_image_sql = f"'{escape_sql(restaurant_image_raw)}'" if restaurant_image_raw else 'NULL'
            
            # Базовая строка INSERT
            sql = f"INSERT INTO restaurants (id, name, address, city, phone, rating, latitude, longitude, two_gis_id, restaurant_image_url, created_at) VALUES "
            sql += f"({restaurant_id}, '{name}', '{address}', 'Shymkent', {phone_sql}, {rating_sql}, {lat_sql}, {lon_sql}, {two_gis_sql}, {restaurant_image_sql}, NOW());\n"
            
            f.write(sql)
            
            # Сохраняем ID ресторана по wolt_slug для связи
            wolt_slug = restaurant.get('wolt_slug', '')
            if wolt_slug:
                merged_index[wolt_slug]['db_id'] = restaurant_id
            
            restaurant_id += 1
            total_restaurants += 1
    
    print(f"   ✓ Сгенерировано {total_restaurants} ресторанов")
    
    # ============================================
    # 2. ОБРАБОТКА МЕНЮ ИЗ SELENIUM
    # ============================================
    print("\n🍽️  Обрабатываю меню из Selenium...")
    
    # Список для хранения menu_items с привязкой к restaurant_id
    all_menu_items = []
    
    for rest_data in selenium_data:
        slug = rest_data.get('slug', '')
        
        # Находим restaurant_id по wolt_slug
        merged_rest = merged_index.get(slug)
        if not merged_rest or 'db_id' not in merged_rest:
            print(f"   ⚠️  Пропускаю {slug} (нет в merged)")
            continue
        
        restaurant_id = merged_rest['db_id']
        menu_items = rest_data.get('menu_items', [])
        
        for item in menu_items:
            dish_name = item.get('name', '').strip()
            if not dish_name:
                continue
            
            # Нормализуем название для дедупликации
            normalized_name = normalize_dish_name(dish_name)
            
            # Проверяем, есть ли уже такое блюдо
            if normalized_name not in dish_map:
                dish_map[normalized_name] = {
                    'id': next_dish_id,
                    'name': dish_name,  # Оригинальное название
                    'description': item.get('description', ''),
                    'image_url': item.get('image_url', ''),
                    'price': parse_price(item.get('price'))
                }
                next_dish_id += 1
            
            # Добавляем связь restaurant-dish
            all_menu_items.append({
                'restaurant_id': restaurant_id,
                'dish_id': dish_map[normalized_name]['id']
            })
            
            selenium_positions += 1
    
    total_menu_positions = selenium_positions
    unique_dishes = len(dish_map)
    
    print(f"   ✓ Обработано {selenium_positions} позиций меню")
    print(f"   ✓ Уникальных блюд: {unique_dishes}")
    
    # ============================================
    # 3. ФАЙЛ: Блюда
    # ============================================
    print("\n📋 Генерирую блюда...")
    dishes_file = export_dir / "02_dishes_shymkent.sql"
    
    with open(dishes_file, 'w', encoding='utf-8') as f:
        f.write(f"-- БЛЮДА ШЫМКЕНТ\n")
        f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Всего блюд: {unique_dishes}\n\n")
        
        for dish_data in dish_map.values():
            name = escape_sql(dish_data['name'])
            description = escape_sql(dish_data['description'])
            image_url = escape_sql(dish_data['image_url'])
            price = dish_data['price'] if dish_data['price'] else 'NULL'
            
            sql = f"INSERT INTO dishes (id, city, name, description, image_url, price, created_at) VALUES "
            sql += f"({dish_data['id']}, 'Shymkent', '{name}', '{description}', '{image_url}', {price}, NOW());\n"
            
            f.write(sql)
    
    print(f"   ✓ Сгенерировано {unique_dishes} блюд")
    
    # ============================================
    # 4. ФАЙЛ: Связи restaurant_dishes
    # ============================================
    print("\n🔗 Генерирую связи ресторанов и блюд...")
    rd_file = export_dir / "03_restaurant_dishes_shymkent.sql"
    
    with open(rd_file, 'w', encoding='utf-8') as f:
        f.write(f"-- СВЯЗИ РЕСТОРАНЫ-БЛЮДА ШЫМКЕНТ\n")
        f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Всего связей: {len(all_menu_items)}\n\n")
        
        rd_id = START_RESTAURANT_DISHES_ID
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
    print("✅ SQL ФАЙЛЫ СГЕНЕРИРОВАНЫ")
    print(f"{'='*60}")
    print(f"Ресторанов: {total_restaurants}")
    print(f"Уникальных блюд: {unique_dishes}")
    print(f"Позиций меню: {total_menu_positions}")
    print(f"  - Из Selenium: {selenium_positions}")
    print(f"\nДиректория: {export_dir.relative_to(BASE_DIR)}")
    print(f"\n{'='*60}")
    print("ПОРЯДОК ИМПОРТА:")
    print(f"{'='*60}")
    print("1. 01_restaurants_shymkent.sql  (335 ресторанов)")
    print("2. 02_dishes_shymkent.sql        (уникальные блюда)")
    print("3. 03_restaurant_dishes_shymkent.sql (связи)")
    print(f"{'='*60}\n")
    
    # Размеры файлов
    for sql_file in export_dir.glob("*.sql"):
        size_kb = sql_file.stat().st_size / 1024
        print(f"📄 {sql_file.name:<40} {size_kb:>8.1f} KB")


if __name__ == "__main__":
    try:
        generate_sql_files()
    except FileNotFoundError as e:
        print(f"\n❌ ОШИБКА: Файл не найден")
        print(f"   {e}")
        print(f"\nПровMERGEDчто существуют:")
        print(f"   - {SELENIUM_FILE}")
        print(f"   - {CATALOG_FILE}")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
