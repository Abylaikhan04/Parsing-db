#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ГЕНЕРАЦИЯ SQL ДЛЯ АСТАНЫ
Использует файлы: astana_wolt_restaurants_CORRECT.json и astana_menus_selenium.json
Создаёт 3 файла: рестораны, блюда и интеграции restaurant_dishes
"""

import json
import os
from datetime import datetime

# JSON файлы
RESTAURANTS_JSON = 'astana_wolt_restaurants_CORRECT.json'
MENUS_JSON = 'astana_menus_selenium.json'

# ID смещения (после Алматы)
# Из базы данных:
# - restaurants последний ID: 2444
# - dishes последний ID: 152949
# - restaurant_dishes последний ID: 150784
RESTAURANT_ID_START = 2445      # Начинаем после 2444
DISH_ID_START = 152950          # Начинаем после 152949
INTEGRATION_ID_START = 150785   # Начинаем после 150784

# Выходные SQL файлы
OUTPUT_DIR = 'exports/astana_sql'
os.makedirs(OUTPUT_DIR, exist_ok=True)

RESTAURANTS_SQL = os.path.join(OUTPUT_DIR, '01_restaurants_astana.sql')
DISHES_SQL = os.path.join(OUTPUT_DIR, '02_dishes_astana.sql')
RESTAURANT_DISHES_SQL = os.path.join(OUTPUT_DIR, '03_restaurant_dishes_astana.sql')

BATCH_SIZE = 1000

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
    value = value.replace("'", "\\'")
    value = value.replace('"', '\\"')
    value = value.replace("\n", "\\n")
    value = value.replace("\r", "\\r")
    value = value.replace("\t", "\\t")
    return f"'{value}'"

def transliterate(text):
    """Транслитерация кириллицы в латиницу"""
    translit_map = {
        'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Е': 'E', 'Ё': 'Yo',
        'Ж': 'Zh', 'З': 'Z', 'И': 'I', 'Й': 'Y', 'К': 'K', 'Л': 'L', 'М': 'M',
        'Н': 'N', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'У': 'U',
        'Ф': 'F', 'Х': 'Kh', 'Ц': 'Ts', 'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Shch',
        'Ъ': '', 'Ы': 'Y', 'Ь': '', 'Э': 'E', 'Ю': 'Yu', 'Я': 'Ya',
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
        'Ә': 'A', 'ә': 'a', 'Ғ': 'G', 'ғ': 'g', 'Қ': 'K', 'қ': 'k',
        'Ң': 'N', 'ң': 'n', 'Ө': 'O', 'ө': 'o', 'Ұ': 'U', 'ұ': 'u',
        'Ү': 'U', 'ү': 'u', 'Һ': 'H', 'һ': 'h', 'І': 'I', 'і': 'i'
    }
    result = ''
    for char in text:
        result += translit_map.get(char, char)
    return result

def generate_photo_url(name, restaurant_id):
    """Генерация URL фото ресторана"""
    if not name:
        return f'/images/restaurants_astana/restaurant_{restaurant_id}.jpg'
    
    # Транслитерация
    transliterated = transliterate(name)
    
    # Очистка: только буквы, цифры, пробелы
    cleaned = ''.join(c if c.isalnum() or c.isspace() else '' for c in transliterated)
    cleaned = cleaned.strip().lower()
    cleaned = '_'.join(cleaned.split())
    
    if not cleaned:
        cleaned = f'restaurant_{restaurant_id}'
    
    # Ограничиваем длину
    if len(cleaned) > 50:
        cleaned = cleaned[:50]
    
    return f'/images/restaurants_astana/{cleaned}_{restaurant_id}.jpg'

print("=" * 70)
print("ГЕНЕРАЦИЯ SQL ДЛЯ АСТАНЫ")
print("=" * 70)

# Загружаем рестораны
print("\n📖 Читаю рестораны Астаны...")
with open(RESTAURANTS_JSON, 'r', encoding='utf-8') as f:
    restaurants = json.load(f)
print(f"   ✅ Загружено: {len(restaurants)} ресторанов")

# Загружаем меню
print("📖 Читаю меню с блюдами...")
with open(MENUS_JSON, 'r', encoding='utf-8') as f:
    menus = json.load(f)

# Считаем только спаршенные рестораны
parsed_menus = [m for m in menus if m.get('menu_parsed', False)]
print(f"   ✅ Загружено: {len(parsed_menus)} ресторанов с меню (из {len(menus)})")

# Создаём маппинг slug → restaurant_id
print("\n🔗 Создаю маппинг slug → restaurant_id...")
slug_to_id = {}
for idx, restaurant in enumerate(restaurants, start=RESTAURANT_ID_START):
    slug = restaurant.get('slug', '')
    slug_to_id[slug] = idx
print(f"   ✅ Маппинг создан: {len(slug_to_id)} ресторанов (ID {RESTAURANT_ID_START}-{RESTAURANT_ID_START + len(restaurants) - 1})")

# Генерируем SQL для ресторанов
print("\n📝 Генерирую SQL для ресторанов...")
with open(RESTAURANTS_SQL, 'w', encoding='utf-8') as f:
    f.write("-- Рестораны Астаны\n")
    f.write(f"-- Всего: {len(restaurants)}\n")
    f.write(f"-- ID диапазон: {RESTAURANT_ID_START}-{RESTAURANT_ID_START + len(restaurants) - 1}\n\n")
    
    for i in range(0, len(restaurants), BATCH_SIZE):
        batch = restaurants[i:i+BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        total_batches = (len(restaurants) + BATCH_SIZE - 1) // BATCH_SIZE
        
        f.write(f"-- Батч {batch_num}/{total_batches}\n")
        f.write("INSERT INTO `restaurants` (`id`, `name`, `address`, `city`, `phone`, `type`, `cuisines`, `rating`, `latitude`, `longitude`, `img_url`, `is_open`, `status`, `business_status`, `created_at`) VALUES\n")
        
        for j, restaurant in enumerate(batch):
            restaurant_id = RESTAURANT_ID_START + i + j
            name = restaurant.get('name', 'Без названия')
            address = restaurant.get('address', '')
            phone = restaurant.get('phone', '')
            cuisines = ', '.join(restaurant.get('cuisines', []))
            
            # Обработка rating - может быть числом или dict
            rating_data = restaurant.get('rating')
            if isinstance(rating_data, dict):
                rating = rating_data.get('score', 0) / 2  # Wolt использует шкалу 0-10, нам нужно 0-5
            elif isinstance(rating_data, (int, float)):
                rating = rating_data
            else:
                rating = 0
            
            lat = restaurant.get('latitude') or 0   # Защита от None
            lng = restaurant.get('longitude') or 0  # Защита от None
            img_url = generate_photo_url(name, restaurant_id)
            
            values = f"({restaurant_id}, {escape_sql(name)}, {escape_sql(address)}, 'Astana', {escape_sql(phone)}, 'restaurant', {escape_sql(cuisines)}, {rating}, {lat}, {lng}, {escape_sql(img_url)}, 1, 'active', 'active', NOW())"
            
            if j < len(batch) - 1:
                f.write(values + ",\n")
            else:
                f.write(values + ";\n\n")

print(f"   ✅ Создан файл: {RESTAURANTS_SQL}")

# Создаём блюда и интеграции
print("\n📝 Генерирую SQL для блюд и интеграций...")

all_dishes = []  # Все блюда со своими ID
all_integrations = []
dish_counter = DISH_ID_START

for menu_item in parsed_menus:
    restaurant_slug = menu_item.get('slug', '')
    restaurant_id = slug_to_id.get(restaurant_slug)
    
    if not restaurant_id:
        continue
    
    # Используем правильное поле: 'menu' для Астаны
    dishes = menu_item.get('menu', [])
    
    for dish in dishes:
        name = dish.get('name', '').strip()
        price = dish.get('price') or 0  # Защита от None
        description = dish.get('description', '').strip()
        image_url = dish.get('image_url', '')
        
        if not name:
            continue
        
        # Каждое блюдо - уникальная запись
        dish_id = dish_counter
        all_dishes.append({
            'id': dish_id,
            'restaurant_id': restaurant_id,
            'name': name,
            'price': price,
            'description': description,
            'image_url': image_url
        })
        
        # Добавляем интеграцию
        all_integrations.append((restaurant_id, dish_id))
        dish_counter += 1

print(f"   ✅ Всего блюд: {len(all_dishes)} (ID {DISH_ID_START}-{dish_counter - 1})")
print(f"   ✅ Создано интеграций: {len(all_integrations)}")

# Записываем блюда
with open(DISHES_SQL, 'w', encoding='utf-8') as f:
    f.write("-- Блюда Астаны\n")
    f.write(f"-- Всего: {len(all_dishes)}\n")
    f.write(f"-- ID диапазон: {DISH_ID_START}-{dish_counter - 1}\n\n")
    
    for i in range(0, len(all_dishes), BATCH_SIZE):
        batch = all_dishes[i:i+BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        total_batches = (len(all_dishes) + BATCH_SIZE - 1) // BATCH_SIZE
        
        f.write(f"-- Батч {batch_num}/{total_batches}\n")
        f.write("INSERT INTO `dishes` (`id`, `restaurant_id`, `city`, `name`, `price`, `description`, `image_url`, `created_at`) VALUES\n")
        
        for j, dish in enumerate(batch):
            values = f"({dish['id']}, {dish['restaurant_id']}, 'Astana', {escape_sql(dish['name'])}, {dish['price']}, {escape_sql(dish['description'])}, {escape_sql(dish['image_url'])}, NOW())"
            
            if j < len(batch) - 1:
                f.write(values + ",\n")
            else:
                f.write(values + ";\n\n")

print(f"   ✅ Создан файл: {DISHES_SQL}")

# Записываем интеграции
integration_id = INTEGRATION_ID_START
with open(RESTAURANT_DISHES_SQL, 'w', encoding='utf-8') as f:
    f.write("-- Интеграции restaurant_dishes для Астаны\n")
    f.write(f"-- Всего: {len(all_integrations)}\n")
    f.write(f"-- ID диапазон: {INTEGRATION_ID_START}-{integration_id + len(all_integrations) - 1}\n\n")
    
    for i in range(0, len(all_integrations), BATCH_SIZE):
        batch = all_integrations[i:i+BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        total_batches = (len(all_integrations) + BATCH_SIZE - 1) // BATCH_SIZE
        
        f.write(f"-- Батч {batch_num}/{total_batches}\n")
        f.write("INSERT INTO `restaurant_dishes` (`id`, `restaurant_id`, `city`, `dish_id`) VALUES\n")
        
        for j, (restaurant_id, dish_id) in enumerate(batch):
            if j < len(batch) - 1:
                f.write(f"({integration_id}, {restaurant_id}, 'Astana', {dish_id}),\n")
            else:
                f.write(f"({integration_id}, {restaurant_id}, 'Astana', {dish_id});\n\n")
            integration_id += 1

print(f"   ✅ Создан файл: {RESTAURANT_DISHES_SQL}")

print("\n" + "=" * 70)
print("✅ ГОТОВО!")
print("=" * 70)
print(f"📊 Рестораны: {len(restaurants)}")
print(f"📊 Блюда: {len(all_dishes)}")
print(f"📊 Интеграции: {len(all_integrations)}")
print(f"\n📁 Файлы сохранены в: {OUTPUT_DIR}")
print("\n📥 ПОРЯДОК ИМПОРТА:")
print("1. 01_restaurants_astana.sql")
print("2. 02_dishes_astana.sql")
print("3. 03_restaurant_dishes_astana.sql")
print("=" * 70)
print("\n⚠️  ВНИМАНИЕ: Парсинг еще идет! Для полных данных:")
print("   - Дождитесь завершения парсинга (969/969)")
print("   - Запустите скрипт снова")
print("=" * 70)
