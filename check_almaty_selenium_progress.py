"""Проверка прогресса парсинга Алматы через Selenium"""
import json
import os
from datetime import datetime

TEMP_FILE = "almaty_menus_selenium_TEMP.json"
FINAL_FILE = "almaty_menus_selenium.json"
TOTAL = 1631

print("="*60)
print("📊 ПРОГРЕСС ПАРСИНГА АЛМАТЫ (SELENIUM)")
print("="*60)

# Проверяем temp файл
if os.path.exists(TEMP_FILE):
    with open(TEMP_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    processed = len(data)
    with_menu = len([r for r in data if r.get('dishes')])
    total_dishes = sum(len(r.get('dishes', [])) for r in data)
    
    progress_pct = processed / TOTAL * 100
    remaining = TOTAL - processed
    
    print(f"\n📁 Файл: {TEMP_FILE}")
    print(f"✅ Обработано: {processed}/{TOTAL} ({progress_pct:.1f}%)")
    print(f"🍽️  С меню: {with_menu} ({with_menu/processed*100:.1f}% если processed > 0)")
    print(f"📋 Всего блюд: {total_dishes:,}")
    if with_menu > 0:
        print(f"📈 Среднее: {total_dishes/with_menu:.1f} блюд на ресторан")
    print(f"\n⏳ Осталось: {remaining} ресторанов (~{remaining*15/60:.1f} минут)")
    
    # Последний обработанный
    if data:
        last = data[-1]
        print(f"\n🔍 Последний: {last.get('restaurant_name', 'N/A')}")
        print(f"   Блюд: {len(last.get('dishes', []))}")
        print(f"   Время: {last.get('scraped_at', 'N/A')}")

elif os.path.exists(FINAL_FILE):
    with open(FINAL_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    processed = len(data)
    with_menu = len([r for r in data if r.get('dishes')])
    total_dishes = sum(len(r.get('dishes', [])) for r in data)
    
    print(f"\n✅ ПАРСИНГ ЗАВЕРШЕН!")
    print(f"📁 Файл: {FINAL_FILE}")
    print(f"📊 Ресторанов: {processed}")
    print(f"🍽️  С меню: {with_menu} ({with_menu/processed*100:.1f}%)")
    print(f"📋 Всего блюд: {total_dishes:,}")
    if with_menu > 0:
        print(f"📈 Среднее: {total_dishes/with_menu:.1f} блюд на ресторан")

else:
    print("\n⏳ Парсинг еще не начался или файлы не найдены")
    print(f"   Ожидаем: {TEMP_FILE} или {FINAL_FILE}")

print("\n" + "="*60)
