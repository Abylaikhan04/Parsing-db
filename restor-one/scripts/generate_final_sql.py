"""
Генератор SQL для импорта 343 ресторанов + 12558 блюд в базу данных
"""

import json
from pathlib import Path
from datetime import datetime

def escape_sql(text):
    """Экранирует строку для SQL"""
    if not text:
        return ""
    return text.replace("'", "''").replace("\\", "\\\\")

def generate_sql():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # Загружаем данные
    print("[*] Загружаем данные...")
    
    # Все 343 ресторана из 2GIS
    with open(exports_dir / "2gis_almaty_restaurants.json", "r", encoding="utf-8") as f:
        all_restaurants = json.load(f)
    print(f"    Всего ресторанов: {len(all_restaurants)}")
    
    # 91 ресторан с меню
    with open(exports_dir / "2gis_with_menus_final.json", "r", encoding="utf-8") as f:
        restaurants_with_menus = json.load(f)
    print(f"    Ресторанов с меню: {len(restaurants_with_menus)}")
    
    # Создаем индекс ресторанов с меню по 2GIS ID
    menu_index = {}
    for r in restaurants_with_menus:
        gis_id = r["gis_restaurant"]["two_gis_id"]
        menu_index[gis_id] = r["menu"]
    
    print(f"    Всего блюд: {sum(len(m) for m in menu_index.values())}")
    
    # Генерируем SQL
    output_dir = exports_dir / "final_import"
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # ===== 1. SQL для ресторанов =====
    restaurants_file = output_dir / f"01_restaurants_{timestamp}.sql"
    print(f"\n[*] Генерируем SQL для ресторанов...")
    
    with open(restaurants_file, "w", encoding="utf-8") as f:
        f.write("-- Импорт 343 ресторанов Алматы из 2GIS\n")
        f.write(f"-- Сгенерировано: {datetime.now()}\n\n")
        
        for i, rest in enumerate(all_restaurants, start=1):
            name = escape_sql(rest["name"])
            address = escape_sql(rest["address"])
            lat = rest["latitude"] or 0
            lon = rest["longitude"] or 0
            phone = escape_sql(rest.get("phone", "") or "")
            rating = rest.get("rating") or 0
            two_gis_id = rest["two_gis_id"]
            
            # Определяем есть ли меню
            has_menu = 1 if two_gis_id in menu_index else 0
            
            # Используем поля из существующей структуры базы
            # Если img_url отсутствует - уберите его из списка полей
            sql = f"""INSERT INTO `restaurants` 
(`name`, `address`, `phone`, `rating`, `latitude`, `longitude`, `cuisines`, `two_gis_id`, `status`, `business_status`) 
VALUES 
('{name}', '{address}', '{phone}', {rating}, {lat}, {lon}, '', '{two_gis_id}', 'active', 'active');
"""
            f.write(sql)
    
    print(f"[SAVE] {restaurants_file}")
    print(f"    SQL строк: {len(all_restaurants)}")
    
    # ===== 2. SQL для блюд =====
    dishes_file = output_dir / f"02_dishes_{timestamp}.sql"
    print(f"\n[*] Генерируем SQL для блюд...")
    
    with open(dishes_file, "w", encoding="utf-8") as f:
        f.write("-- Импорт блюд для ресторанов\n")
        f.write(f"-- Сгенерировано: {datetime.now()}\n\n")
        
        total_dishes = 0
        
        for i, rest in enumerate(all_restaurants, start=1):
            two_gis_id = rest["two_gis_id"]
            
            if two_gis_id not in menu_index:
                continue
            
            rest_name = escape_sql(rest["name"])
            menu = menu_index[two_gis_id]
            
            f.write(f"\n-- Ресторан: {rest_name} ({len(menu)} блюд)\n")
            
            for dish in menu:
                dish_name = escape_sql(dish["name"])
                price = dish.get("price", 0)
                description = escape_sql(dish.get("description", ""))
                category = escape_sql(dish.get("category", ""))
                
                # Преобразуем относительный URL в полный (Яндекс.Еда CDN)
                image_url = dish.get("image", "")
                if image_url and image_url.startswith("/images/"):
                    # Формат: https://eda.yandex/images/.../{w}x{h}.jpeg
                    # Используем стандартный размер 1200x800
                    image_url = f"https://eda.yandex{image_url}".replace("{w}x{h}", "1200x800")
                image_url = escape_sql(image_url)
                
                # Находим restaurant_id из базы через two_gis_id
                sql = f"""INSERT INTO `dishes` 
(`restaurant_id`, `name`, `price`, `description`, `category`, `image_url`) 
SELECT `id`, '{dish_name}', {price}, '{description}', '{category}', '{image_url}' 
FROM `restaurants` 
WHERE `two_gis_id` = '{two_gis_id}' 
LIMIT 1;
"""
                f.write(sql)
                total_dishes += 1
    
    print(f"[SAVE] {dishes_file}")
    print(f"    SQL строк: {total_dishes}")
    
    # ===== 3. SQL для restaurant_dishes (связи) =====
    restaurant_dishes_file = output_dir / f"03_restaurant_dishes_{timestamp}.sql"
    print(f"\n[*] Генерируем SQL для связей restaurant_dishes...")
    
    with open(restaurant_dishes_file, "w", encoding="utf-8") as f:
        f.write("-- Импорт связей ресторанов и блюд\n")
        f.write(f"-- Сгенерировано: {datetime.now()}\n\n")
        
        total_links = 0
        
        for i, rest in enumerate(all_restaurants, start=1):
            two_gis_id = rest["two_gis_id"]
            
            if two_gis_id not in menu_index:
                continue
            
            rest_name = escape_sql(rest["name"])
            menu = menu_index[two_gis_id]
            
            f.write(f"\n-- Ресторан: {rest_name} ({len(menu)} связей)\n")
            
            for dish in menu:
                dish_name = escape_sql(dish["name"])
                
                # Создаем связь restaurant_id <-> dish_id
                sql = f"""INSERT INTO `restaurant_dishes` 
(`restaurant_id`, `dish_id`) 
SELECT r.id, d.id 
FROM `restaurants` r, `dishes` d 
WHERE r.two_gis_id = '{two_gis_id}' 
AND d.name = '{dish_name}' 
AND d.restaurant_id = r.id 
LIMIT 1;
"""
                f.write(sql)
                total_links += 1
    
    print(f"[SAVE] {restaurant_dishes_file}")
    print(f"    SQL строк: {total_links}")
    
    # ===== 4. Сводная статистика =====
    summary_file = output_dir / f"00_IMPORT_INFO_{timestamp}.txt"
    with open(summary_file, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("ИМПОРТ РЕСТОРАНОВ И БЛЮД АЛМАТЫ\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Дата генерации: {datetime.now()}\n")
        f.write(f"Источник данных: 2GIS API + Яндекс.Еда API\n\n")
        
        f.write("СТАТИСТИКА:\n")
        f.write("-" * 80 + "\n")
        f.write(f"Всего ресторанов: {len(all_restaurants)}\n")
        f.write(f"Ресторанов с меню: {len(menu_index)}\n")
        f.write(f"Ресторанов без меню: {len(all_restaurants) - len(menu_index)}\n")
        f.write(f"Всего блюд: {total_dishes}\n")
        f.write(f"Среднее блюд на ресторан: {total_dishes / len(menu_index):.1f}\n\n")
        
        f.write("ДАННЫЕ РЕСТОРАНОВ:\n")
        f.write("-" * 80 + "\n")
        f.write(f"✅ Название (name)\n")
        f.write(f"✅ Адрес (address)\n")
        f.write(f"✅ Координаты (latitude, longitude)\n")
        f.write(f"❌ Телефон (phone) - не доступен через API\n")
        f.write(f"❌ Рейтинг (rating) - не доступен через API\n\n")
        
        f.write("ПОРЯДОК ИМПОРТА:\n")
        f.write("-" * 80 + "\n")
        f.write(f"1. {restaurants_file.name}\n")
        f.write(f"2. {dishes_file.name}\n")
        f.write(f"3. {restaurant_dishes_file.name}\n\n")
        
        f.write("ПРИМЕЧАНИЕ:\n")
        f.write("-" * 80 + "\n")
        f.write("После импорта ресторанов, их ID будут автоматически назначены.\n")
        f.write("SQL для блюд использует two_gis_id для связи с ресторанами.\n")
        f.write("SQL для restaurant_dishes создает связи между ресторанами и блюдами.\n")
        f.write("Убедитесь что в таблице restaurants есть поле two_gis_id!\n")
    
    print(f"[SAVE] {summary_file}")
    
    print("\n" + "=" * 80)
    print("[ИТОГО] Генерация SQL завершена!")
    print(f"    Папка: {output_dir}")
    print(f"    Файлов: 4")
    print(f"    Ресторанов: {len(all_restaurants)}")
    print(f"    Блюд: {total_dishes}")
    print(f"    Связей: {total_links}")

if __name__ == "__main__":
    generate_sql()
