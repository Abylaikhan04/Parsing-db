import json

print("Сброс флагов menu_parsed для ресторанов с пустым меню...")

with open('almaty_menus_progress.json', encoding='utf-8') as f:
    data = json.load(f)

reset_count = 0
for restaurant in data:
    if restaurant.get('menu_parsed') and len(restaurant.get('menu', [])) == 0:
        restaurant['menu_parsed'] = False
        reset_count += 1

with open('almaty_menus_progress.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"✅ Сброшено флагов: {reset_count}")
print(f"Всего ресторанов: {len(data)}")
print(f"С меню: {len([r for r in data if len(r.get('menu', [])) > 0])}")
print(f"Без флага (нужно обработать): {len([r for r in data if not r.get('menu_parsed')])}")
