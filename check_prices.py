import json
import os

json_files = [
    'astana_menus_selenium.json',
    'astana_menus_HTML.json',
    'astana_menus_API.json',
    'astana_menus_API_progress.json',
    'astana_menus_HTML_progress.json',
    'astana_menus_SEARCH_progress.json'
]

for filename in json_files:
    if not os.path.exists(filename):
        print(f"❌ {filename} - НЕ НАЙДЕН")
        continue
    
    try:
        with open(filename, encoding='utf-8') as f:
            data = json.load(f)
        
        if not data:
            print(f"❌ {filename} - пустой файл")
            continue
        
        # Подсчитываем цены
        total_dishes = 0
        dishes_with_prices = 0
        
        for restaurant in data:
            menu = restaurant.get('menu', [])
            total_dishes += len(menu)
            for dish in menu:
                price = dish.get('price', 0)
                if price > 0:
                    dishes_with_prices += 1
        
        print(f"\n📁 {filename}")
        print(f"   Ресторанов: {len(data)}")
        print(f"   Всего блюд: {total_dishes}")
        print(f"   Блюд с ценами > 0: {dishes_with_prices}")
        
        # Показываем примеры цен из первого ресторана
        if data and data[0].get('menu'):
            print(f"\n   Примеры цен из '{data[0]['name']}':")
            for i, dish in enumerate(data[0]['menu'][:5]):
                print(f"   - {dish.get('name')}: {dish.get('price')}₸")
            
        if dishes_with_prices > 0:
            print(f"   ✅ НАЙДЕНЫ ЦЕНЫ!")
    
    except Exception as e:
        print(f"❌ {filename} - ошибка: {e}")
