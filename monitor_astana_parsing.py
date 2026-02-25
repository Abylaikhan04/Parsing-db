#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Мониторинг парсинга Астаны в реальном времени
Показывает прогресс каждые 10 секунд
"""
import json
import time
import os

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def show_progress():
    try:
        with open('astana_menus_selenium.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        parsed_count = sum(1 for r in data if r.get('menu_parsed', False))
        total_restaurants = len(data)
        
        total_dishes = 0
        restaurants_with_dishes = 0
        
        for restaurant in data:
            if restaurant.get('menu_parsed', False):
                menu = restaurant.get('menu', [])
                dish_count = len(menu)
                if dish_count > 0:
                    restaurants_with_dishes += 1
                    total_dishes += dish_count
        
        percentage = (parsed_count / total_restaurants * 100) if total_restaurants > 0 else 0
        avg_dishes = (total_dishes / restaurants_with_dishes) if restaurants_with_dishes > 0 else 0
        remaining = total_restaurants - parsed_count
        
        # Цветной вывод
        clear_screen()
        print("╔" + "═" * 68 + "╗")
        print("║" + " " * 15 + "🔥 ПАРСИНГ АСТАНЫ - ПРОГРЕСС" + " " * 24 + "║")
        print("╚" + "═" * 68 + "╝")
        print()
        print(f"📊 Всего ресторанов: {total_restaurants}")
        print(f"✅ Спаршено: {parsed_count} ({percentage:.1f}%)")
        print(f"⏳ Осталось: {remaining}")
        print()
        print(f"🍽️  Ресторанов с блюдами: {restaurants_with_dishes}")
        print(f"🍔 Всего блюд: {total_dishes:,}")
        print(f"📈 Среднее блюд/ресторан: {avg_dishes:.1f}")
        print()
        
        # Прогресс-бар
        bar_length = 50
        filled = int(bar_length * parsed_count / total_restaurants)
        bar = "█" * filled + "░" * (bar_length - filled)
        print(f"[{bar}] {percentage:.1f}%")
        print()
        
        if parsed_count == total_restaurants:
            print("🎉 ПАРСИНГ ЗАВЕРШЕН! Можно генерировать SQL файлы.")
            return True
        else:
            print(f"⚙️  Парсинг продолжается... Обновление каждые 10 секунд")
            print(f"💡 Нажмите Ctrl+C для выхода из мониторинга")
            return False
            
    except FileNotFoundError:
        print("❌ Файл astana_menus_selenium.json не найден!")
        return True
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return True

def main():
    print("Запуск мониторинга парсинга Астаны...")
    print("Нажмите Ctrl+C для остановки")
    time.sleep(2)
    
    try:
        while True:
            completed = show_progress()
            if completed:
                break
            time.sleep(10)
    except KeyboardInterrupt:
        print("\n\n✋ Мониторинг остановлен пользователем")

if __name__ == '__main__':
    main()
