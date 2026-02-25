"""
Генератор SQL для Алматы по образцу Шымкента
С дедупликацией блюд и правильной структурой
"""
import json
import re
from datetime import datetime
from pathlib import Path

# ============================================================================
# КОНСТАНТЫ ID ДЛЯ АЛМАТЫ
# ============================================================================
START_RESTAURANT_ID = 1           # Алматы - первый город
START_DISH_ID = 1                 # Алматы - первые блюда
START_RESTAURANT_DISHES_ID = 1    # Алматы - первые связи

# ============================================================================
# ПУТИ К ФАЙЛАМ
# ============================================================================
MENUS_FILE = Path("almaty_menus_progress.json")
OUTPUT_DIR = Path("exports")

def clean_string(text):
    """Очистка строки для SQL"""
    if not text:
        return ""
    text = str(text).strip()
    text = text.replace("'", "''")  # Экранирование одинарных кавычек
    text = text.replace("\\", "\\\\")  # Экранирование обратных слешей
    text = text.replace("\n", " ")  # Убираем переносы строк
    text = text.replace("\r", " ")
    return text

def normalize_dish_name(name):
    """Нормализация названия блюда для дедупликации"""
    name = str(name).lower().strip()
    # Убираем лишние пробелы
    name = re.sub(r'\s+', ' ', name)
    return name

def parse_price(price_value):
    """Парсинг цены"""
    if price_value is None:
        return 0
    
    if isinstance(price_value, (int, float)):
        return float(price_value)
    
    # Если строка
    price_str = str(price_value).strip()
    price_str = re.sub(r'[^\d.]', '', price_str)
    
    try:
        return float(price_str) if price_str else 0
    except:
        return 0

