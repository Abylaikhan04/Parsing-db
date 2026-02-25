"""
Проверка прогресса парсинга Астаны
"""
import json
import os

if not os.path.exists('astana_menus_WITH_PRICES.json'):
    print("❌ Файл astana_menus_WITH_PRICES.json не найден")
    print("Парсинг еще не начался")
    exit()

with open('astana_menus_WITH_PRICES.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

total = len(data)
done = sum(1 for r in data if r.get('menu_parsed'))
with_menu = sum(1 for r in data if r.get('menu') and len(r['menu']) > 0)
total_dishes = sum(len(r.get('menu', [])) for r in data)
dishes_with_prices = sum(sum(1 for d in r.get('menu', []) if d.get('price', 0) > 0) for r in data)

print("="*70)
print("ПРОГРЕСС ПАРСИНГА АСТАНЫ")
print("="*70)
print(f"📊 Обработано: {done}/{total} ({done/total*100:.1f}%)")
print(f"📋 Ресторанов с меню: {with_menu}")
print(f"🍽️  Всего блюд собрано: {total_dishes}")
print(f"💰 Блюд с ценами: {dishes_with_prices} ({dishes_with_prices/total_dishes*100:.1f}% если есть блюда)" if total_dishes > 0 else "💰 Блюд с ценами: 0")
print(f"⏱️  Осталось: {total - done} ресторанов")

if done < total:
    avg_dishes = total_dishes / done if done > 0 else 0
    estimated_total = int(avg_dishes * total)
    print(f"📈 Ожидаемое итого блюд: ~{estimated_total}")

print("="*70)

# Последние 3 обработанных ресторана
processed = [r for r in data if r.get('menu_parsed')]
if processed:
    print("\n🔍 ПОСЛЕДНИЕ ОБРАБОТАННЫЕ:")
    for r in processed[-3:]:
        menu_size = len(r.get('menu', []))
        with_prices = sum(1 for d in r.get('menu', []) if d.get('price', 0) > 0)
        print(f"  ✅ {r['name']}: {menu_size} блюд, {with_prices} с ценами")
