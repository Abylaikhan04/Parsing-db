#!/usr/bin/env python3
"""
Генерация SQL файлов для полного импорта Шымкента
Объединяет данные Selenium + Preview меню
"""

import json
import re
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent.parent
CATALOG_FILE = BASE_DIR / "exports" / "shymkent_wolt_catalog.json"
MERGED_FILE = BASE_DIR / "exports" / "shymkent_wolt_2gis_merged.json"
SELENIUM_FILE = BASE_DIR / "exports" / "shymkent_wolt_menus_selenium.json"

def normalize_dish_name(name):
    """Нормализация имени блюда для дедупликации"""
    return re.sub(r'\s+', ' ', name.lower().strip())

def escape_sql(text):
    """Экранирование для SQL"""
    if not text:
        return ''
    return text.replace("'", "''").replace('\\', '\\\\')

def parse_price(price_str):
    """Парсинг цены из строки"""
    if not price_str:
        return None
    # Удаляем всё кроме цифр
    price_clean = re.sub(r'[^\d]', '', str(price_str))
    if not price_clean:
        return None
    try:
        return float(price_clean)
    except:
        return None

def main():
    print("=" * 80)
    print("ГЕНЕРАЦИЯ ПОЛНОГО SQL ДЛЯ ШЫМКЕНТА")
    print("=" * 80)
    print()
    
    # Загружаем данные
    print("[1] Загружаю данные...")
    
    with open(CATALOG_FILE, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    with open(MERGED_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    with open(SELENIUM_FILE, 'r', encoding='utf-8') as f:
        selenium_data = json.load(f)
    
    print(f"  Каталог: {len(catalog)} ресторанов")
    print(f"  Merged: {len(restaurants)} ресторанов")
    print(f"  Selenium: {len(selenium_data)} ресторанов с меню")
    print()
    
    # Создаем маппинг slug -> restaurant_id
    print("[2] Создаю маппинг ресторанов...")
    slug_to_id = {}
    for idx, rest in enumerate(restaurants, 1):
        slug = rest.get('wolt_slug')
        if slug:
            slug_to_id[slug] = idx
    print(f"  Создано {len(slug_to_id)} маппингов")
    print()
    
    # Собираем все блюда
    print("[3] Обрабатываю блюда...")
    all_dishes = {}  # normalized_name -> dish_info
    restaurant_dishes = []  # (restaurant_id, dish_id, price)
    
    # Selenium данные
    selenium_count = 0
    for rest_data in selenium_data:
        slug = rest_data.get('slug')
        restaurant_id = slug_to_id.get(slug)
        
        if not restaurant_id:
            continue
        
        for item in rest_data.get('menu_items', []):
            name = item.get('name', '').strip()
            if not name:
                continue
            
            normalized = normalize_dish_name(name)
            price = parse_price(item.get('price'))
            description = item.get('description', '').strip()
            image_url = item.get('image_url', '').strip()
            
            # Добавляем блюдо если новое
            if normalized not in all_dishes:
                dish_id = len(all_dishes) + 1
                all_dishes[normalized] = {
                    'id': dish_id,
                    'name': name,
                    'description': description,
                    'image_url': image_url,
                    'category': ''
                }
            else:
                dish_id = all_dishes[normalized]['id']
            
            # Добавляем связь
            if price:
                restaurant_dishes.append({
                    'restaurant_id': restaurant_id,
                    'dish_id': dish_id,
                    'price': price
                })
                selenium_count += 1
    
    print(f"  Selenium: {selenium_count} позиций меню")
    
    # Preview данные (из каталога)
    preview_count = 0
    for rest_cat in catalog:
        slug = rest_cat.get('slug')
        restaurant_id = slug_to_id.get(slug)
        
        if not restaurant_id:
            continue
        
        preview_items = rest_cat.get('venue_preview_items', [])
        for item in preview_items:
            name = item.get('name', '').strip()
            if not name:
                continue
            
            normalized = normalize_dish_name(name)
            price_cents = item.get('price', 0)
            price = price_cents / 100 if price_cents else None
            image_data = item.get('image', {})
            image_url = image_data.get('url', '') if isinstance(image_data, dict) else ''
            
            # Добавляем блюдо если новое
            if normalized not in all_dishes:
                dish_id = len(all_dishes) + 1
                all_dishes[normalized] = {
                    'id': dish_id,
                    'name': name,
                    'description': '',
                    'image_url': image_url,
                    'category': ''
                }
            else:
                dish_id = all_dishes[normalized]['id']
            
            # Добавляем связь
            if price and dish_id:
                restaurant_dishes.append({
                    'restaurant_id': restaurant_id,
                    'dish_id': dish_id,
                    'price': price
                })
                preview_count += 1
    
    print(f"  Preview: {preview_count} позиций меню")
    print(f"  Уникальных блюд: {len(all_dishes)}")
    print(f"  Всего позиций: {len(restaurant_dishes)}")
    print()
    
    # Генерируем SQL для блюд
    print("[4] Генерирую SQL для блюд...")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = BASE_DIR / "exports" / f"shymkent_full_import_{timestamp}"
    output_dir.mkdir(exist_ok=True)
    
    dishes_sql = output_dir / "02_dishes_shymkent.sql"
    
    with open(dishes_sql, 'w', encoding='utf-8') as f:
        f.write("-- БЛЮДА ШЫМКЕНТ\n")
        f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Всего блюд: {len(all_dishes)}\n\n")
        
        for dish_info in sorted(all_dishes.values(), key=lambda x: x['id']):
            name = escape_sql(dish_info['name'])
            description = escape_sql(dish_info['description'][:500]) if dish_info['description'] else ''
            image_url = escape_sql(dish_info['image_url'][:500]) if dish_info['image_url'] else ''
            
            sql = f"INSERT INTO dishes (name, description, category, image_url, created_at, updated_at) VALUES "
            sql += f"('{name}', '{description}', '', '{image_url}', NOW(), NOW());\n"
            f.write(sql)
    
    print(f"  ✓ {dishes_sql.name}")
    print(f"  Размер: {dishes_sql.stat().st_size / 1024:.1f} KB")
    print()
    
    # Генерируем SQL для связей
    print("[5] Генерирую SQL для связей...")
    
    restaurant_dishes_sql = output_dir / "03_restaurant_dishes_shymkent.sql"
    
    with open(restaurant_dishes_sql, 'w', encoding='utf-8') as f:
        f.write("-- СВЯЗИ РЕСТОРАНЫ-БЛЮДА ШЫМКЕНТ\n")
        f.write(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Всего связей: {len(restaurant_dishes)}\n\n")
        
        for link in restaurant_dishes:
            rest_id = link['restaurant_id']
            dish_id = link['dish_id']
            price = link['price']
            
            sql = f"INSERT INTO restaurant_dishes (restaurant_id, dish_id, price, is_available, created_at, updated_at) VALUES "
            sql += f"({rest_id}, {dish_id}, {price:.2f}, 1, NOW(), NOW());\n"
            f.write(sql)
    
    print(f"  ✓ {restaurant_dishes_sql.name}")
    print(f"  Размер: {restaurant_dishes_sql.stat().st_size / 1024:.1f} KB")
    print()
    
    # Копируем файл ресторанов
    print("[6] Копирую SQL ресторанов...")
    import shutil
    
    old_rest_sql = BASE_DIR / "exports" / "shymkent_import_20260106_184552" / "01_restaurants_shymkent.sql"
    new_rest_sql = output_dir / "01_restaurants_shymkent.sql"
    
    if old_rest_sql.exists():
        shutil.copy(old_rest_sql, new_rest_sql)
        print(f"  ✓ {new_rest_sql.name}")
        print(f"  Размер: {new_rest_sql.stat().st_size / 1024:.1f} KB")
    else:
        print(f"  ⚠ Файл ресторанов не найден: {old_rest_sql}")
    print()
    
    # Статистика
    print("=" * 80)
    print("ИТОГИ")
    print("=" * 80)
    print(f"Ресторанов: {len(restaurants)}")
    print(f"Уникальных блюд: {len(all_dishes)}")
    print(f"Позиций меню: {len(restaurant_dishes)}")
    print(f"  - Из Selenium: {selenium_count}")
    print(f"  - Из Preview: {preview_count}")
    print()
    print(f"Директория: {output_dir.relative_to(BASE_DIR)}")
    print()
    print("ПОРЯДОК ИМПОРТА:")
    print("1. 01_restaurants_shymkent.sql  (335 ресторанов)")
    print("2. 02_dishes_shymkent.sql        (уникальные блюда)")
    print("3. 03_restaurant_dishes_shymkent.sql (связи с ценами)")
    print("=" * 80)

if __name__ == "__main__":
    main()
