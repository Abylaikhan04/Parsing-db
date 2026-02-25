import json

with open('almaty_menus_progress.json', encoding='utf-8') as f:
    data = json.load(f)

total_restaurants = len(data)
with_menu = [r for r in data if r.get('menu_parsed') and len(r.get('menu', [])) > 0]
total_dishes = sum(len(r.get('menu', [])) for r in data)

print(f"Всего ресторанов: {total_restaurants}")
print(f"Рестораны с меню: {len(with_menu)}")
print(f"Общее блюд: {total_dishes}")
print(f"Среднее: {total_dishes/len(with_menu) if with_menu else 0:.1f} блюд/ресторан\n")

print("Примеры с блюдами:")
for r in with_menu[:15]:
    print(f"  {r['name']}: {len(r['menu'])} блюд")

print(f"\nПримеры БЕЗ блюд (menu_parsed=True):")
empty_parsed = [r for r in data if r.get('menu_parsed') and len(r.get('menu', [])) == 0]
for r in empty_parsed[:10]:
    print(f"  {r['name']}: URL={r.get('wolt_url', 'N/A')}")
