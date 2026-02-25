import json

print("Анализ JSON файлов...\n")

# Wolt рестораны
with open('almaty_wolt_restaurants.json', 'r', encoding='utf-8') as f:
    wolt = json.load(f)
    
print(f"📄 almaty_wolt_restaurants.json:")
print(f"   Ресторанов: {len(wolt)}")
print(f"   Поля: {list(wolt[0].keys())[:8]}")
print(f"   Пример: {wolt[0]['name']}")

# Меню из Selenium
with open('almaty_menus_selenium_TEMP.json', 'r', encoding='utf-8') as f:
    menus = json.load(f)
    
total_dishes = sum(len(r.get('dishes', [])) for r in menus)
print(f"\n📄 almaty_menus_selenium_TEMP.json:")
print(f"   Ресторанов: {len(menus)}")
print(f"   Блюд: {total_dishes}")
print(f"   Поля: {list(menus[0].keys())}")
print(f"   Пример: {menus[0]['restaurant_name']}")

print("\n" + "="*60)
print("ВЫВОД:")
print("="*60)
print("✅ ИСПОЛЬЗОВАТЬ ОБА ФАЙЛА!")
print("   • almaty_wolt_restaurants.json - данные ресторанов (адреса, координаты, рейтинги)")
print("   • almaty_menus_selenium_TEMP.json - блюда (127,410 штук)")
print("   • Нужно объединить по названию/slug")
