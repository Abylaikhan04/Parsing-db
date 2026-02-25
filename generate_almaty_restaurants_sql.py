"""
Генерация SQL для импорта ресторанов Алматы в базу данных
Создает INSERT запросы для таблицы restaurants
"""
import json
import re

def clean_string(s):
    """Экранирует строку для SQL"""
    if s is None:
        return 'NULL'
    s = str(s).replace("'", "\\'").replace('"', '\\"')
    return f"'{s}'"

def clean_decimal(value, default=None):
    """Преобразует в decimal или NULL"""
    if value is None or value == '':
        return 'NULL' if default is None else default
    try:
        return f"{float(value):.8f}"
    except:
        return 'NULL' if default is None else default

def generate_restaurants_sql():
    """Генерирует SQL для ресторанов Алматы"""
    
    # Загружаем данные
    print("Загружаю данные ресторанов Алматы...")
    with open('almaty_wolt_restaurants.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Найдено ресторанов: {len(restaurants)}")
    
    # Начинаем SQL файл
    sql_lines = []
    sql_lines.append("-- SQL для импорта ресторанов Алматы")
    sql_lines.append(f"-- Дата: 2026-01-09")
    sql_lines.append(f"-- Всего ресторанов: {len(restaurants)}")
    sql_lines.append("")
    sql_lines.append("SET SQL_MODE = \"NO_AUTO_VALUE_ON_ZERO\";")
    sql_lines.append("START TRANSACTION;")
    sql_lines.append("SET time_zone = \"+00:00\";")
    sql_lines.append("")
    
    # Счетчики
    inserted = 0
    batch_size = 100
    
    for i, rest in enumerate(restaurants):
        # Начало INSERT каждые batch_size строк
        if i % batch_size == 0:
            if i > 0:
                sql_lines.append(";")
                sql_lines.append("")
            sql_lines.append("INSERT INTO `restaurants` (`name`, `address`, `city`, `type`, `cuisines`, `rating`, `latitude`, `longitude`, `img_url`, `is_open`, `status`, `business_status`) VALUES")
        
        # Подготовка данных
        name = clean_string(rest.get('name', ''))
        address = clean_string(rest.get('address', ''))
        city = "'Almaty'"
        
        # Type из cuisines
        cuisines_list = rest.get('cuisines', [])
        cuisines = clean_string(', '.join(cuisines_list) if cuisines_list else '')
        rest_type = clean_string(cuisines_list[0] if cuisines_list else 'restaurant')
        
        # Рейтинг
        rating = rest.get('rating')
        rating_sql = clean_decimal(rating) if rating else 'NULL'
        
        # Координаты
        lat = clean_decimal(rest.get('latitude'))
        lon = clean_decimal(rest.get('longitude'))
        
        # Изображение
        img_url = clean_string(rest.get('image_url'))
        
        # Статус
        is_open = 1 if rest.get('is_open', True) else 0
        status = "'active'"
        business_status = "'active'"
        
        # Формируем строку VALUES
        if i % batch_size == 0:
            separator = ""
        else:
            separator = ","
        
        values = f"{separator}({name}, {address}, {city}, {rest_type}, {cuisines}, {rating_sql}, {lat}, {lon}, {img_url}, {is_open}, {status}, {business_status})"
        sql_lines.append(values)
        
        inserted += 1
    
    # Закрываем последний INSERT
    sql_lines.append(";")
    sql_lines.append("")
    sql_lines.append("COMMIT;")
    sql_lines.append("")
    sql_lines.append(f"-- Импортировано ресторанов: {inserted}")
    
    # Сохраняем в файл
    filename = '01_restaurants_almaty.sql'
    with open(filename, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sql_lines))
    
    print(f"\n✅ SQL файл создан: {filename}")
    print(f"📊 Ресторанов: {inserted}")
    print(f"📁 Размер: {len('\n'.join(sql_lines)) / 1024:.1f} KB")
    print(f"\n📝 Для импорта:")
    print(f"   1. Открыть phpMyAdmin")
    print(f"   2. Выбрать базу p-353140_restor_one_db")
    print(f"   3. SQL -> Импортировать файл: {filename}")

if __name__ == '__main__':
    generate_restaurants_sql()
