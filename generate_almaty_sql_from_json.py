"""
Генератор SQL файлов для импорта Алматы в phpMyAdmin
Читает almaty_all_progress.json и создаёт 3 SQL файла:
- 01_restaurants_almaty.sql
- 02_dishes_almaty.sql  
- 03_restaurant_dishes_almaty.sql
"""

import json
import os
from datetime import datetime

# Путь к JSON файлу
JSON_FILE = 'almaty_menus_selenium_TEMP.json'

# Выходные SQL файлы
OUTPUT_DIR = 'exports/almaty_sql_import'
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
    
    # Преобразуем в строку и экранируем
    value = str(value)
    value = value.replace("\\", "\\\\")
    value = value.replace("'", "''")
    value = value.replace("\n", "\\n")
    value = value.replace("\r", "\\r")
    value = value.replace("\t", "\\t")
    return f"'{value}'"

def load_json():
    """Загрузка JSON файла"""
    print(f"📖 Читаю файл: {JSON_FILE}")
    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"✅ Загружено ресторанов: {len(data)}")
    return data

def generate_restaurants_sql(restaurants_data):
    """Генерация SQL для таблицы restaurants"""
    print("\n📝 Генерирую SQL для ресторанов...")
    
    lines = []
    lines.append("-- =====================================================")
    lines.append("-- РЕСТОРАНЫ АЛМАТЫ")
    lines.append(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"-- Всего ресторанов: {len(restaurants_data)}")
    lines.append("-- =====================================================")
    lines.append("")
    lines.append("-- ВАЖНО: Этот файл содержит INSERT без явных ID")
    lines.append("-- ID будут назначены автоматически через AUTO_INCREMENT")
    lines.append("-- Убедитесь, что таблица пуста или AUTO_INCREMENT начинается с 1")
    lines.append("")
    
    restaurant_count = 0
    
    for idx, rest in enumerate(restaurants_data, start=1):
        # Извлекаем данные из JSON
        name = rest.get('restaurant_name', '')
        slug = rest.get('slug', '')
        wolt_url = rest.get('url', '')
        
        # Адрес и координаты нужно взять из другого источника или оставить пустыми
        address = ''
        city = 'Almaty'
        phone = ''
        cuisines = None  # Можно добавить позже
        rating = 0
        latitude = None
        longitude = None
        img_url = ''  # Пользователь будет загружать сам
        is_open = 1
        
        # Средняя цена из меню (если есть)
        avg_menu_price = None
        if rest.get('dishes'):
            prices = [item.get('price', 0) for item in rest['dishes'] if item.get('price') and item['price'] > 0]
            if prices:
                avg_menu_price = int(sum(prices) / len(prices))
        
        # Формируем INSERT
        sql = f"""INSERT INTO restaurants (name, address, city, phone, type, cuisines, rating, latitude, longitude, img_url, is_open, status, business_status, created_at, avg_menu_price) 
VALUES ({escape_sql(name)}, {escape_sql(address)}, {escape_sql(city)}, {escape_sql(phone)}, NULL, {escape_sql(cuisines)}, {rating}, {escape_sql(latitude)}, {escape_sql(longitude)}, {escape_sql(img_url)}, {is_open}, 'active', 'active', NOW(), {escape_sql(avg_menu_price)});"""
        
        lines.append(sql)
        lines.append("")
        restaurant_count += 1
        
        if idx % 100 == 0:
            print(f"  ✓ Обработано: {idx}/{len(restaurants_data)}")
    
    print(f"✅ Сгенерировано INSERT для {restaurant_count} ресторанов")
    return "\n".join(lines), restaurant_count

