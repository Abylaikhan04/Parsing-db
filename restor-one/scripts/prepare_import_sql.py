#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Подготовка SQL файлов для импорта ресторанов и меню в существующую базу
"""

import csv
import re
import sys
from pathlib import Path


def extract_max_restaurant_id(dump_file):
    """Извлекает максимальный ID ресторана из SQL дампа"""
    max_id = 0
    
    with open(dump_file, 'r', encoding='utf-8') as f:
        in_restaurants = False
        for line in f:
            if 'INSERT INTO `restaurants`' in line:
                in_restaurants = True
                continue
            
            if in_restaurants:
                # Ищем ID в начале VALUES строк: (1, 'name', ...)
                match = re.search(r'^\((\d+),', line.strip())
                if match:
                    current_id = int(match.group(1))
                    max_id = max(max_id, current_id)
                
                # Конец INSERT блока
                if line.strip().endswith(';'):
                    break
    
    return max_id


def get_restaurants_with_menu(menus_sql_file):
    """Извлекает список ID ресторанов у которых есть меню"""
    with open(menus_sql_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Ищем строку UPDATE restaurants SET has_menu = TRUE WHERE id IN (...)
    match = re.search(r'has_menu = TRUE WHERE id IN \(([^)]+)\)', content)
    if not match:
        return []
    
    ids_str = match.group(1)
    return [int(x.strip()) for x in ids_str.split(',')]


def create_restaurants_insert_sql(csv_file, restaurant_ids, start_id, output_file):
    """Создает SQL для вставки ресторанов с новыми ID"""
    
    # Читаем CSV
    restaurants = {}
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            old_id = int(row['restaurant_id'])
            if old_id in restaurant_ids:
                restaurants[old_id] = row
    
    # Создаем маппинг old_id -> new_id
    id_mapping = {}
    new_id = start_id
    for old_id in sorted(restaurants.keys()):
        id_mapping[old_id] = new_id
        new_id += 1
    
    # Генерируем SQL
    sql_lines = [
        "-- Импорт ресторанов из Яндекс.Еды",
        f"-- Дата: {Path(__file__).stat().st_mtime}",
        f"-- Новые ID: {start_id}-{new_id-1}",
        f"-- Количество: {len(restaurants)}",
        "",
        "INSERT INTO `restaurants` (`id`, `name`, `address`, `phone`, `type`, `cuisines`, `rating`, `latitude`, `longitude`, `status`, `business_status`, `is_open`, `created_at`) VALUES"
    ]
    
    values = []
    for old_id in sorted(restaurants.keys()):
        rest = restaurants[old_id]
        new_id = id_mapping[old_id]
        
        # Экранируем имя
        name = rest['name'].replace("'", "''")
        slug = rest['slug']
        
        # Формируем VALUES строку
        value = (
            f"  ({new_id}, '{name}', NULL, NULL, 'Ресторан', NULL, NULL, "
            f"NULL, NULL, 'pending', 'pending', 1, NOW())"
        )
        values.append(value)
    
    sql_lines.append(',\n'.join(values) + ';')
    sql_lines.append('')
    
    # Записываем SQL
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sql_lines))
    
    print(f"✅ Создан SQL для ресторанов: {output_file}")
    print(f"   Ресторанов: {len(restaurants)}")
    print(f"   ID диапазон: {start_id} - {new_id-1}")
    
    return id_mapping


def update_menu_ids(menus_sql_file, id_mapping, output_file):
    """Обновляет ID ресторанов в SQL файле меню"""
    
    with open(menus_sql_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Замена в комментариях
    old_ids = sorted(id_mapping.keys())
    new_ids = [id_mapping[oid] for oid in old_ids]
    
    # Обновляем комментарий с количеством ресторанов
    content = re.sub(
        r'-- Restaurants: \d+',
        f'-- Restaurants: {len(id_mapping)}',
        content
    )
    
    # Замена в restaurant_dishes
    # Формат: SELECT 1 AS r_id, ... -> SELECT NEW_ID AS r_id, ...
    for old_id, new_id in id_mapping.items():
        # Заменяем SELECT old_id AS r_id на SELECT new_id AS r_id
        content = re.sub(
            rf'\bSELECT {old_id} AS r_id\b',
            f'SELECT {new_id} AS r_id',
            content
        )
    
    # Замена в UPDATE restaurants SET has_menu
    old_ids_str = ', '.join(map(str, old_ids))
    new_ids_str = ', '.join(map(str, new_ids))
    content = re.sub(
        rf'has_menu = TRUE WHERE id IN \({re.escape(old_ids_str)}\)',
        f'has_menu = TRUE WHERE id IN ({new_ids_str})',
        content
    )
    
    # Записываем обновленный SQL
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ Обновлен SQL меню: {output_file}")
    print(f"   Замен ID: {len(id_mapping)}")


def main():
    # Пути к файлам
    base_dir = Path(__file__).parent.parent.parent
    dump_file = base_dir / "p-353140_restor_one_db (15).sql"
    csv_file = base_dir / "restor-one" / "exports" / "yandex_eda_all_restaurants.csv"
    menus_sql = base_dir / "restor-one" / "exports" / "yandex_eda_all_menus_FULL.sql"
    
    output_dir = base_dir / "restor-one" / "exports" / "ready_to_import"
    output_dir.mkdir(exist_ok=True)
    
    restaurants_out = output_dir / "01_insert_restaurants.sql"
    menus_out = output_dir / "02_insert_menus.sql"
    
    print("=" * 60)
    print("🚀 ПОДГОТОВКА SQL ДЛЯ ИМПОРТА")
    print("=" * 60)
    
    # Шаг 1: Найти максимальный ID в базе
    print("\n1️⃣ Анализ текущей базы данных...")
    max_id = extract_max_restaurant_id(dump_file)
    start_id = max_id + 1
    print(f"   Максимальный ID в базе: {max_id}")
    print(f"   Новые рестораны начнутся с ID: {start_id}")
    
    # Шаг 2: Получить список ресторанов с меню
    print("\n2️⃣ Анализ меню из Яндекс.Еды...")
    restaurant_ids = get_restaurants_with_menu(menus_sql)
    print(f"   Ресторанов с меню: {len(restaurant_ids)}")
    
    # Шаг 3: Создать SQL для вставки ресторанов
    print("\n3️⃣ Создание SQL для ресторанов...")
    id_mapping = create_restaurants_insert_sql(
        csv_file, restaurant_ids, start_id, restaurants_out
    )
    
    # Шаг 4: Обновить ID в SQL меню
    print("\n4️⃣ Обновление ID в SQL меню...")
    update_menu_ids(menus_sql, id_mapping, menus_out)
    
    # Итоговая информация
    print("\n" + "=" * 60)
    print("✅ ГОТОВО!")
    print("=" * 60)
    print(f"\nФайлы готовы к импорту:")
    print(f"  1. {restaurants_out.relative_to(base_dir)}")
    print(f"  2. {menus_out.relative_to(base_dir)}")
    print(f"\nКоманды для импорта:")
    print(f"  mysql -u username -p database < \"{restaurants_out}\"")
    print(f"  mysql -u username -p database < \"{menus_out}\"")
    print(f"\nИтого будет добавлено:")
    print(f"  - Ресторанов: {len(restaurant_ids)}")
    print(f"  - Блюд: ~9,296")
    print(f"  - Новые ID: {start_id} - {start_id + len(restaurant_ids) - 1}")
    

if __name__ == '__main__':
    main()
