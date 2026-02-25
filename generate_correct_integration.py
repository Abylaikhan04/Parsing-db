"""
ПРАВИЛЬНАЯ генерация интеграций restaurant_dishes
На основе РЕАЛЬНЫХ связей из JSON файла
"""

import json

# Входные файлы
RESTAURANTS_JSON = 'almaty_wolt_restaurants.json'
MENUS_JSON = 'almaty_menus_selenium_TEMP.json'

# Выходной SQL файл
OUTPUT_SQL = 'exports/almaty_sql_import_FULL/03_restaurant_dishes_almaty_CORRECT.sql'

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

print("📖 Читаю рестораны Алматы...")
with open(RESTAURANTS_JSON, 'r', encoding='utf-8') as f:
    restaurants = json.load(f)

print("📖 Читаю меню с блюдами...")
with open(MENUS_JSON, 'r', encoding='utf-8') as f:
    menus = json.load(f)

# Создаём словарь: slug → restaurant_id
print("🔗 Создаю маппинг slug → restaurant_id...")
slug_to_id = {}
for idx, restaurant in enumerate(restaurants, start=1):
    slug = restaurant.get('slug', '')
    slug_to_id[slug] = idx

print(f"   ✅ Загружено {len(slug_to_id)} ресторанов")

# Создаём словарь для отслеживания блюд: (название, цена, описание) → dish_id
print("🔗 Создаю маппинг блюд...")
dish_map = {}
dish_counter = 1

for menu_item in menus:
    restaurant_slug = menu_item.get('slug', '')
    dishes = menu_item.get('dishes', [])
    
    for dish in dishes:
        name = dish.get('name', '').strip()
        price = dish.get('price', 0)
        description = dish.get('description', '').strip()
        
        # Уникальный ключ для блюда
        dish_key = (name, price, description)
        
        if dish_key not in dish_map:
            dish_map[dish_key] = dish_counter
            dish_counter += 1

print(f"   ✅ Найдено {len(dish_map)} уникальных блюд")

# Генерируем интеграции restaurant_dishes
print("📝 Генерирую интеграции restaurant_dishes...")
integrations = []
skipped_restaurants = []

for menu_item in menus:
    restaurant_slug = menu_item.get('slug', '')
    restaurant_name = menu_item.get('restaurant_name', '')
    dishes = menu_item.get('dishes', [])
    
    # Получаем restaurant_id
    restaurant_id = slug_to_id.get(restaurant_slug)
    
    if not restaurant_id:
        skipped_restaurants.append(restaurant_name)
        continue
    
    # Для каждого блюда создаём интеграцию
    for dish in dishes:
        name = dish.get('name', '').strip()
        price = dish.get('price', 0)
        description = dish.get('description', '').strip()
        
        if not name:
            continue
        
        # Получаем dish_id
        dish_key = (name, price, description)
        dish_id = dish_map.get(dish_key)
        
        if dish_id:
            integrations.append((restaurant_id, dish_id))

print(f"   ✅ Создано {len(integrations)} интеграций")
if skipped_restaurants:
    print(f"   ⚠️  Пропущено {len(skipped_restaurants)} ресторанов (не найдены в базе)")

# Записываем SQL файл
print("💾 Сохраняю SQL файл...")

BATCH_SIZE = 1000

with open(OUTPUT_SQL, 'w', encoding='utf-8') as f:
    f.write("-- =====================================================\n")
    f.write("-- ИНТЕГРАЦИИ RESTAURANT_DISHES ДЛЯ АЛМАТЫ\n")
    f.write("-- Созданы на основе РЕАЛЬНЫХ связей из JSON\n")
    f.write(f"-- Всего интеграций: {len(integrations)}\n")
    f.write(f"-- Разбито на батчи по {BATCH_SIZE} записей\n")
    f.write("-- =====================================================\n\n")
    
    # Разбиваем на батчи
    total_batches = (len(integrations) + BATCH_SIZE - 1) // BATCH_SIZE
    
    for i in range(0, len(integrations), BATCH_SIZE):
        batch = integrations[i:i+BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        
        f.write(f"-- Батч {batch_num}/{total_batches} (записи {i+1}-{min(i+BATCH_SIZE, len(integrations))})\n")
        f.write("INSERT INTO `restaurant_dishes` (`restaurant_id`, `city`, `dish_id`) VALUES\n")
        
        for j, (restaurant_id, dish_id) in enumerate(batch):
            if j < len(batch) - 1:
                f.write(f"({restaurant_id}, 'Almaty', {dish_id}),\n")
            else:
                f.write(f"({restaurant_id}, 'Almaty', {dish_id});\n\n")

print(f"\n{'='*70}")
print(f"✅ ГОТОВО!")
print(f"{'='*70}")
print(f"📊 Интеграций: {len(integrations)}")
print(f"📦 Батчей: {total_batches}")
print(f"📁 Файл: {OUTPUT_SQL}")
print(f"\n📥 Теперь импортируйте этот файл в phpMyAdmin")
print(f"{'='*70}")
