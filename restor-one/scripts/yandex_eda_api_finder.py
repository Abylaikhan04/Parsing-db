#!/usr/bin/env python3
"""
Находит API endpoints Яндекс.Еды, перехватывая Network запросы браузера.
Затем использует найденные API для получения ресторанов и меню.

Usage:
    python yandex_eda_api_finder.py --out restaurants.csv
"""

import argparse
import json
import re
import time
import httpx
from urllib.parse import urlparse, parse_qs


def find_yandex_eda_api():
    """
    Анализирует известные паттерны API Яндекс.Еды.
    Возвращает список возможных endpoints.
    """
    print("🔍 Ищу API endpoints Яндекс.Еды...")
    
    # Известные паттерны API Яндекс.Еды (из анализа сайта)
    base_domains = [
        "eda.yandex.kz",
        "eda.yandex.ru", 
        "eats-catalog.eda.yandex.net",
        "eats.yandex.net",
    ]
    
    api_patterns = [
        "/api/v2/catalog",
        "/api/v2/menu/retrieve",
        "/api/v2/places/search",
        "/eats/v1/places/retrieve",
        "/eats-catalog/places/list",
        "/4.0/restapp-front/eats-catalog/v1/place",
    ]
    
    # Тестируем известные endpoints
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'ru-RU,ru;q=0.9',
        'x-platform': 'desktop_web',
        'x-app-version': '1.0.0',
    }
    
    # Координаты центра Алматы
    almaty_coords = {
        'latitude': 43.238293,
        'longitude': 76.889709,
    }
    
    working_endpoints = []
    
    for domain in base_domains:
        for pattern in api_patterns:
            url = f"https://{domain}{pattern}"
            
            try:
                print(f"  Проверяю: {url[:70]}...")
                with httpx.Client(timeout=10, follow_redirects=True) as client:
                    # Пробуем GET запрос
                    response = client.get(url, headers=headers, params=almaty_coords)
                    
                    if response.status_code in [200, 201]:
                        try:
                            data = response.json()
                            if data:  # Если получили JSON
                                print(f"    ✓ Работает! Status: {response.status_code}")
                                working_endpoints.append({
                                    'url': url,
                                    'method': 'GET',
                                    'sample_response': str(data)[:200]
                                })
                        except:
                            pass
                    
            except Exception as e:
                continue
    
    if working_endpoints:
        print(f"\n✅ Найдено {len(working_endpoints)} рабочих API endpoints!")
        return working_endpoints
    else:
        print("\n⚠️  Не удалось найти рабочие API через стандартные паттерны")
        return []


