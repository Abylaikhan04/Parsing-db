#!/usr/bin/env python3
"""
Генерация SQL для обновления ТОЛЬКО фотографий ресторанов Шымкента
Использует: shymkent_with_restaurant_photos.json
"""

import json
from pathlib import Path
from datetime import datetime

# Пути
SCRIPT_DIR = Path(__file__).parent
EXPORTS_DIR = SCRIPT_DIR.parent / "exports"
PHOTOS_FILE = EXPORTS_DIR / "shymkent_with_restaurant_photos.json"

# Диапазон ID ресторанов Шымкента
START_ID = 475

def escape_sql(text):
    """Экранирование SQL строк"""
    if text is None:
        return ''
    return str(text).replace("'", "''")

def main():
    print("🖼️  ГЕНЕРАЦИЯ SQL ДЛЯ ОБНОВЛЕНИЯ ФОТОГРАФИЙ РЕСТОРАНОВ ШЫМКЕНТА")
    print()
    
    # Читаем JSON с фотографиями
    print(f"📖 Читаю {PHOTOS_FILE}")
    with open(PHOTOS_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    print(f"   ✓ Загружено {len(restaurants)} ресторанов")
    print()
    
    # Создаём директорию для результата
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = EXPORTS_DIR / f"update_photos_only_{timestamp}"
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / "UPDATE_restaurants_photos_shymkent.sql"
    
    print(f"📁 Директория: {output_dir.relative_to(EXPORTS_DIR.parent)}")
    print()
    
    # Генерация SQL
    sql_lines = []
    sql_lines.append("-- ОБНОВЛЕНИЕ ФОТОГРАФИЙ РЕСТОРАНОВ ШЫМКЕНТА")
    sql_lines.append(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    sql_lines.append(f"-- Всего ресторанов: {len(restaurants)}")
    sql_lines.append("")
    
    updated_count = 0
    no_photo_count = 0
    
    for idx, restaurant in enumerate(restaurants):
        restaurant_id = START_ID + idx
        name = escape_sql(restaurant.get('name', ''))
        photo_url = restaurant.get('restaurant_image_url', '')
        
        if photo_url:
            photo_sql = f"'{escape_sql(photo_url)}'"
            sql_lines.append(
                f"UPDATE restaurants SET restaurant_image_url = {photo_sql} "
                f"WHERE id = {restaurant_id}; -- {name}"
            )
            updated_count += 1
        else:
            sql_lines.append(
                f"-- UPDATE restaurants SET restaurant_image_url = NULL "
                f"WHERE id = {restaurant_id}; -- {name} (фото нет)"
            )
            no_photo_count += 1
    
    # Записываем SQL файл
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sql_lines))
    
    file_size = output_file.stat().st_size / 1024  # KB
    
    print("=" * 60)
    print("✅ SQL ФАЙЛ СГЕНЕРИРОВАН")
    print("=" * 60)
    print(f"Ресторанов всего: {len(restaurants)}")
    print(f"С фотографиями: {updated_count} ({updated_count/len(restaurants)*100:.1f}%)")
    print(f"Без фотографий: {no_photo_count} ({no_photo_count/len(restaurants)*100:.1f}%)")
    print()
    print(f"📄 {output_file.name:<40} {file_size:>8.1f} KB")
    print()
    print("=" * 60)
    print("КАК ИСПОЛЬЗОВАТЬ:")
    print("=" * 60)
    print("1. Откройте phpMyAdmin")
    print("2. Выберите вашу базу данных")
    print("3. Импортируйте файл UPDATE_restaurants_photos_shymkent.sql")
    print("4. Готово! Фотографии обновлены для существующих ресторанов")
    print()
    print("ПРОВЕРКА:")
    print("SELECT COUNT(*) FROM restaurants")
    print("WHERE city = 'Shymkent' AND restaurant_image_url IS NOT NULL;")
    print(f"-- Ожидается: {updated_count}")
    print("=" * 60)

if __name__ == '__main__':
    main()
