#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json

# Загружаем данные
with open('astana_menus_selenium.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Считаем рестораны с меню
parsed_count = sum(1 for r in data if r.get('menu_parsed', False))
total_restaurants = len(data)

# Считаем блюда
total_dishes = 0
restaurants_with_dishes = 0
for restaurant in data:
    if restaurant.get('menu_parsed', False):
        menu = restaurant.get('menu', [])
        dish_count = len(menu)
        if dish_count > 0:
            restaurants_with_dishes += 1
            total_dishes += dish_count

print(f"\n========== ПРОГРЕСС ПАРСИНГА АСТАНЫ ==========")
print(f"Всего ресторанов: {total_restaurants}")
print(f"Спаршено ресторанов: {parsed_count} ({parsed_count/total_restaurants*100:.1f}%)")
print(f"Ресторанов с блюдами: {restaurants_with_dishes}")
print(f"Всего блюд собрано: {total_dishes}")
print(f"Среднее блюд на ресторан: {total_dishes/restaurants_with_dishes if restaurants_with_dishes > 0 else 0:.1f}")
print(f"==============================================\n")

if parsed_count == total_restaurants:
    print("✅ ПАРСИНГ ЗАВЕРШЕН! Можно генерировать SQL файлы.")
else:
    print(f"⏳ Парсинг еще идет: осталось {total_restaurants - parsed_count} ресторанов")
