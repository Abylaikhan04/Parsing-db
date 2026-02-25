#!/usr/bin/env python3
"""
Извлекает меню из preview блюд Wolt каталога
Генерирует SQL для dishes и restaurant_dishes
"""

import json
import re
from pathlib import Path
from datetime import datetime

def escape_sql(text):
    """Экранирует строку для SQL"""
    if text is None:
        return "NULL"
    text = str(text)
    text = text.replace("\\", "\\\\")
    text = text.replace("'", "\\'")
    text = text.replace('"', '\\"')
    text = text.replace("\n", "\\n")
    text = text.replace("\r", "\\r")
    text = text.replace("\t", "\\t")
    return f"'{text}'"

def normalize_dish_name(name):
    """Нормализует название блюда для поиска дубликатов"""
    name = name.lower().strip()
    name = re.sub(r'\s+', ' ', name)
    return name

def main():
    """Основная функция"""
    
    # Загружаем каталог и объединённые данные
    catalog_file = Path("restor-one/exports/shymkent_wolt_catalog.json")
    merged_file = Path("restor-one/exports/shymkent_wolt_2gis_merged.json")
    
    if not catalog_file.exists() or not merged_file.exists():
        print("❌ Файлы не найдены!")
        return
    
    print("=" * 80)
    print("ИЗВЛЕЧЕНИЕ МЕНЮ ИЗ WOLT КАТАЛОГА")
    print("=" * 80)
    print()
    
    with open(catalog_file, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    with open(merged_file, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    # Создаём маппинг slug -> restaurant_id (будем использовать индекс)
    slug_to_id = {}
    for idx, rest in enumerate(restaurants, 1):
        slug_to_id[rest.get('wolt_slug')] = idx
    
    print(f"[*] Ресторанов: {len(restaurants)}")
    print(f"[*] В каталоге: {len(catalog)}")
    print()
    
    # Собираем все блюда
    all_dishes = {}  # normalized_name -> dish_data
    dish_id = 1
    restaurant_dishes = []  # (restaurant_id, dish_id, price)
    
    restaurants_with_menu = 0
    total_dishes_found = 0
    
    for wolt_rest in catalog:
        slug = wolt_rest.get('slug', '')
        name = wolt_rest.get('name', '')
        preview_items = wolt_rest.get('venue_preview_items', [])
        
        if not preview_items:
            continue
        
        restaurant_id = slug_to_id.get(slug)
        if not restaurant_id:
            continue
        
        restaurants_with_menu += 1
        
        print(f"[{restaurants_with_menu}] {name[:50]}: {len(preview_items)} блюд")
        
        for item in preview_items:
            dish_name = item.get('name', '').strip()
            if not dish_name:
                continue
            
            # Цена в минорных единицах (копейки/тиын)
            price_minor = item.get('price', 0)
            price = price_minor / 100 if price_minor else 0
            
            # Изображение
            image_data = item.get('image', {})
            image_url = image_data.get('url', '') if isinstance(image_data, dict) else ''
            
            # Нормализуем название для поиска дубликатов
            normalized_name = normalize_dish_name(dish_name)
            
            # Если блюдо уже есть - используем его ID
            if normalized_name in all_dishes:
                existing_dish_id = all_dishes[normalized_name]['id']
                restaurant_dishes.append((restaurant_id, existing_dish_id, price))
            else:
                # Новое блюдо
                all_dishes[normalized_name] = {
                    'id': dish_id,
                    'name': dish_name,
                    'image_url': image_url,
                    'category': 'Основное меню'  # По умолчанию
                }
                restaurant_dishes.append((restaurant_id, dish_id, price))
                dish_id += 1
            
            total_dishes_found += 1
    
    print()
    print(f"[*] Ресторанов с меню: {restaurants_with_menu}")
    print(f"[*] Уникальных блюд: {len(all_dishes)}")
    print(f"[*] Всего позиций меню: {len(restaurant_dishes)}")
    print()
    
    # Генерируем SQL
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(f"restor-one/exports/shymkent_import_{timestamp}")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # SQL для блюд
    print("[*] Генерирую SQL для блюд...")
    dishes_sql = []
    dishes_sql.append("-- Блюда из Wolt каталога (preview items)")
    dishes_sql.append(f"-- Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    dishes_sql.append(f"-- Уникальных блюд: {len(all_dishes)}")
    dishes_sql.append("")
    dishes_sql.append("SET NAMES utf8mb4;")
    dishes_sql.append("SET FOREIGN_KEY_CHECKS = 0;")
    dishes_sql.append("")
    
    for dish_data in sorted(all_dishes.values(), key=lambda x: x['id']):
        sql = f"""INSERT INTO dishes (
    name,
    category,
    image_url,
    created_at,
    updated_at
) VALUES (
    {escape_sql(dish_data['name'])},
    {escape_sql(dish_data['category'])},
    {escape_sql(dish_data['image_url']) if dish_data['image_url'] else 'NULL'},
    NOW(),
    NOW()
);
"""
        dishes_sql.append(sql)
    
    dishes_sql.append("")
    dishes_sql.append("SET FOREIGN_KEY_CHECKS = 1;")
    
    dishes_file = output_dir / "02_dishes_shymkent.sql"
    with open(dishes_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(dishes_sql))
    
    print(f"    ✓ {dishes_file.name} ({len(all_dishes)} блюд)")
    
    # SQL для связей ресторан-блюдо
    print("[*] Генерирую SQL для связей...")
    rd_sql = []
    rd_sql.append("-- Связи ресторан-блюдо")
    rd_sql.append(f"-- Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    rd_sql.append(f"-- Связей: {len(restaurant_dishes)}")
    rd_sql.append("")
    rd_sql.append("SET NAMES utf8mb4;")
    rd_sql.append("SET FOREIGN_KEY_CHECKS = 0;")
    rd_sql.append("")
    
    for rest_id, dish_id, price in restaurant_dishes:
        sql = f"""INSERT INTO restaurant_dishes (
    restaurant_id,
    dish_id,
    price,
    created_at,
    updated_at
) VALUES (
    {rest_id},
    {dish_id},
    {price},
    NOW(),
    NOW()
);
"""
        rd_sql.append(sql)
    
    rd_sql.append("")
    rd_sql.append("SET FOREIGN_KEY_CHECKS = 1;")
    
    rd_file = output_dir / "03_restaurant_dishes_shymkent.sql"
    with open(rd_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(rd_sql))
    
    print(f"    ✓ {rd_file.name} ({len(restaurant_dishes)} связей)")
    
    # Копируем SQL ресторанов в эту же папку
    old_rest_file = Path("restor-one/exports/shymkent_import_20260106_184341/01_restaurants_shymkent.sql")
    if old_rest_file.exists():
        import shutil
        new_rest_file = output_dir / "01_restaurants_shymkent.sql"
        shutil.copy(old_rest_file, new_rest_file)
        print(f"    ✓ {new_rest_file.name} (335 ресторанов)")
    
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Ресторанов: 335")
    print(f"Ресторанов с меню: {restaurants_with_menu} ({restaurants_with_menu/335*100:.1f}%)")
    print(f"Уникальных блюд: {len(all_dishes)}")
    print(f"Позиций меню: {len(restaurant_dishes)}")
    print(f"Среднее блюд на ресторан: {len(restaurant_dishes)/restaurants_with_menu:.1f}")
    print()
    print(f"Директория: {output_dir}")
    print()
    print("=" * 80)
    print("ИМПОРТ В БАЗУ ДАННЫХ (по порядку)")
    print("=" * 80)
    print("1. 01_restaurants_shymkent.sql  (335 ресторанов)")
    print("2. 02_dishes_shymkent.sql        (уникальные блюда)")
    print("3. 03_restaurant_dishes_shymkent.sql  (связи)")
    print()


if __name__ == "__main__":
    main()
