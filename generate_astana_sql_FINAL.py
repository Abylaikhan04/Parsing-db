"""
ГЕНЕРАЦИЯ SQL ДЛЯ АСТАНЫ - ФИНАЛЬНАЯ ВЕРСИЯ
Создает 3 SQL файла для импорта в базу данных
"""
import json
import os

# ID RANGES - продолжаем после Алмата
RESTAURANT_ID_START = 2445
DISH_ID_START = 152950
INTEGRATION_ID_START = 150785

def transliterate(text):
    """Транслитерация кириллицы в латиницу для URL"""
    if not text:
        return ''
    
    cyrillic_to_latin = {
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
        'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Е': 'E', 'Ё': 'Yo',
        'Ж': 'Zh', 'З': 'Z', 'И': 'I', 'Й': 'Y', 'К': 'K', 'Л': 'L', 'М': 'M',
        'Н': 'N', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'У': 'U',
        'Ф': 'F', 'Х': 'H', 'Ц': 'Ts', 'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Sch',
        'Ъ': '', 'Ы': 'Y', 'Ь': '', 'Э': 'E', 'Ю': 'Yu', 'Я': 'Ya',
        ' ': '_', '/': '_', '\\': '_', '"': '', "'": '', '?': '', '!': '',
        '#': '', '%': '', '&': '', '+': '', ',': '', '.': '', ':': '',
        ';': '', '=': '', '@': '', '[': '', ']': '', '(': '', ')': '',
    }
    
    result = ''
    for char in text:
        result += cyrillic_to_latin.get(char, char if char.isalnum() else '_')
    
    # Убираем повторяющиеся подчеркивания
    while '__' in result:
        result = result.replace('__', '_')
    
    return result.strip('_').lower()

def escape_sql_string(s):
    """Экранирование спецсимволов для SQL"""
    if s is None:
        return 'NULL'
    s = str(s)
    s = s.replace("'", "''")
    s = s.replace('\\', '\\\\')
    return f"'{s}'"