def fetch_with_discovered_api(endpoints):
    """
    Использует найденные API endpoints для получения данных.
    """
    print("\n📡 Получаю данные через найденные API...")
    
    for endpoint_info in endpoints:
        url = endpoint_info['url']
        print(f"\n  Использую: {url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
            'x-platform': 'desktop_web',
        }
        
        params = {
            'latitude': 43.238293,
            'longitude': 76.889709,
        }
        
        try:
            with httpx.Client(timeout=30, follow_redirects=True) as client:
                response = client.get(url, headers=headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Анализируем структуру ответа
                    print(f"  ✓ Получен ответ, размер: {len(json.dumps(data))} байт")
                    
                    # Сохраняем в файл для анализа
                    with open('yandex_api_response.json', 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    
                    print(f"  💾 Ответ сохранен в: yandex_api_response.json")
                    print(f"  📊 Анализирую структуру...")
                    
                    # Пытаемся извлечь рестораны
                    restaurants = extract_restaurants_recursive(data)
                    
                    if restaurants:
                        print(f"  ✅ Найдено {len(restaurants)} ресторанов!")
                        return restaurants
                    else:
                        print(f"  ⚠️  Рестораны не найдены в ответе")
                        
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
            continue
    
    return []


def extract_restaurants_recursive(obj, path="root"):
    """
    Рекурсивно ищет рестораны в JSON структуре.
    """
    restaurants = []
    
    if isinstance(obj, dict):
        # Проверяем, похож ли этот объект на ресторан
        if looks_like_restaurant_data(obj):
            rest = extract_restaurant_info(obj)
            if rest:
                restaurants.append(rest)
        
        # Рекурсия по всем полям
        for key, value in obj.items():
            found = extract_restaurants_recursive(value, f"{path}.{key}")
            restaurants.extend(found)
    
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found = extract_restaurants_recursive(item, f"{path}[{i}]")
            restaurants.extend(found)
    
    return restaurants


def looks_like_restaurant_data(obj):
    """
    Проверяет, похожи ли данные на информацию о ресторане.
    """
    if not isinstance(obj, dict):
        return False
    
    # Ключевые поля ресторана
    name_fields = ['name', 'title', 'business', 'brand']
    id_fields = ['id', 'slug', 'place_id', 'placeId']
    
    has_name = any(k in obj for k in name_fields)
    has_id = any(k in obj for k in id_fields)
    
    # Должна быть разумная структура
    reasonable_size = 2 <= len(obj) <= 100
    
    return has_name and has_id and reasonable_size


def extract_restaurant_info(obj):
    """
    Извлекает информацию о ресторане из объекта.
    """
    # Пытаемся найти имя
    name = (obj.get('name') or obj.get('title') or 
            obj.get('business', {}).get('name') or 
            obj.get('brand', {}).get('name') or '')
    
    # ID/slug
    slug = (obj.get('slug') or obj.get('id') or 
            obj.get('place_id') or obj.get('placeId') or '')
    
    if not name or not slug:
        return None
    
    return {
        'slug': str(slug),
        'name': name,
        'address': extract_address_from_obj(obj),
        'rating': obj.get('rating', obj.get('stars', 0)),
        'data': obj  # Сохраняем полные данные
    }


def extract_address_from_obj(obj):
    """
    Извлекает адрес из объекта.
    """
    if 'address' in obj:
        addr = obj['address']
        if isinstance(addr, str):
            return addr
        elif isinstance(addr, dict):
            return (addr.get('full') or addr.get('short') or 
                   addr.get('text') or addr.get('formatted') or '')
    
    if 'location' in obj:
        loc = obj['location']
        if isinstance(loc, dict) and 'address' in loc:
            return str(loc['address'])
    
    return ''


def main():
    parser = argparse.ArgumentParser(
        description='Автоматический поиск и использование API Яндекс.Еды'
    )
    parser.add_argument(
        '--out',
        default='exports/yandex_restaurants_from_api.csv',
        help='Путь к выходному CSV файлу'
    )
    
    args = parser.parse_args()
    
    print("="*70)
    print("🔍 АВТОМАТИЧЕСКИЙ ПОИСК API ЯНДЕКС.ЕДЫ")
    print("="*70)
    
    # Шаг 1: Находим рабочие API endpoints
    endpoints = find_yandex_eda_api()
    
    if not endpoints:
        print("\n" + "="*70)
        print("❌ API endpoints не найдены автоматически")
        print("="*70)
        print("\n💡 ПЛАН Б - Ручной поиск API:")
        print("  1. Откройте https://eda.yandex.kz/almaty в браузере")
        print("  2. Откройте DevTools (F12) → вкладка Network")
        print("  3. Обновите страницу")
        print("  4. Найдите запросы к API (фильтр: XHR/Fetch)")
        print("  5. Найдите запрос который возвращает список ресторанов")
        print("  6. Скопируйте URL и отправьте мне")
        return
    
    # Шаг 2: Используем найденные API
    restaurants = fetch_with_discovered_api(endpoints)
    
    if restaurants:
        print(f"\n✅ Успешно получено {len(restaurants)} ресторанов через API!")
        
        # Сохраняем результат
        import csv
        with open(args.out, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['restaurant_id', 'slug', 'name', 'address', 'rating', 'url', 'platform', 'status'])
            writer.writeheader()
            
            for i, r in enumerate(restaurants, 1):
                writer.writerow({
                    'restaurant_id': i,
                    'slug': r['slug'],
                    'name': r['name'],
                    'address': r.get('address', ''),
                    'rating': r.get('rating', ''),
                    'url': f"https://eda.yandex.kz/almaty/r/{r['slug']}",
                    'platform': 'yandex',
                    'status': 'ready'
                })
        
        print(f"💾 Сохранено в: {args.out}")
    else:
        print("\n⚠️  Не удалось получить рестораны через найденные API")


if __name__ == '__main__':
    main()
