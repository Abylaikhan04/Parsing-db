#!/usr/bin/env python3
"""
Полный парсинг ресторанов Алматы из Яндекс.Еда с нуля.
Получает список всех ресторанов + их меню, генерирует SQL.

Usage:
    python yandex_eda_full_parse.py --out restaurants_yandex_eda.csv --limit 50
"""

import argparse
import csv
import json
import re
import time
from pathlib import Path
import httpx
from bs4 import BeautifulSoup


def fetch_yandex_eda_catalog(city="almaty", category="restaurants"):
    """
    Получает список всех ресторанов из Яндекс.Еда через их внутренний API.
    
    Returns:
        list[dict]: список ресторанов с полями: slug, name, address, rating, etc.
    """
    print(f"📡 Получаю каталог ресторанов Алматы из Яндекс.Еда...")
    
    # Яндекс.Еда использует внутренний API для получения списка ресторанов
    # Попробуем несколько endpoints
    
    api_endpoints = [
        # API v1 (старый)
        f"https://eda.yandex.kz/api/v1/places?latitude=43.238293&longitude=76.889709&shippingType=delivery",
        # API v2
        f"https://eda.yandex.kz/api/v2/catalog/places?latitude=43.238293&longitude=76.889709",
        # Eats API
        f"https://eats.yandex.kz/api/v1/places?latitude=43.238293&longitude=76.889709",
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'ru-RU,ru;q=0.9',
        'Referer': 'https://eda.yandex.kz/almaty',
    }
    
    restaurants = []
    
    # Пробуем получить через API
    for api_url in api_endpoints:
        try:
            print(f"  Пробую API: {api_url[:60]}...")
            with httpx.Client(timeout=30, follow_redirects=True) as client:
                response = client.get(api_url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"  ✓ Получен ответ от API")
                    
                    # Ищем список ресторанов в JSON
                    restaurants = extract_restaurants_from_api_response(data)
                    if restaurants:
                        print(f"  ✓ Найдено {len(restaurants)} ресторанов через API")
                        return restaurants
        except Exception as e:
            print(f"  ⚠️  API недоступен: {e}")
            continue
    
    # Если API не сработал, парсим HTML страницу
    print(f"  API не сработал, пробую парсинг HTML...")
    return fetch_from_html_page(city)


def extract_restaurants_from_api_response(data):
    """Извлекает рестораны из ответа API Яндекс.Еды"""
    restaurants = []
    
    # Рекурсивно ищем объекты похожие на рестораны
    def search_recursive(obj, path=""):
        if isinstance(obj, dict):
            # Проверяем, похож ли объект на ресторан
            if looks_like_restaurant(obj):
                restaurants.append(normalize_restaurant(obj))
            
            # Рекурсия
            for key, value in obj.items():
                search_recursive(value, f"{path}.{key}")
        
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                search_recursive(item, f"{path}[{i}]")
    
    search_recursive(data)
    
    # Удаляем дубликаты по slug
    unique = {}
    for r in restaurants:
        slug = r.get('slug')
        if slug and slug not in unique:
            unique[slug] = r
    
    return list(unique.values())


def looks_like_restaurant(obj):
    """Проверяет, похож ли объект на данные о ресторане"""
    if not isinstance(obj, dict):
        return False
    
    # Должны быть ключевые поля
    has_name = any(k in obj for k in ['name', 'title', 'businessName'])
    has_slug = 'slug' in obj or 'id' in obj
    has_address = any(k in obj for k in ['address', 'location', 'coordinates'])
    
    # Не должно быть слишком мало или слишком много полей
    reasonable_size = 3 <= len(obj) <= 50
    
    return has_name and has_slug and reasonable_size


def normalize_restaurant(obj):
    """Нормализует данные ресторана к единому формату"""
    return {
        'slug': obj.get('slug', obj.get('id', '')),
        'name': obj.get('name', obj.get('title', obj.get('businessName', ''))),
        'address': extract_address(obj),
        'rating': obj.get('rating', obj.get('averageRating', 0)),
        'cuisine': obj.get('cuisine', obj.get('cuisines', [])),
        'delivery_time': obj.get('deliveryTime', obj.get('eta', '')),
        'min_order': obj.get('minOrder', obj.get('minimumOrderPrice', 0)),
    }


