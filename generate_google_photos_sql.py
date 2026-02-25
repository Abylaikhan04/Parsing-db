"""
Генерация SQL для обновления фотографий из Google Places API
"""
import json

print("Генерация SQL скрипта из существующих данных Google Places API...")

# Загружаем данные
with open('shymkent_with_restaurant_photos.json', 'r', encoding='utf-8') as f:
    restaurants = json.load(f)

# Генерируем SQL
sql_file = 'UPDATE_restaurants_photos_google.sql'
with open(sql_file, 'w', encoding='utf-8') as f:
    f.write("-- Обновление фотографий ресторанов из Google Places API\n")
    f.write("-- Сгенерировано автоматически\n")
    f.write(f"-- Всего ресторанов: {len(restaurants)}\n\n")
    
    count = 0
    for r in restaurants:
        img_url = r.get('restaurant_image_url')
        if img_url and img_url.startswith('https://'):
            name = r['name'].replace("'", "''")
            address = r.get('address', '').replace("'", "''")
            img_url_escaped = img_url.replace("'", "''")
            
            f.write(f"-- {r['name']}\n")
            
            # Обновление по названию И адресу для точности
            if address:
                f.write(f"UPDATE restaurants SET img_url = '{img_url_escaped}' ")
                f.write(f"WHERE name = '{name}' AND address LIKE '%{address[:20]}%';\n\n")
            else:
                f.write(f"UPDATE restaurants SET img_url = '{img_url_escaped}' ")
                f.write(f"WHERE name = '{name}';\n\n")
            
            count += 1

print(f"\n✅ Готово!")
print(f"📊 Ресторанов с фото: {count} из {len(restaurants)}")
print(f"📁 SQL файл: {sql_file}")
print(f"\n💡 Для импорта выполните в базе данных:")
print(f"   mysql -u username -p database_name < {sql_file}")
