#!/usr/bin/env python3
"""
Парсит каталог всех ресторанов Алматы с Wolt.com
и создает CSV с найденными ресторанами.

Usage:
    python scrape_wolt_catalog.py --out exports/wolt_restaurants_almaty.csv
"""

import re
import json
import argparse
import csv
import httpx
from bs4 import BeautifulSoup


def scrape_wolt_almaty_restaurants():
    """
    Получает список всех ресторанов Алматы с Wolt.
    
    Returns:
        list[dict]: список ресторанов с полями: name, slug, url, address, description
    """
    # URL главной страницы ресторанов Алматы на Wolt
    base_url = "https://wolt.com/ru/kaz/almaty"
    restaurants_url = f"{base_url}/restaurants"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    }
    
    print(f"📡 Загружаю каталог: {restaurants_url}")
    
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.get(restaurants_url, headers=headers)
            response.raise_for_status()
            
            html = response.text
            soup = BeautifulSoup(html, 'html.parser')
            
            # Поиск JSON данных в <script> тегах (как в delivery_menu_to_mysql_sql.py)
            print("🔍 Ищу данные о ресторанах в HTML...")
            
            restaurants = []
            
            # Пробуем найти JSON с данными о ресторанах
            for script in soup.find_all('script'):
                script_text = script.string
                if not script_text:
                    continue
                
                # Ищем большие JSON объекты
                for match in re.finditer(r'[\[{][\s\S]{100,100000}?[\]}]', script_text):
                    json_text = match.group(0)
                    try:
                        data = json.loads(json_text)
                        
                        # Рекурсивный поиск ресторанов в JSON
                        found = _extract_restaurants_from_json(data)
                        if found:
                            restaurants.extend(found)
                            print(f"  ✓ Найдено {len(found)} ресторанов в JSON")
                    except:
                        continue
            
            # Удаляем дубликаты по slug
            unique_restaurants = {}
            for r in restaurants:
                slug = r.get('slug')
                if slug and slug not in unique_restaurants:
                    unique_restaurants[slug] = r
            
            result = list(unique_restaurants.values())
            print(f"✅ Всего уникальных ресторанов: {len(result)}")
            return result
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return []


def _extract_restaurants_from_json(obj, restaurants=None):
    """
    Рекурсивно ищет данные о ресторанах в JSON структуре.
    """
    if restaurants is None:
        restaurants = []
    
    if isinstance(obj, dict):
        # Проверяем, похож ли объект на ресторан
        if _looks_like_restaurant(obj):
            restaurant = {
                'name': obj.get('name', obj.get('title', '')),
                'slug': obj.get('slug', ''),
                'url': f"https://wolt.com/ru/kaz/almaty/restaurant/{obj.get('slug', '')}" if obj.get('slug') else '',
                'address': _extract_address(obj),
                'description': obj.get('description', obj.get('short_description', ''))
            }
            
            if restaurant['name'] and restaurant['slug']:
                restaurants.append(restaurant)
        
        # Рекурсивно проверяем вложенные объекты
        for value in obj.values():
            _extract_restaurants_from_json(value, restaurants)
    
    elif isinstance(obj, list):
        for item in obj:
            _extract_restaurants_from_json(item, restaurants)
    
    return restaurants


def _looks_like_restaurant(obj):
    """
    Проверяет, похож ли JSON объект на данные о ресторане.
    """
    if not isinstance(obj, dict):
        return False
    
    # Должны быть поля name/title и slug
    has_name = 'name' in obj or 'title' in obj
    has_slug = 'slug' in obj and isinstance(obj.get('slug'), str)
    
    # Slug должен быть похож на URL ресторана
    slug = obj.get('slug', '')
    looks_like_restaurant_slug = bool(slug and len(slug) > 3 and '-' in slug)
    
    # Не должен быть категорией или другим объектом
    not_category = obj.get('type') != 'category'
    
    return has_name and has_slug and looks_like_restaurant_slug and not_category


def _extract_address(obj):
    """
    Извлекает адрес из объекта ресторана.
    """
    if 'address' in obj:
        addr = obj['address']
        if isinstance(addr, str):
            return addr
        elif isinstance(addr, dict):
            # Собираем адрес из частей
            parts = []
            for key in ['street', 'street_address', 'formatted_address', 'city']:
                if key in addr and addr[key]:
                    parts.append(str(addr[key]))
            return ', '.join(parts) if parts else ''
    
    if 'location' in obj:
        loc = obj['location']
        if isinstance(loc, dict) and 'address' in loc:
            return str(loc['address'])
    
    return ''


def save_to_csv(restaurants, output_path):
    """
    Сохраняет список ресторанов в CSV.
    """
    if not restaurants:
        print("⚠️  Нет ресторанов для сохранения")
        return
    
    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        fieldnames = ['name', 'slug', 'url', 'address', 'description', 'status', 'notes']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for r in restaurants:
            writer.writerow({
                'name': r.get('name', ''),
                'slug': r.get('slug', ''),
                'url': r.get('url', ''),
                'address': r.get('address', ''),
                'description': r.get('description', ''),
                'status': 'ready',
                'notes': 'from wolt catalog'
            })
    
    print(f"💾 Сохранено: {output_path}")
    print(f"   Ресторанов: {len(restaurants)}")


def main():
    parser = argparse.ArgumentParser(
        description='Парсит каталог ресторанов Алматы с Wolt.com'
    )
    parser.add_argument(
        '--out',
        required=True,
        help='Путь к выходному CSV файлу'
    )
    
    args = parser.parse_args()
    
    restaurants = scrape_wolt_almaty_restaurants()
    
    if restaurants:
        save_to_csv(restaurants, args.out)
    else:
        print("\n⚠️  Не удалось получить список ресторанов.")
        print("Возможные причины:")
        print("  1. Wolt изменил структуру сайта")
        print("  2. Нужно использовать браузер с JS (Selenium/Playwright)")
        print("  3. Wolt блокирует автоматические запросы")
        print("\nАльтернативный подход:")
        print("  - Открыть https://wolt.com/ru/kaz/almaty/restaurants в браузере")
        print("  - Прокрутить страницу до конца (загрузить все рестораны)")
        print("  - Открыть DevTools → Console → выполнить:")
        print("    document.querySelectorAll('a[href*=\"/restaurant/\"]').forEach(a => console.log(a.href))")


if __name__ == '__main__':
    main()
