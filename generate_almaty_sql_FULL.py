"""
ФИНАЛЬНЫЙ генератор SQL для Алматы
Объединяет данные из двух источников:
1. almaty_wolt_restaurants.json - рестораны (адреса, координаты, рейтинги)
2. almaty_menus_selenium_TEMP.json - блюда (127,410 штук)
"""

import json
import os
from datetime import datetime

# Входные JSON файлы
RESTAURANTS_JSON = 'almaty_wolt_restaurants.json'
MENUS_JSON = 'almaty_menus_selenium_TEMP.json'

# Выходные SQL файлы
OUTPUT_DIR = 'exports/almaty_sql_import_FULL'
RESTAURANTS_SQL = '01_restaurants_almaty.sql'
DISHES_SQL = '02_dishes_almaty.sql'
RESTAURANT_DISHES_SQL = '03_restaurant_dishes_almaty.sql'

def escape_sql(value):
    """Экранирование строк для SQL"""
    if value is None:
        return 'NULL'
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, bool):
        return '1' if value else '0'
    
    value = str(value)
    value = value.replace("\\", "\\\\")
    value = value.replace("'", "''")
    value = value.replace("\n", "\\n")
    value = value.replace("\r", "\\r")
    value = value.replace("\t", "\\t")
    return f"'{value}'"

def generate_photo_url(restaurant_name, restaurant_id):
    """Генерация URL фотографии ресторана"""
    # Транслитерация и нормализация названия
    import re
    
    # Упрощённая транслитерация
    translit_map = {
        'А': 'a', 'Б': 'b', 'В': 'v', 'Г': 'g', 'Д': 'd', 'Е': 'e', 'Ё': 'yo',
        'Ж': 'zh', 'З': 'z', 'И': 'i', 'Й': 'y', 'К': 'k', 'Л': 'l', 'М': 'm',
        'Н': 'n', 'О': 'o', 'П': 'p', 'Р': 'r', 'С': 's', 'Т': 't', 'У': 'u',
        'Ф': 'f', 'Х': 'kh', 'Ц': 'ts', 'Ч': 'ch', 'Ш': 'sh', 'Щ': 'shch',
        'Ъ': '', 'Ы': 'y', 'Ь': '', 'Э': 'e', 'Ю': 'yu', 'Я': 'ya',
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya'
    }
    
    # Транслитерация
    result = ''
    for char in restaurant_name:
        result += translit_map.get(char, char)
    
    # Убираем апострофы и кавычки
    result = result.replace("'", "").replace('"', '')
    
    # Заменяем спецсимволы и пробелы на подчёркивание
    result = re.sub(r'[^\w\s-]', '', result)
    result = re.sub(r'[\s]+', '_', result)
    result = result.lower().strip('_')
    
    # Убираем множественные подчёркивания
    result = re.sub(r'_+', '_', result)
    
    # Формируем финальную ссылку
    return f'/images/restaurants_almaty/{result}_{restaurant_id}.jpg'

