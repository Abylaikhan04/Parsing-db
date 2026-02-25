"""
Тестовый парсер меню для первых 5 ресторанов Алматы (уменьшено для быстроты)
"""
import json
import time
import sys
sys.path.insert(0, '.')
from parse_wolt_almaty_menus import setup_driver, parse_restaurant_menu, save_progress

def main():
    print("🧪 ТЕСТОВЫЙ ПАРСИНГ - ПЕРВЫЕ 5 РЕСТОРАНОВ")
    print("="*70)
    
    # Загружаем рестораны
    with open('almaty_wolt_restaurants.json', 'r', encoding='utf-8') as f:
        all_restaurants = json.load(f)
    
    # Берем первые 5 (сократили для быстроты)
    restaurants = all_restaurants[:5]
    print(f"📊 Тестируем на {len(restaurants)} ресторанах")
    
    # Добавляем флаги
    for rest in restaurants:
        rest['menu_parsed'] = False
        rest['menu'] = []
    
    # Запускаем драйвер
    print("\n🔧 Запуск Chrome...")
    driver = setup_driver()
    
    try:
        for i, restaurant in enumerate(restaurants, 1):
            print(f"\n[{i}/{len(restaurants)}] {restaurant.get('name', 'Unknown')}")
            
            menu = parse_restaurant_menu(driver, restaurant)
            restaurant['menu'] = menu
            restaurant['menu_parsed'] = True
            
            time.sleep(2)
        
        # Сохраняем результаты
        with open('almaty_menus_TEST.json', 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        
        # Статистика
        print("\n" + "="*70)
        print("📊 РЕЗУЛЬТАТЫ ТЕСТА")
        print("="*70)
        print(f"Ресторанов обработано: {len(restaurants)}")
        print(f"С меню: {sum(1 for r in restaurants if r.get('menu'))}")
        
        total_dishes = sum(len(r.get('menu', [])) for r in restaurants)
        print(f"Всего блюд: {total_dishes}")
        print(f"Среднее: {total_dishes / len(restaurants):.1f} блюд/ресторан")
        print("="*70)
        
        print(f"\n✅ Результаты в: almaty_menus_TEST.json")
        
    finally:
        driver.quit()
        print("\n🔚 Chrome закрыт")

if __name__ == '__main__':
    main()
