#!/usr/bin/env python3
"""
Генерирует SQL для импорта ресторанов Шымкента
Данные: Wolt + 2GIS (БЕЗ меню)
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

def normalize_phone(phone):
    """Нормализует номер телефона"""
    if not phone:
        return None
    # Убираем все кроме цифр и +
    phone = re.sub(r'[^\d+]', '', phone)
    return phone if phone else None

def main():
    """Основная функция"""
    
    # Загружаем данные
    input_file = Path("restor-one/exports/shymkent_wolt_2gis_merged.json")
    
    if not input_file.exists():
        print("❌ Файл shymkent_wolt_2gis_merged.json не найден!")
        print("   Сначала запустите merge_wolt_2gis_shymkent.py")
        return
    
    print("=" * 80)
    print("ГЕНЕРАЦИЯ SQL ДЛЯ ИМПОРТА РЕСТОРАНОВ ШЫМКЕНТА")
    print("=" * 80)
    print()
    
    with open(input_file, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"[*] Загружено ресторанов: {len(restaurants)}")
    
    # Создаем директорию для вывода
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(f"restor-one/exports/shymkent_import_{timestamp}")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Генерируем SQL для ресторанов
    sql_lines = []
    sql_lines.append("-- Импорт ресторанов Шымкента (Wolt + 2GIS)")
    sql_lines.append(f"-- Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    sql_lines.append(f"-- Ресторанов: {len(restaurants)}")
    sql_lines.append("")
    
    # Подсчет статистики
    with_2gis = sum(1 for r in restaurants if r.get('two_gis_id'))
    with_phone = sum(1 for r in restaurants if r.get('phone'))
    with_rating = sum(1 for r in restaurants if r.get('rating'))
    
    sql_lines.append(f"-- С данными 2GIS: {with_2gis}")
    sql_lines.append(f"-- С телефонами: {with_phone}")
    sql_lines.append(f"-- С рейтингами: {with_rating}")
    sql_lines.append("")
    sql_lines.append("SET NAMES utf8mb4;")
    sql_lines.append("SET FOREIGN_KEY_CHECKS = 0;")
    sql_lines.append("")
    
    # SQL INSERT для каждого ресторана
    inserted = 0
    skipped = 0
    
    for i, rest in enumerate(restaurants, 1):
        name = rest.get('name', '').strip()
        address = rest.get('address', '').strip()
        lat = rest.get('latitude')
        lon = rest.get('longitude')
        
        if not name or not lat or not lon:
            skipped += 1
            continue
        
        # Поля
        phone = normalize_phone(rest.get('phone'))
        two_gis_id = rest.get('two_gis_id')
        wolt_slug = rest.get('wolt_slug', '')
        rating = rest.get('rating')
        rating_count = rest.get('rating_count', 0)
        description = rest.get('description', '')
        tags = ', '.join(rest.get('tags', []))[:500] if rest.get('tags') else ''
        price_range = rest.get('price_range', 1)
        delivery_time = rest.get('delivery_time', '')
        
        # Проверка координат
        try:
            lat_float = float(lat)
            lon_float = float(lon)
            if not (41 <= lat_float <= 44 and 68 <= lon_float <= 71):
                print(f"[!] Пропущен {name}: координаты вне Шымкента ({lat}, {lon})")
                skipped += 1
                continue
        except (ValueError, TypeError):
            skipped += 1
            continue
        
        # SQL INSERT
        sql = f"""INSERT INTO restaurants (
    name,
    address,
    latitude,
    longitude,
    phone,
    two_gis_id,
    wolt_slug,
    rating,
    rating_count,
    description,
    tags,
    price_range,
    delivery_time,
    city,
    created_at,
    updated_at
) VALUES (
    {escape_sql(name)},
    {escape_sql(address)},
    {lat},
    {lon},
    {escape_sql(phone) if phone else 'NULL'},
    {escape_sql(two_gis_id) if two_gis_id else 'NULL'},
    {escape_sql(wolt_slug)},
    {rating if rating else 'NULL'},
    {rating_count if rating_count else 0},
    {escape_sql(description)},
    {escape_sql(tags)},
    {price_range},
    {escape_sql(delivery_time)},
    'Шымкент',
    NOW(),
    NOW()
);
"""
        sql_lines.append(sql)
        inserted += 1
        
        if i % 50 == 0:
            print(f"[{i}/{len(restaurants)}] Сгенерировано SQL...")
    
    sql_lines.append("")
    sql_lines.append("SET FOREIGN_KEY_CHECKS = 1;")
    sql_lines.append("")
    sql_lines.append(f"-- Успешно: {inserted}, пропущено: {skipped}")
    
    # Сохраняем SQL
    output_file = output_dir / "01_restaurants_shymkent.sql"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sql_lines))
    
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Сгенерировано SQL записей: {inserted}")
    print(f"Пропущено: {skipped}")
    print(f"С данными 2GIS: {with_2gis} ({with_2gis/inserted*100:.1f}%)")
    print(f"С телефонами: {with_phone} ({with_phone/inserted*100:.1f}%)")
    print(f"С рейтингами: {with_rating} ({with_rating/inserted*100:.1f}%)")
    print()
    print(f"SQL файл: {output_file}")
    print(f"Размер: {output_file.stat().st_size / 1024:.1f} KB")
    print()
    print("=" * 80)
    print("ИМПОРТ В БАЗУ ДАННЫХ")
    print("=" * 80)
    print("1. Откройте phpMyAdmin или MySQL клиент")
    print("2. Выберите базу данных")
    print(f"3. Импортируйте файл: {output_file.name}")
    print()


if __name__ == "__main__":
    main()