def generate_dishes_sql(restaurants_data):
    """Генерация SQL для таблицы dishes"""
    print("\n📝 Генерирую SQL для блюд...")
    
    lines = []
    lines.append("-- =====================================================")
    lines.append("-- БЛЮДА АЛМАТЫ")
    lines.append(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("-- =====================================================")
    lines.append("")
    lines.append("-- ВАЖНО: restaurant_id должны соответствовать ID из таблицы restaurants")
    lines.append("-- Если рестораны загружены с AUTO_INCREMENT начиная с 1,")
    lines.append("-- то первый ресторан = ID 1, второй = ID 2, и так далее")
    lines.append("")
    
    dish_count = 0
    restaurant_idx = 0
    
    for rest in restaurants_data:
        restaurant_idx += 1  # ID ресторана (автоинкремент начинается с 1)
        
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
            
            # Формируем INSERT
            sql = f"""INSERT INTO dishes (restaurant_id, city, name, price, description, image_url, created_at) 
VALUES ({restaurant_idx}, 'Almaty', {escape_sql(dish_name)}, {price}, {escape_sql(description)}, {escape_sql(image_url)}, NOW());"""
            
            lines.append(sql)
            dish_count += 1
        
        if restaurant_idx % 100 == 0:
            print(f"  ✓ Обработано ресторанов: {restaurant_idx}/{len(restaurants_data)}, блюд: {dish_count}")
    
    print(f"✅ Сгенерировано INSERT для {dish_count} блюд из {restaurant_idx} ресторанов")
    return "\n".join(lines), dish_count

def generate_restaurant_dishes_sql(restaurants_data):
    """Генерация SQL для таблицы restaurant_dishes (интеграция)"""
    print("\n📝 Генерирую SQL для интеграции restaurant_dishes...")
    
    lines = []
    lines.append("-- =====================================================")
    lines.append("-- ИНТЕГРАЦИЯ РЕСТОРАНОВ И БЛЮД (restaurant_dishes)")
    lines.append(f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("-- =====================================================")
    lines.append("")
    lines.append("-- ВАЖНО: Этот файл создаёт связи между ресторанами и блюдами")
    lines.append("-- restaurant_id и dish_id должны совпадать с фактическими ID в базе")
    lines.append("-- Импортируйте ПОСЛЕ импорта restaurants и dishes!")
    lines.append("")
    
    link_count = 0
    restaurant_idx = 0
    dish_idx = 0  # Счётчик для dish_id (автоинкремент)
    
    for rest in restaurants_data:
        restaurant_idx += 1
        
        dishes = rest.get('dishes', [])
        if not dishes:
            continue
        
        for dish in dishes:
            dish_idx += 1
            
            # Формируем INSERT для связи
            sql = f"""INSERT INTO restaurant_dishes (restaurant_id, dish_id, city, created_at) 
VALUES ({restaurant_idx}, {dish_idx}, 'Almaty', NOW());"""
            
            lines.append(sql)
            link_count += 1
        
        if restaurant_idx % 100 == 0:
            print(f"  ✓ Обработано ресторанов: {restaurant_idx}/{len(restaurants_data)}, связей: {link_count}")
    
    print(f"✅ Сгенерировано INSERT для {link_count} связей")
    return "\n".join(lines), link_count

def save_sql_file(filename, content):
    """Сохранение SQL в файл"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    file_size = os.path.getsize(filepath) / 1024 / 1024  # MB
    print(f"💾 Сохранён: {filepath} ({file_size:.2f} MB)")
    return filepath

def main():
    """Основная функция"""
    print("=" * 60)
    print("🚀 ГЕНЕРАТОР SQL ДЛЯ ИМПОРТА АЛМАТЫ")
    print("=" * 60)
    
    # Загрузка JSON
    restaurants_data = load_json()
    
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
    print("\n" + "=" * 60)
    print("✅ ГЕНЕРАЦИЯ ЗАВЕРШЕНА!")
    print("=" * 60)
    print(f"📊 Статистика:")
    print(f"   • Ресторанов: {rest_count}")
    print(f"   • Блюд: {dish_count}")
    print(f"   • Связей: {link_count}")
    print(f"\n📁 Файлы сохранены в: {OUTPUT_DIR}/")
    print(f"   1. {RESTAURANTS_SQL}")
    print(f"   2. {DISHES_SQL}")
    print(f"   3. {RESTAURANT_DISHES_SQL}")
    print("\n📥 ПОРЯДОК ИМПОРТА В phpMyAdmin:")
    print("   1. Сначала импортируйте 01_restaurants_almaty.sql")
    print("   2. Затем импортируйте 02_dishes_almaty.sql")
    print("   3. В конце импортируйте 03_restaurant_dishes_almaty.sql")
    print("\n⚠️  ВАЖНО: Убедитесь, что база очищена перед импортом!")
    print("   Выполните RESET_FOR_ALMATY_FIRST.sql для очистки")
    print("=" * 60)

if __name__ == "__main__":
    main()