def load_jsons():
    """Загрузка и объединение данных из двух JSON"""
    print(f"📖 Читаю {RESTAURANTS_JSON}...")
    with open(RESTAURANTS_JSON, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    print(f"✅ Загружено ресторанов: {len(restaurants)}")
    
    print(f"\n📖 Читаю {MENUS_JSON}...")
    with open(MENUS_JSON, 'r', encoding='utf-8') as f:
        menus = json.load(f)
    total_dishes = sum(len(r.get('dishes', [])) for r in menus)
    print(f"✅ Загружено ресторанов с меню: {len(menus)}")
    print(f"✅ Всего блюд: {total_dishes}")
    
    # Создаём словарь меню по slug для быстрого поиска
    print(f"\n🔗 Объединяю данные...")
    menus_by_slug = {r['slug']: r for r in menus}
    
    # Объединяем
    merged = []
    matched = 0
    for rest in restaurants:
        slug = rest.get('slug', '')
        menu_data = menus_by_slug.get(slug)
        
        merged_data = {
            **rest,  # Берём все поля из restaurants
            'dishes': menu_data.get('dishes', []) if menu_data else []
        }
        merged.append(merged_data)
        
        if menu_data and menu_data.get('dishes'):
            matched += 1
    
    print(f"✅ Объединено: {len(merged)} ресторанов")
    print(f"✅ С меню: {matched} ресторанов")
    
    return merged

def generate_restaurants_sql(restaurants_data):
    """Генерация SQL для таблицы restaurants"""
    print("\n📝 Генерирую SQL для ресторанов...")
    
    lines = []
    lines.append("-- =====================================================")
    lines.append("-- РЕСТОРАНЫ АЛМАТЫ (ПОЛНАЯ БАЗА)")
    lines.append(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"-- Всего ресторанов: {len(restaurants_data)}")
    lines.append("-- Источник: almaty_wolt_restaurants.json + almaty_menus_selenium_TEMP.json")
    lines.append("-- =====================================================")
    lines.append("")
    
    restaurant_count = 0
    
    for idx, rest in enumerate(restaurants_data, start=1):
        name = rest.get('name', '')
        address = rest.get('address', '')
        city = rest.get('city', 'Almaty')
        phone = ''
        cuisines = ','.join(rest.get('cuisines', [])) if rest.get('cuisines') else None
        rating = rest.get('rating', 0) or 0
        latitude = rest.get('latitude')
        longitude = rest.get('longitude')
        
        # Генерируем ссылку на фото
        img_url = generate_photo_url(name, idx)
        
        is_open = 1 if rest.get('is_open', True) else 0
        
        # Средняя цена из меню
        avg_menu_price = None
        if rest.get('dishes'):
            prices = [d.get('price', 0) for d in rest['dishes'] if d.get('price') and d['price'] > 0]
            if prices:
                avg_menu_price = int(sum(prices) / len(prices))
        
        sql = f"""INSERT INTO restaurants (name, address, city, phone, type, cuisines, rating, latitude, longitude, img_url, is_open, status, business_status, created_at, avg_menu_price) 
VALUES ({escape_sql(name)}, {escape_sql(address)}, {escape_sql(city)}, {escape_sql(phone)}, NULL, {escape_sql(cuisines)}, {rating}, {escape_sql(latitude)}, {escape_sql(longitude)}, {escape_sql(img_url)}, {is_open}, 'active', 'active', NOW(), {escape_sql(avg_menu_price)});"""
        
        lines.append(sql)
        lines.append("")
        restaurant_count += 1
        
        if idx % 100 == 0:
            print(f"  ✓ {idx}/{len(restaurants_data)}")
    
    print(f"✅ Сгенерировано INSERT для {restaurant_count} ресторанов")
    return "\n".join(lines), restaurant_count

def generate_dishes_sql(restaurants_data):
    """Генерация SQL для таблицы dishes"""
    print("\n📝 Генерирую SQL для блюд...")
    
    lines = []
    lines.append("-- =====================================================")
    lines.append("-- БЛЮДА АЛМАТЫ (127,410 блюд)")
    lines.append(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("-- =====================================================")
    lines.append("")
    
    dish_count = 0
    restaurant_idx = 0
    
    for rest in restaurants_data:
        restaurant_idx += 1
        
        dishes = rest.get('dishes', [])
        if not dishes:
            continue
        
        for dish in dishes:
            dish_name = dish.get('name', '')
            if not dish_name:
                continue
            
            price = dish.get('price', 0)
            description = dish.get('description', '')
            image_url = dish.get('image_url', '')
            
            sql = f"""INSERT INTO dishes (restaurant_id, city, name, price, description, image_url) 
VALUES ({restaurant_idx}, 'Almaty', {escape_sql(dish_name)}, {price}, {escape_sql(description)}, {escape_sql(image_url)});"""
            
            lines.append(sql)
            dish_count += 1
        
        if restaurant_idx % 100 == 0:
            print(f"  ✓ {restaurant_idx}/{len(restaurants_data)} ресторанов, {dish_count} блюд")
    
    print(f"✅ Сгенерировано INSERT для {dish_count} блюд")
    return "\n".join(lines), dish_count

def generate_restaurant_dishes_sql(restaurants_data):
    """Генерация SQL для таблицы restaurant_dishes"""
    print("\n📝 Генерирую SQL для интеграции...")
    
    lines = []
    lines.append("-- =====================================================")
    lines.append("-- ИНТЕГРАЦИЯ РЕСТОРАНОВ И БЛЮД")
    lines.append(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("-- =====================================================")
    lines.append("")
    
    link_count = 0
    restaurant_idx = 0
    dish_idx = 0
    
    for rest in restaurants_data:
        restaurant_idx += 1
        
        dishes = rest.get('dishes', [])
        if not dishes:
            continue
        
        for dish in dishes:
            dish_idx += 1
            
            sql = f"""INSERT INTO restaurant_dishes (restaurant_id, dish_id, city) 
VALUES ({restaurant_idx}, {dish_idx}, 'Almaty');"""
            
            lines.append(sql)
            link_count += 1
        
        if restaurant_idx % 100 == 0:
            print(f"  ✓ {restaurant_idx}/{len(restaurants_data)} ресторанов, {link_count} связей")
    
    print(f"✅ Сгенерировано INSERT для {link_count} связей")
    return "\n".join(lines), link_count

def save_sql_file(filename, content):
    """Сохранение SQL в файл"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    file_size = os.path.getsize(filepath) / 1024 / 1024
    print(f"💾 Сохранён: {filepath} ({file_size:.2f} MB)")
    return filepath

def main():
    """Основная функция"""
    print("=" * 70)
    print("🚀 ФИНАЛЬНЫЙ ГЕНЕРАТОР SQL ДЛЯ АЛМАТЫ")
    print("   (ПОЛНАЯ БАЗА: 1,631 рестораны + 127,410 блюд)")
    print("=" * 70)
    
    # Загрузка и объединение данных
    restaurants_data = load_jsons()
    
    # Генерация SQL для ресторанов
    restaurants_sql, rest_count = generate_restaurants_sql(restaurants_data)
    rest_file = save_sql_file(RESTAURANTS_SQL, restaurants_sql)
    
    # Генерация SQL для блюд
    dishes_sql, dish_count = generate_dishes_sql(restaurants_data)
    dishes_file = save_sql_file(DISHES_SQL, dishes_sql)
    
    # Генерация SQL для интеграции
    links_sql, link_count = generate_restaurant_dishes_sql(restaurants_data)
    links_file = save_sql_file(RESTAURANT_DISHES_SQL, links_sql)
    
    # Итоговая статистика
    print("\n" + "=" * 70)
    print("✅ ГЕНЕРАЦИЯ ЗАВЕРШЕНА!")
    print("=" * 70)
    print(f"📊 Статистика:")
    print(f"   • Ресторанов: {rest_count}")
    print(f"   • Блюд: {dish_count}")
    print(f"   • Связей: {link_count}")
    print(f"\n📁 Файлы сохранены в: {OUTPUT_DIR}/")
    print(f"   1. {RESTAURANTS_SQL}")
    print(f"   2. {DISHES_SQL}")
    print(f"   3. {RESTAURANT_DISHES_SQL}")
    print("\n📥 ПОРЯДОК ИМПОРТА В phpMyAdmin:")
    print("   1. RESET_FOR_ALMATY_FIRST.sql (очистка)")
    print("   2. 01_restaurants_almaty.sql")
    print("   3. 02_dishes_almaty.sql")
    print("   4. 03_restaurant_dishes_almaty.sql")
    print("\n🎉 ГОТОВО! База готова к импорту!")
    print("=" * 70)

if __name__ == "__main__":
    main()