def generate_sql_files():
    """Главная функция генерации SQL"""
    
    print("="*70)
    print("ГЕНЕРАТОР SQL ДЛЯ АЛМАТЫ (по образцу Шымкента)")
    print("="*70)
    
    # Загрузка данных
    print(f"\nЗагрузка данных из: {MENUS_FILE}")
    with open(MENUS_FILE, 'r', encoding='utf-8') as f:
        restaurants_data = json.load(f)
    
    print(f"Загружено ресторанов: {len(restaurants_data)}")
    
    # Фильтруем только рестораны с меню
    restaurants_with_menu = [r for r in restaurants_data if len(r.get('menu', [])) > 0]
    print(f"Ресторанов с меню: {len(restaurants_with_menu)}")
    
    if not restaurants_with_menu:
        print("❌ Нет ресторанов с меню! Дождитесь завершения парсинга.")
        return
    
    # Создаём директорию для экспорта
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_dir = OUTPUT_DIR / f"almaty_full_import_{timestamp}"
    export_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nДиректория экспорта: {export_dir}")
    
    # ========================================================================
    # ФАЙЛ 1: РЕСТОРАНЫ
    # ========================================================================
    print("\n" + "="*70)
    print("ГЕНЕРАЦИЯ 01_restaurants_almaty.sql")
    print("="*70)
    
    restaurants_sql = ""
    restaurants_sql += "-- РЕСТОРАНЫ АЛМАТЫ\n"
    restaurants_sql += f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    restaurants_sql += f"-- Всего ресторанов: {len(restaurants_with_menu)}\n\n"
    
    restaurant_id_map = {}  # slug -> id
    current_restaurant_id = START_RESTAURANT_ID
    
    for idx, restaurant in enumerate(restaurants_with_menu):
        name = clean_string(restaurant.get('name', ''))
        address = clean_string(restaurant.get('address', ''))
        phone = clean_string(restaurant.get('phone', ''))
        
        # Координаты
        lat = restaurant.get('latitude', 0) or 0
        lon = restaurant.get('longitude', 0) or 0
        
        # Рейтинг
        rating = restaurant.get('rating', 0) or 0
        if isinstance(rating, dict):
            rating = rating.get('score', 0) or 0
        
        # Кухни
        cuisines = restaurant.get('cuisines', [])
        if isinstance(cuisines, list):
            cuisines_str = clean_string(', '.join(cuisines[:3]))
        else:
            cuisines_str = clean_string(str(cuisines))
        
        # Изображение
        img_url = clean_string(restaurant.get('image_url', ''))
        
        # Slug для маппинга
        slug = restaurant.get('slug', f"restaurant_{current_restaurant_id}")
        restaurant_id_map[slug] = current_restaurant_id
        
        # Заполняем ВСЕ поля из структуры БД
        restaurants_sql += f"INSERT INTO restaurants ("
        restaurants_sql += f"id, name, address, city, phone, type, cuisines, rating, "
        restaurants_sql += f"latitude, longitude, img_url, is_open, status, business_status, "
        restaurants_sql += f"two_gis_id, created_at"
        restaurants_sql += f") VALUES ("
        restaurants_sql += f"{current_restaurant_id}, '{name}', '{address}', 'Almaty', "
        restaurants_sql += f"'{phone}', NULL, '{cuisines_str}', {rating}, "
        restaurants_sql += f"{lat}, {lon}, '{img_url}', 1, 'active', 'active', "
        restaurants_sql += f"NULL, NOW()"
        restaurants_sql += f");\n"
        
        current_restaurant_id += 1
    
    # Сохраняем файл ресторанов
    restaurants_file = export_dir / "01_restaurants_almaty.sql"
    with open(restaurants_file, 'w', encoding='utf-8') as f:
        f.write(restaurants_sql)
    
    print(f"✅ Создано ресторанов: {len(restaurants_with_menu)}")
    print(f"📄 Файл: {restaurants_file}")
    print(f"📊 Размер: {restaurants_file.stat().st_size / 1024:.1f} KB")
    
    # ========================================================================
    # ДЕДУПЛИКАЦИЯ БЛЮД
    # ========================================================================
    print("\n" + "="*70)
    print("ДЕДУПЛИКАЦИЯ БЛЮД")
    print("="*70)
    
    dish_map = {}  # normalized_name -> dish_data
    next_dish_id = START_DISH_ID
    restaurant_dishes = []  # Список связей
    next_rd_id = START_RESTAURANT_DISHES_ID
    
    total_menu_items = 0
    
    for restaurant in restaurants_with_menu:
        slug = restaurant.get('slug', '')
        restaurant_id = restaurant_id_map.get(slug)
        
        if not restaurant_id:
            continue
        
        menu = restaurant.get('menu', [])
        
        for menu_item in menu:
            total_menu_items += 1
            
            dish_name = menu_item.get('name', '').strip()
            if not dish_name:
                continue
            
            # Нормализуем название для дедупликации
            normalized_name = normalize_dish_name(dish_name)
            
            # Проверяем, есть ли уже такое блюдо
            if normalized_name not in dish_map:
                # Новое уникальное блюдо
                price = parse_price(menu_item.get('price', 0))
                description = clean_string(menu_item.get('description', ''))
                image_url = clean_string(menu_item.get('image_url', ''))
                category = clean_string(menu_item.get('category', ''))
                
                # cuisines берём из ресторана
                cuisines_list = restaurant.get('cuisines', [])
                if isinstance(cuisines_list, list) and cuisines_list:
                    cuisines_str = clean_string(cuisines_list[0])
                else:
                    cuisines_str = ''
                
                dish_map[normalized_name] = {
                    'id': next_dish_id,
                    'name': clean_string(dish_name),
                    'price': price,
                    'description': description,
                    'image_url': image_url,
                    'category': category,
                    'cuisines': cuisines_str
                }
                next_dish_id += 1
            
            # Создаём связь ресторан-блюдо (ВСЕГДА, даже для дубликатов)
            restaurant_dishes.append({
                'id': next_rd_id,
                'restaurant_id': restaurant_id,
                'dish_id': dish_map[normalized_name]['id']
            })
            next_rd_id += 1
    
    unique_dishes = len(dish_map)
    print(f"📊 Всего позиций меню: {total_menu_items}")
    print(f"✨ Уникальных блюд: {unique_dishes}")
    print(f"🔗 Связей (restaurant_dishes): {len(restaurant_dishes)}")
    print(f"📈 Дедупликация: {total_menu_items - unique_dishes} дубликатов удалено")
    
    # ========================================================================
    # ФАЙЛ 2: БЛЮДА
    # ========================================================================
    print("\n" + "="*70)
    print("ГЕНЕРАЦИЯ 02_dishes_almaty.sql")
    print("="*70)
    
    dishes_sql = ""
    dishes_sql += "-- БЛЮДА АЛМАТЫ\n"
    dishes_sql += f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    dishes_sql += f"-- Всего блюд: {unique_dishes}\n\n"
    
    for dish_data in dish_map.values():
        name = dish_data['name']
        description = dish_data['description']
        image_url = dish_data['image_url']
        price = dish_data['price']
        category = dish_data.get('category', '')
        cuisines = dish_data.get('cuisines', '')
        dish_id = dish_data['id']
        
        # Заполняем ВСЕ поля из структуры БД
        category_val = f"'{category}'" if category else "NULL"
        cuisines_val = f"'{cuisines}'" if cuisines else "NULL"
        
        dishes_sql += f"INSERT INTO dishes ("
        dishes_sql += f"id, city, name, category, cuisines, price, "
        dishes_sql += f"ingredients, description, image_url, created_at"
        dishes_sql += f") VALUES ("
        dishes_sql += f"{dish_id}, 'Almaty', '{name}', "
        dishes_sql += f"{category_val}, {cuisines_val}, {price}, "
        dishes_sql += f"NULL, '{description}', '{image_url}', NOW()"
        dishes_sql += f");\n"
    
    # Сохраняем файл блюд
    dishes_file = export_dir / "02_dishes_almaty.sql"
    with open(dishes_file, 'w', encoding='utf-8') as f:
        f.write(dishes_sql)
    
    print(f"✅ Создано уникальных блюд: {unique_dishes}")
    print(f"📄 Файл: {dishes_file}")
    print(f"📊 Размер: {dishes_file.stat().st_size / 1024:.1f} KB")
    
    # ========================================================================
    # ФАЙЛ 3: СВЯЗИ РЕСТОРАНЫ-БЛЮДА
    # ========================================================================
    print("\n" + "="*70)
    print("ГЕНЕРАЦИЯ 03_restaurant_dishes_almaty.sql")
    print("="*70)
    
    rd_sql = ""
    rd_sql += "-- СВЯЗИ РЕСТОРАНЫ-БЛЮДА АЛМАТЫ\n"
    rd_sql += f"-- Сгенерировано: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    rd_sql += f"-- Всего связей: {len(restaurant_dishes)}\n\n"
    
    for item in restaurant_dishes:
        rd_sql += f"INSERT INTO restaurant_dishes (id, restaurant_id, city, dish_id) VALUES "
        rd_sql += f"({item['id']}, {item['restaurant_id']}, 'Almaty', {item['dish_id']});\n"
    
    # Сохраняем файл связей
    rd_file = export_dir / "03_restaurant_dishes_almaty.sql"
    with open(rd_file, 'w', encoding='utf-8') as f:
        f.write(rd_sql)
    
    print(f"✅ Создано связей: {len(restaurant_dishes)}")
    print(f"📄 Файл: {rd_file}")
    print(f"📊 Размер: {rd_file.stat().st_size / 1024:.1f} KB")
    
    # ========================================================================
    # ИТОГОВАЯ СТАТИСТИКА
    # ========================================================================
    print("\n" + "="*70)
    print("✅ SQL ФАЙЛЫ УСПЕШНО СГЕНЕРИРОВАНЫ")
    print("="*70)
    print(f"\n📁 Директория: {export_dir}\n")
    print(f"📊 СТАТИСТИКА:")
    print(f"   • Ресторанов: {len(restaurants_with_menu)}")
    print(f"   • Уникальных блюд: {unique_dishes}")
    print(f"   • Всего позиций меню: {total_menu_items}")
    print(f"   • Связей: {len(restaurant_dishes)}")
    print(f"   • Дедупликация: {((total_menu_items - unique_dishes) / total_menu_items * 100):.1f}%")
    print(f"\n📄 ФАЙЛЫ:")
    print(f"   1. {restaurants_file.name} ({restaurants_file.stat().st_size / 1024:.1f} KB)")
    print(f"   2. {dishes_file.name} ({dishes_file.stat().st_size / 1024:.1f} KB)")
    print(f"   3. {rd_file.name} ({rd_file.stat().st_size / 1024:.1f} KB)")
    print("\n" + "="*70)
    print("ПОРЯДОК ИМПОРТА В phpMyAdmin:")
    print("="*70)
    print("1️⃣  01_restaurants_almaty.sql")
    print("2️⃣  02_dishes_almaty.sql")
    print("3️⃣  03_restaurant_dishes_almaty.sql")
    print("="*70)

if __name__ == "__main__":
    try:
        generate_sql_files()
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
