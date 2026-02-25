#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Конвертация данных 2GIS (Шымкент) в SQL для импорта
"""

import json
from datetime import datetime
from pathlib import Path


def sql_escape(value):
    """Экранирование строк для SQL"""
    if value is None:
        return 'NULL'
    value = str(value)
    value = value.replace('\\', '\\\\')
    value = value.replace("'", "\\'")
    value = value.replace('\n', '\\n')
    value = value.replace('\r', '\\r')
    value = value.replace('\x00', '')
    return f"'{value}'"


def sql_number(value):
    """Форматирование чисел для SQL"""
    if value is None:
        return 'NULL'
    return str(value)


def main():
    # Пути к файлам
    script_dir = Path(__file__).parent
    exports_dir = script_dir.parent / 'exports'
    json_file = exports_dir / '2gis_shymkent_restaurants.json'
    output_dir = exports_dir / 'final_import'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Читаем JSON данные
    print(f"[*] Читаем данные из {json_file}")
    with open(json_file, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"[*] Найдено {len(restaurants)} ресторанов")
    
    # Генерируем SQL файл
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = output_dir / f'01_restaurants_shymkent_{timestamp}.sql'
    
    print(f"[*] Создаем SQL файл: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        # Заголовок
        f.write(f"-- Импорт {len(restaurants)} ресторанов Шымкента из 2GIS\n")
        f.write(f"-- Сгенерировано: {datetime.now()}\n\n")
        
        # SQL для каждого ресторана
        for idx, rest in enumerate(restaurants, 1):
            name = rest.get('name', 'Без названия')
            address = rest.get('address', '')
            phone = rest.get('phone')
            rating = rest.get('rating', 0)
            latitude = rest.get('latitude')
            longitude = rest.get('longitude')
            two_gis_id = rest.get('two_gis_id', '')
            
            # INSERT statement
            f.write("INSERT INTO `restaurants` \n")
            f.write("(`name`, `address`, `phone`, `rating`, `latitude`, `longitude`, ")
            f.write("`cuisines`, `two_gis_id`, `status`, `business_status`) \n")
            f.write("VALUES \n")
            f.write(f"({sql_escape(name)}, {sql_escape(address)}, {sql_escape(phone)}, ")
            f.write(f"{sql_number(rating)}, {sql_number(latitude)}, {sql_number(longitude)}, ")
            f.write(f"'', {sql_escape(two_gis_id)}, 'active', 'active');\n")
            
            # Прогресс
            if idx % 50 == 0:
                print(f"  Обработано: {idx}/{len(restaurants)}")
    
    print(f"\n[✓] SQL файл создан: {output_file}")
    print(f"[✓] Всего записей: {len(restaurants)}")
    print("\n[!] Для импорта:")
    print(f"    1. Откройте phpMyAdmin")
    print(f"    2. Выберите базу данных")
    print(f"    3. Импортируйте файл: {output_file.name}")


if __name__ == '__main__':
    main()
