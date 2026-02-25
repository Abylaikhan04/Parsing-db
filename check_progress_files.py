import json

# Проверяем HTML progress
with open('astana_menus_HTML_progress.json', encoding='utf-8') as f:
    html_data = json.load(f)

restaurants_with_menus = []
restaurants_with_prices = []

for slug, restaurant in html_data.items():
    menu = restaurant.get('menu', [])
    if menu and len(menu) > 0:
        restaurants_with_menus.append(restaurant)
        
        # Проверяем есть ли цены
        has_prices = any(dish.get('price', 0) > 0 for dish in menu)
        if has_prices:
            restaurants_with_prices.append(restaurant)

print(f"HTML_progress:")
print(f"  Всего ресторанов: {len(html_data)}")
print(f"  Ресторанов с меню: {len(restaurants_with_menus)}")
print(f"  Ресторанов с ценами: {len(restaurants_with_prices)}")

if restaurants_with_prices:
    print(f"\n✅ НАЙДЕНЫ ЦЕНЫ!")
    first = restaurants_with_prices[0]
    print(f"\nПример: {first['name']}")
    for i, dish in enumerate(first['menu'][:5]):
        print(f"  {dish.get('name')}: {dish.get('price')}₸")
else:
    print("\n❌ Цены не найдены")

# Проверяем SEARCH progress
try:
    with open('astana_menus_SEARCH_progress.json', encoding='utf-8') as f:
        search_data = json.load(f)
    
    print(f"\n\nSEARCH_progress:")
    print(f"  Тип данных: {type(search_data)}")
    
    if isinstance(search_data, dict):
        print(f"  Ключей: {len(search_data)}")
        # Проверяем структуру
        sample_key = list(search_data.keys())[0]
        print(f"  Пример ключа: {sample_key}")
        print(f"  Структура: {type(search_data[sample_key])}")
except Exception as e:
    print(f"\nSEARCH_progress ошибка: {e}")