def generate_sql_files():
    print("="*70)
    print("ГЕНЕРАЦИЯ SQL ФАЙЛОВ ДЛЯ АСТАНЫ")
    print("="*70)
    
    # Загрузка данных
    with open('astana_menus_WITH_PRICES.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Загружено ресторанов: {len(restaurants)}")
    
    # Создание папки для экспорта
    export_dir = 'exports/astana_sql_FINAL'
    os.makedirs(export_dir, exist_ok=True)
    
    # Файлы
    restaurants_file = os.path.join(export_dir, '01_restaurants_astana.sql')
    dishes_file = os.path.join(export_dir, '02_dishes_astana.sql')
    integration_file = os.path.join(export_dir, '03_restaurant_dishes_astana.sql')
    
    restaurant_id = RESTAURANT_ID_START
    dish_id = DISH_ID_START
    integration_id = INTEGRATION_ID_START
    
    total_dishes = 0
    restaurants_with_menu = 0
    dishes_with_prices = 0
    
    # 1. РЕСТОРАНЫ
    print("\n📝 Генерация restaurants...")
    with open(restaurants_file, 'w', encoding='utf-8') as f:
        f.write("-- АСТАНА: Рестораны\n")
        f.write("-- Начальный ID: " + str(RESTAURANT_ID_START) + "\n\n")
        
        for restaurant in restaurants:
            name = restaurant.get('name', 'Unknown')
            address = restaurant.get('address', '')
            
            # Рейтинг
            rating_data = restaurant.get('rating', {})
            if isinstance(rating_data, dict):
                rating = rating_data.get('score', 0)
            else:
                rating = rating_data if rating_data else 0
            
            # Координаты
            lat = restaurant.get('latitude', 0)
            lon = restaurant.get('longitude', 0)
            
            # Photo URL (колонка называется img_url)
            img_url = restaurant.get('photo_url', '')
            if not img_url:
                translit_name = transliterate(name)
                img_url = f'/images/restaurants_astana/{translit_name}_{restaurant_id}.jpg'
            
            sql = f"""INSERT INTO restaurants (id, name, address, city, rating, latitude, longitude, lat, lon, img_url, created_at)
VALUES ({restaurant_id}, {escape_sql_string(name)}, {escape_sql_string(address)}, 'Astana', {rating}, {lat}, {lon}, {lat}, {lon}, {escape_sql_string(img_url)}, NOW());

"""
            f.write(sql)
            
            restaurant['_db_id'] = restaurant_id
            restaurant_id += 1
    
    print(f"✅ Создано ресторанов: {len(restaurants)}")
    
    # 2. БЛЮДА
    print("\n📝 Генерация dishes...")
    with open(dishes_file, 'w', encoding='utf-8') as f:
        f.write("-- АСТАНА: Блюда\n")
        f.write("-- Начальный ID: " + str(DISH_ID_START) + "\n\n")
        
        for restaurant in restaurants:
            menu = restaurant.get('menu', [])
            
            if not menu:
                continue
            
            restaurants_with_menu += 1
            
            for dish_data in menu:
                dish_name = dish_data.get('name', 'Unknown')
                price = dish_data.get('price', 0)
                description = dish_data.get('description', '')
                image_url = dish_data.get('image_url', '')
                
                if price > 0:
                    dishes_with_prices += 1
                
                sql = f"""INSERT INTO dishes (id, restaurant_id, city, name, price, description, image_url, created_at)
VALUES ({dish_id}, NULL, 'Astana', {escape_sql_string(dish_name)}, {price}, {escape_sql_string(description)}, {escape_sql_string(image_url)}, NOW());

"""
                f.write(sql)
                
                dish_data['_db_id'] = dish_id
                dish_id += 1
                total_dishes += 1
    
    print(f"✅ Создано блюд: {total_dishes}")
    print(f"   С ценами: {dishes_with_prices} ({dishes_with_prices/total_dishes*100:.1f}%)")
    
    # 3. ИНТЕГРАЦИЯ
    print("\n📝 Генерация restaurant_dishes...")
    with open(integration_file, 'w', encoding='utf-8') as f:
        f.write("-- АСТАНА: Связь ресторан-блюдо\n")
        f.write("-- Начальный ID: " + str(INTEGRATION_ID_START) + "\n\n")
        
        for restaurant in restaurants:
            restaurant_db_id = restaurant.get('_db_id')
            menu = restaurant.get('menu', [])
            
            for dish_data in menu:
                dish_db_id = dish_data.get('_db_id')
                
                if restaurant_db_id and dish_db_id:
                    sql = f"""INSERT INTO restaurant_dishes (id, restaurant_id, city, dish_id)
VALUES ({integration_id}, {restaurant_db_id}, 'Astana', {dish_db_id});

"""
                    f.write(sql)
                    integration_id += 1
    
    print(f"✅ Создано связей: {integration_id - INTEGRATION_ID_START}")
    
    # ИТОГОВАЯ СТАТИСТИКА
    print("\n" + "="*70)
    print("ГЕНЕРАЦИЯ ЗАВЕРШЕНА!")
    print("="*70)
    print(f"📁 Папка: {export_dir}")
    print(f"\n📊 СТАТИСТИКА:")
    print(f"   Ресторанов: {len(restaurants)}")
    print(f"   Ресторанов с меню: {restaurants_with_menu}")
    print(f"   Блюд: {total_dishes}")
    print(f"   Блюд с ценами: {dishes_with_prices} ({dishes_with_prices/total_dishes*100:.1f}%)")
    print(f"   Интеграций: {integration_id - INTEGRATION_ID_START}")
    print(f"\n🔢 ID RANGES:")
    print(f"   Restaurants: {RESTAURANT_ID_START} - {restaurant_id - 1}")
    print(f"   Dishes: {DISH_ID_START} - {dish_id - 1}")
    print(f"   Integrations: {INTEGRATION_ID_START} - {integration_id - 1}")
    print("\n📄 ФАЙЛЫ:")
    print(f"   1. {restaurants_file}")
    print(f"   2. {dishes_file}")
    print(f"   3. {integration_file}")
    print("="*70)
    
    # Создаем README
    readme_file = os.path.join(export_dir, 'README.txt')
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write("ПОРЯДОК ИМПОРТА В БАЗУ ДАННЫХ:\n\n")
        f.write("1. 01_restaurants_astana.sql\n")
        f.write("2. 02_dishes_astana.sql\n")
        f.write("3. 03_restaurant_dishes_astana.sql\n\n")
        f.write("ВАЖНО: Импортировать строго в этом порядке!\n\n")
        f.write(f"ID RANGES:\n")
        f.write(f"  Restaurants: {RESTAURANT_ID_START} - {restaurant_id - 1}\n")
        f.write(f"  Dishes: {DISH_ID_START} - {dish_id - 1}\n")
        f.write(f"  Integrations: {INTEGRATION_ID_START} - {integration_id - 1}\n")
    
    print(f"\n📖 Создан README: {readme_file}")
    print("\n🎉 ГОТОВО К ИМПОРТУ!")

if __name__ == '__main__':
    generate_sql_files()
