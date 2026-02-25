#!/usr/bin/env python3
"""
Тестирование всех возможных delivery API для Шымкента
Яндекс.Еда, Glovo, Chocofood, Wolt и другие
"""

import httpx
import json
from pathlib import Path

# Координаты Шымкента
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901

def test_yandex_eda():
    """Яндекс.Еда API"""
    print("\n[1] ЯНДЕКС.ЕДА")
    print("=" * 60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    # Вариант 1: Каталог ресторанов
    try:
        url = "https://eda.yandex.kz/api/v2/catalog"
        params = {
            'latitude': SHYMKENT_LAT,
            'longitude': SHYMKENT_LON,
            'shippingType': 'delivery'
        }
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url, params=params)
            print(f"  Catalog: {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                places = data.get('payload', {}).get('foundPlace', [])
                print(f"  ✓ Найдено ресторанов: {len(places)}")
                return True
    except Exception as e:
        print(f"  ✗ Catalog error: {e}")
    
    # Вариант 2: Поиск
    try:
        url = "https://eda.yandex.kz/eats/v1/layout-constructor/v1/layout"
        params = {
            'latitude': SHYMKENT_LAT,
            'longitude': SHYMKENT_LON
        }
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url, params=params)
            print(f"  Layout: {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                print(f"  ✓ Получен ответ")
                return True
    except Exception as e:
        print(f"  ✗ Layout error: {e}")
    
    return False

def test_glovo():
    """Glovo API"""
    print("\n[2] GLOVO")
    print("=" * 60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'glovo-api-version': '14',
        'glovo-app-platform': 'web',
        'glovo-app-type': 'customer',
        'glovo-language-code': 'ru'
    }
    
    # Вариант 1: Stores в Шымкенте
    try:
        url = "https://api.glovoapp.com/v3/stores"
        params = {
            'latitude': SHYMKENT_LAT,
            'longitude': SHYMKENT_LON
        }
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url, params=params)
            print(f"  Stores v3: {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                print(f"  ✓ Получен ответ: {list(data.keys())}")
                return True
    except Exception as e:
        print(f"  ✗ Stores v3 error: {e}")
    
    # Вариант 2: Addresses
    try:
        url = "https://api.glovoapp.com/v3/addresses"
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url)
            print(f"  Addresses: {resp.status_code}, {len(resp.content)} bytes")
    except Exception as e:
        print(f"  ✗ Addresses error: {e}")
    
    return False

def test_chocofood():
    """Chocofood API"""
    print("\n[3] CHOCOFOOD")
    print("=" * 60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    # Вариант 1: Рестораны
    try:
        url = "https://api.chocofood.kz/api/v2/restaurants"
        params = {
            'city': 'shymkent',
            'latitude': SHYMKENT_LAT,
            'longitude': SHYMKENT_LON
        }
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url, params=params)
            print(f"  Restaurants: {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                print(f"  ✓ Получен ответ: {list(data.keys())}")
                return True
    except Exception as e:
        print(f"  ✗ Restaurants error: {e}")
    
    # Вариант 2: Cities
    try:
        url = "https://api.chocofood.kz/api/v2/cities"
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url)
            print(f"  Cities: {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200:
                data = resp.json()
                cities = data.get('data', [])
                print(f"  Доступные города: {[c.get('name') for c in cities[:5]]}")
    except Exception as e:
        print(f"  ✗ Cities error: {e}")
    
    return False

def test_menu_kz():
    """Menu.kz API (если есть)"""
    print("\n[4] MENU.KZ")
    print("=" * 60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    try:
        url = "https://menu.kz/api/restaurants"
        params = {
            'city': 'shymkent'
        }
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url, params=params)
            print(f"  API: {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    return False

def test_chocoapp():
    """ChocoApp (альтернативный домен)"""
    print("\n[5] CHOCOAPP")
    print("=" * 60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    try:
        url = "https://app.chocofood.kz/api/restaurants"
        params = {
            'latitude': SHYMKENT_LAT,
            'longitude': SHYMKENT_LON
        }
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url, params=params)
            print(f"  API: {resp.status_code}, {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    return False

def test_wolt_detailed():
    """Wolt - детальная проверка"""
    print("\n[6] WOLT (ДЕТАЛЬНО)")
    print("=" * 60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    # Пробуем получить меню для конкретного ресторана
    test_slugs = [
        "burger-king-hyper-house",  # С preview
        "coffee-boom-zheltoksan"     # Без preview
    ]
    
    for slug in test_slugs:
        print(f"\n  Тест: {slug}")
        
        # Вариант: Pages Restaurant API
        try:
            url = f"https://restaurant-api.wolt.com/v1/pages/restaurant/{slug}"
            params = {
                'lat': SHYMKENT_LAT,
                'lon': SHYMKENT_LON
            }
            with httpx.Client(timeout=10, headers=headers) as client:
                resp = client.get(url, params=params)
                print(f"    Pages: {resp.status_code}, {len(resp.content)} bytes")
                if resp.status_code == 200 and len(resp.content) > 1000:
                    data = resp.json()
                    # Ищем меню в разных местах
                    if 'sections' in data:
                        sections = data['sections']
                        for section in sections:
                            if section.get('name') in ['Menu', 'Меню']:
                                items = section.get('items', [])
                                print(f"    ✓ Найдено блюд в секции: {len(items)}")
                    return True
        except Exception as e:
            print(f"    ✗ Error: {e}")
    
    return False

def test_arbuz():
    """Arbuz.kz (продуктовая доставка, но иногда есть рестораны)"""
    print("\n[7] ARBUZ.KZ")
    print("=" * 60)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json'
    }
    
    try:
        url = "https://arbuz.kz/api/stores"
        with httpx.Client(timeout=10, headers=headers) as client:
            resp = client.get(url)
            print(f"  API: {resp.status_code}, {len(resp.content)} bytes")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    return False

def main():
    print("=" * 80)
    print("ТЕСТИРОВАНИЕ ВСЕХ DELIVERY СЕРВИСОВ ДЛЯ ШЫМКЕНТА")
    print("=" * 80)
    print(f"Координаты: {SHYMKENT_LAT}, {SHYMKENT_LON}")
    
    results = {
        'Яндекс.Еда': test_yandex_eda(),
        'Glovo': test_glovo(),
        'Chocofood': test_chocofood(),
        'Menu.kz': test_menu_kz(),
        'ChocoApp': test_chocoapp(),
        'Wolt': test_wolt_detailed(),
        'Arbuz.kz': test_arbuz()
    }
    
    print("\n" + "=" * 80)
    print("ИТОГИ")
    print("=" * 80)
    
    working = [k for k, v in results.items() if v]
    not_working = [k for k, v in results.items() if not v]
    
    if working:
        print(f"\n✓ РАБОТАЮТ ({len(working)}):")
        for service in working:
            print(f"  - {service}")
    
    if not_working:
        print(f"\n✗ НЕ РАБОТАЮТ ({len(not_working)}):")
        for service in not_working:
            print(f"  - {service}")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    main()
