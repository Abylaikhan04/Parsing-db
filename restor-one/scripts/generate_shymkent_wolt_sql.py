"""
Генерация SQL из данных Wolt + 2GIS для Шымкента
Создает INSERT statements для импорта в базу данных
"""

import json
from pathlib import Path
from datetime import datetime


def sql_escape(text):
    """Экранирует строки для SQL"""
    if not text:
        return ""
    return str(text).replace("'", "''").replace("\\", "\\\\")


def sql_number(value):
    """Форматирует числа для SQL (NULL если пусто)"""
    if value is None or value == "":
        return "NULL"
    return str(value)


def generate_sql():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # Загружаем результаты Wolt + 2GIS
    input_file = exports_dir / "shymkent_wolt_2gis_full.json"
    
    if not input_file.exists():
        print(f"[!] Файл {input_file.name} не найден!")
        print("[!] Сначала запустите fetch_shymkent_wolt.py")
        return
    
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    restaurants = data.get("restaurants", [])
    stats = data.get("stats", {})
    
    print("=" * 80)
    print("ГЕНЕРАЦИЯ SQL ДЛЯ ШЫМКЕНТА (WOLT + 2GIS)")
    print("=" * 80)
    print(f"Всего ресторанов: {stats.get('total', len(restaurants))}")
    print(f"С меню: {stats.get('with_menu', 0)}")
    print(f"Найдено в 2GIS: {stats.get('found_in_2gis', 0)}")
    print(f"Всего блюд: {stats.get('total_dishes', 0)}")
    print("=" * 80)
    
    # Подготовка SQL
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = exports_dir / f"shymkent_wolt_final_{timestamp}"
    output_dir.mkdir(exist_ok=True)
    
    # Файлы
    restaurants_sql = output_dir / "01_restaurants.sql"
    dishes_sql = output_dir / "02_dishes.sql"
    restaurant_dishes_sql = output_dir / "03_restaurant_dishes.sql"
    
    # Счетчики
    restaurant_count = 0
    dish_count = 0
    link_count = 0
    
    # === 1. РЕСТОРАНЫ ===
    print("\n[1/3] Генерация INSERT для ресторанов...")
    
    with open(restaurants_sql, "w", encoding="utf-8") as f:
        f.write("-- Рестораны Шымкента из Wolt + 2GIS\n")
        f.write(f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Total: {len(restaurants)} restaurants\n\n")
        
        for rest in restaurants:
            wolt_data = rest.get("wolt_data", {})
            gis_data = rest.get("gis_data", {})
            
            # Данные ресторана
            name = wolt_data.get("name", "")
            if not name:
                continue
            
            # Берем адрес из 2GIS если есть
            address = gis_data.get("address", "") if gis_data else ""
            phone = gis_data.get("phone", "") if gis_data else ""
            two_gis_id = gis_data.get("two_gis_id", "") if gis_data else ""
            
            # Координаты - берем из 2GIS, если нет - из Wolt
            lat = None
            lon = None
            
            if gis_data and gis_data.get("latitude"):
                lat = gis_data.get("latitude")
                lon = gis_data.get("longitude")
            elif "location" in wolt_data:
                loc = wolt_data["location"]
                if isinstance(loc, dict):
                    lat = loc.get("lat") or loc.get("latitude")
                    lon = loc.get("lon") or loc.get("longitude")
                elif isinstance(loc, list) and len(loc) == 2:
                    lat = loc[1]
                    lon = loc[0]
            
            # Рейтинг из Wolt
            rating = wolt_data.get("rating", 0)
            
            # Теги/категории
            tags = wolt_data.get("tags", [])
            cuisines = ", ".join([t.get("name", "") for t in tags if t.get("name")]) if isinstance(tags, list) else ""
            
            # Статус
            online = wolt_data.get("online", True)
            status = "active" if online else "inactive"
            
            # SQL
            f.write(f"INSERT INTO restaurants (name, address, phone, rating, latitude, longitude, cuisines, two_gis_id, status, business_status, created_at, updated_at)\n")
            f.write(f"VALUES (\n")
            f.write(f"    '{sql_escape(name)}',\n")
            f.write(f"    '{sql_escape(address)}',\n")
            f.write(f"    '{sql_escape(phone)}',\n")
            f.write(f"    {sql_number(rating)},\n")
            f.write(f"    {sql_number(lat)},\n")
            f.write(f"    {sql_number(lon)},\n")
            f.write(f"    '{sql_escape(cuisines)}',\n")
            f.write(f"    '{sql_escape(two_gis_id)}',\n")
            f.write(f"    '{status}',\n")
            f.write(f"    'OPERATIONAL',\n")
            f.write(f"    NOW(),\n")
            f.write(f"    NOW()\n")
            f.write(f");\n\n")
            
            restaurant_count += 1
    
    print(f"    [✓] Сгенерировано: {restaurant_count} ресторанов")
    print(f"    [✓] Файл: {restaurants_sql.name}")
    
    # === 2. БЛЮДА ===
    print("\n[2/3] Генерация INSERT для блюд...")
    
    all_dishes = {}  # name -> dish data
    
    for rest in restaurants:
        menu = rest.get("menu", [])
        for dish in menu:
            name = dish.get("name", "").strip()
            if name and name not in all_dishes:
                all_dishes[name] = dish
    
    with open(dishes_sql, "w", encoding="utf-8") as f:
        f.write("-- Блюда из меню Wolt (Шымкент)\n")
        f.write(f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"-- Total: {len(all_dishes)} unique dishes\n\n")
        
        for dish_name, dish_data in all_dishes.items():
            description = dish_data.get("description", "")
            category = dish_data.get("category", "")
            price = dish_data.get("price", 0)
            
            f.write(f"INSERT INTO dishes (name, description, category, average_price, created_at, updated_at)\n")
            f.write(f"VALUES (\n")
            f.write(f"    '{sql_escape(dish_name)}',\n")
            f.write(f"    '{sql_escape(description)}',\n")
            f.write(f"    '{sql_escape(category)}',\n")
            f.write(f"    {sql_number(price)},\n")
            f.write(f"    NOW(),\n")
            f.write(f"    NOW()\n")
            f.write(f");\n\n")
            
            dish_count += 1
    
    print(f"    [✓] Сгенерировано: {dish_count} уникальных блюд")
    print(f"    [✓] Файл: {dishes_sql.name}")
    
    # === 3. СВЯЗИ РЕСТОРАН-БЛЮДО ===
    print("\n[3/3] Генерация связей ресторан-блюдо...")
    
    with open(restaurant_dishes_sql, "w", encoding="utf-8") as f:
        f.write("-- Связи ресторанов и блюд (Шымкент)\n")
        f.write(f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for rest in restaurants:
            wolt_data = rest.get("wolt_data", {})
            name = wolt_data.get("name", "")
            menu = rest.get("menu", [])
            
            if not menu:
                continue
            
            f.write(f"-- Ресторан: {name} ({len(menu)} блюд)\n")
            
            for dish in menu:
                dish_name = dish.get("name", "").strip()
                price = dish.get("price", 0)
                
                if not dish_name:
                    continue
                
                # Используем подзапросы для получения ID
                f.write(f"INSERT INTO restaurant_dishes (restaurant_id, dish_id, price, created_at, updated_at)\n")
                f.write(f"SELECT r.id, d.id, {sql_number(price)}, NOW(), NOW()\n")
                f.write(f"FROM restaurants r, dishes d\n")
                f.write(f"WHERE r.name = '{sql_escape(name)}'\n")
                f.write(f"  AND d.name = '{sql_escape(dish_name)}'\n")
                f.write(f"LIMIT 1;\n\n")
                
                link_count += 1
    
    print(f"    [✓] Сгенерировано: {link_count} связей")
    print(f"    [✓] Файл: {restaurant_dishes_sql.name}")
    
    # ИТОГОВАЯ СТАТИСТИКА
    print("\n" + "=" * 80)
    print("РЕЗУЛЬТАТ")
    print("=" * 80)
    print(f"Рестораны: {restaurant_count}")
    print(f"Блюда: {dish_count}")
    print(f"Связи: {link_count}")
    print(f"\nПапка: {output_dir.name}")
    print("=" * 80)
    
    print("\n[NEXT] Импортируйте SQL файлы в базу в порядке:")
    print(f"  1. {restaurants_sql.name}")
    print(f"  2. {dishes_sql.name}")
    print(f"  3. {restaurant_dishes_sql.name}")


if __name__ == "__main__":
    generate_sql()
