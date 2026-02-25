#!/usr/bin/env python3
"""
Парсинг меню ресторанов Wolt без авторизации
Использует публичные страницы ресторанов
"""

import json
import httpx
import time
from pathlib import Path

# Константы
CITY_LAT = 42.3417
CITY_LON = 69.5901

def parse_menu_from_html(html_content: str) -> list:
    """Извлекает меню из HTML страницы ресторана"""
    import re
    
    # Ищем JSON данные в HTML
    patterns = [
        r'<script id="__NEXT_DATA__" type="application/json">(.+?)</script>',
        r'window\.__INITIAL_STATE__\s*=\s*({.+?});',
        r'window\.__STATE__\s*=\s*({.+?});'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html_content, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(1))
                # Ищем меню в разных возможных местах
                if 'props' in data:
                    page_props = data.get('props', {}).get('pageProps', {})
                    if 'initialState' in page_props:
                        state = page_props['initialState']
                        return extract_menu_from_state(state)
                
                return extract_menu_from_state(data)
            except json.JSONDecodeError:
                continue
    
    return []

def extract_menu_from_state(state: dict) -> list:
    """Извлекает меню из состояния приложения"""
    dishes = []
    
    # Пробуем разные структуры данных
    possible_paths = [
        ['venue', 'menu', 'categories'],
        ['menu', 'categories'],
        ['categories'],
        ['venueDetails', 'menu', 'categories']
    ]
    
    categories = None
    for path in possible_paths:
        current = state
        for key in path:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                current = None
                break
        if current:
            categories = current
            break
    
    if not categories:
        return []
    
    for category in categories:
        cat_name = category.get('name', '')
        items = category.get('items', [])
        
        for item in items:
            price = 0
            if 'baseprice' in item:
                price = item.get('baseprice', 0) / 100
            elif 'price' in item:
                price_data = item['price']
                if isinstance(price_data, (int, float)):
                    price = price_data
                elif isinstance(price_data, dict):
                    price = price_data.get('amount', 0) / 100
            
            dish = {
                'name': item.get('name', ''),
                'price': price,
                'description': item.get('description', ''),
                'category': cat_name
            }
            dishes.append(dish)
    
    return dishes

def fetch_restaurant_page(venue_slug: str) -> str:
    """Получает HTML страницу ресторана"""
    url = f"https://wolt.com/ru/kaz/shymkent/restaurant/{venue_slug}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml',
        'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8'
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=30, follow_redirects=True)
        if response.status_code == 200:
            return response.text
    except Exception as e:
        print(f"    Error fetching page: {e}")
    
    return ""

def main():
    """Основная функция"""
    
    # Загружаем данные ресторанов из Wolt каталога
    catalog_file = Path("restor-one/exports/shymkent_wolt_catalog.json")
    
    if not catalog_file.exists():
        print("❌ Файл shymkent_wolt_catalog.json не найден!")
        print("   Сначала запустите fetch_shymkent_wolt.py")
        return
    
    print("=" * 80)
    print("ПАРСИНГ МЕНЮ РЕСТОРАНОВ WOLT (БЕЗ АВТОРИЗАЦИИ)")
    print("=" * 80)
    print()
    
    with open(catalog_file, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"[*] Загружено ресторанов: {len(restaurants)}")
    print(f"[*] Метод: парсинг HTML страниц")
    print(f"[*] Время: ~{len(restaurants)} секунд ({len(restaurants)/60:.1f} мин)")
    print()
    
    # Парсим меню для каждого ресторана
    processed = 0
    with_menus = 0
    total_dishes = 0
    
    for i, restaurant in enumerate(restaurants, 1):
        venue_slug = restaurant.get('slug', '')
        name = restaurant.get('name', '')
        
        if not venue_slug:
            continue
        
        print(f"[{i}/{len(restaurants)}] {name[:50]}")
        
        # Получаем HTML страницу
        html = fetch_restaurant_page(venue_slug)
        
        if html:
            # Парсим меню из HTML
            menu_items = parse_menu_from_html(html)
            restaurant['menu_items'] = menu_items
            
            if menu_items:
                with_menus += 1
                total_dishes += len(menu_items)
                print(f"    ✓ Меню: {len(menu_items)} позиций")
            else:
                print(f"    ⚠ Меню не найдено")
        else:
            print(f"    ✗ Ошибка загрузки страницы")
            restaurant['menu_items'] = []
        
        processed += 1
        
        # Пауза между запросами
        time.sleep(1)
        
        # Сохраняем прогресс каждые 10 ресторанов
        if processed % 10 == 0:
            output_file = Path("restor-one/exports/shymkent_wolt_with_menus_TEMP.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(restaurants[:processed], f, ensure_ascii=False, indent=2)
            print(f"\n[*] Прогресс сохранен: {processed}/{len(restaurants)}\n")
    
    # Сохраняем финальный результат
    output_file = Path("restor-one/exports/shymkent_wolt_with_menus.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Обработано ресторанов: {processed}")
    if processed > 0:
        print(f"С меню: {with_menus} ({with_menus/processed*100:.1f}%)")
    if total_dishes > 0 and with_menus > 0:
        print(f"Всего блюд: {total_dishes}")
        print(f"Среднее блюд на ресторан: {total_dishes/with_menus:.1f}")
    print()
    print(f"Результат сохранен: {output_file}")
    print()


if __name__ == "__main__":
    main()