def extract_address(obj):
    """Извлекает адрес из объекта ресторана"""
    if 'address' in obj:
        addr = obj['address']
        if isinstance(addr, str):
            return addr
        elif isinstance(addr, dict):
            return addr.get('text', addr.get('full', addr.get('short', '')))
    
    if 'location' in obj:
        loc = obj['location']
        if isinstance(loc, dict) and 'address' in loc:
            return loc['address']
    
    return ''


def fetch_from_html_page(city="almaty"):
    """Парсит HTML страницу каталога (fallback если API не работает)"""
    url = f"https://eda.yandex.kz/{city}/restaurants"
    print(f"  Загружаю HTML: {url}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    }
    
    try:
        with httpx.Client(timeout=30, follow_redirects=True) as client:
            response = client.get(url, headers=headers)
            response.raise_for_status()
            
            # Ищем JSON данные в HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            restaurants = []
            
            # Ищем скрипты с JSON
            for script in soup.find_all('script'):
                script_text = script.string
                if not script_text:
                    continue
                
                # Ищем большие JSON объекты
                for match in re.finditer(r'\{[\s\S]{500,500000}?\}', script_text):
                    try:
                        data = json.loads(match.group(0))
                        found = extract_restaurants_from_api_response(data)
                        restaurants.extend(found)
                    except:
                        continue
            
            # Удаляем дубликаты
            unique = {}
            for r in restaurants:
                slug = r.get('slug')
                if slug and slug not in unique:
                    unique[slug] = r
            
            result = list(unique.values())
            print(f"  ✓ Найдено {len(result)} ресторанов в HTML")
            return result
            
    except Exception as e:
        print(f"  ❌ Ошибка парсинга HTML: {e}")
        return []


def save_restaurants_to_csv(restaurants, output_path):
    """Сохраняет рестораны в CSV"""
    if not restaurants:
        print("⚠️  Нет ресторанов для сохранения")
        return
    
    fieldnames = ['slug', 'name', 'address', 'rating', 'cuisine', 'delivery_time', 'min_order', 'url', 'status']
    
    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for r in restaurants:
            writer.writerow({
                'slug': r.get('slug', ''),
                'name': r.get('name', ''),
                'address': r.get('address', ''),
                'rating': r.get('rating', ''),
                'cuisine': ', '.join(r.get('cuisine', [])) if isinstance(r.get('cuisine'), list) else r.get('cuisine', ''),
                'delivery_time': r.get('delivery_time', ''),
                'min_order': r.get('min_order', ''),
                'url': f"https://eda.yandex.kz/almaty/r/{r.get('slug', '')}",
                'status': 'ready'
            })
    
    print(f"\n💾 Сохранено в: {output_path}")
    print(f"   Ресторанов: {len(restaurants)}")


def main():
    parser = argparse.ArgumentParser(
        description='Парсинг всех ресторанов Алматы из Яндекс.Еда'
    )
    parser.add_argument(
        '--out',
        default='exports/yandex_eda_restaurants_almaty.csv',
        help='Путь к выходному CSV файлу'
    )
    parser.add_argument(
        '--limit',
        type=int,
        default=0,
        help='Ограничить количество ресторанов (0 = все)'
    )
    
    args = parser.parse_args()
    
    print("="*60)
    print("🍽️  ПАРСИНГ РЕСТОРАНОВ АЛМАТЫ ИЗ ЯНДЕКС.ЕДА")
    print("="*60)
    
    restaurants = fetch_yandex_eda_catalog()
    
    if not restaurants:
        print("\n❌ Не удалось получить список ресторанов")
        print("\n💡 Альтернативный способ:")
        print("  1. Откройте https://eda.yandex.kz/almaty/restaurants")
        print("  2. Прокрутите страницу вниз до конца")
        print("  3. Откройте DevTools → Network → найдите запросы к API")
        print("  4. Скопируйте URL запроса и добавьте в скрипт")
        return
    
    if args.limit > 0:
        restaurants = restaurants[:args.limit]
        print(f"  ℹ️  Ограничено до {args.limit} ресторанов")
    
    save_restaurants_to_csv(restaurants, args.out)
    
    print("\n" + "="*60)
    print("✅ ГОТОВО!")
    print(f"📊 Всего ресторанов: {len(restaurants)}")
    print("="*60)
    print("\n📌 Следующий шаг:")
    print("  Запустите парсинг меню для этих ресторанов:")
    print(f"  py scripts/delivery_menu_to_mysql_sql.py --links-csv {args.out} ...")


if __name__ == '__main__':
    main()
