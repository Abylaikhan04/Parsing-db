#!/usr/bin/env python3
"""
Тестирование Wolt API для получения меню
Пробуем разные endpoint'ы и заголовки
"""

import httpx
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

def test_menu_api():
    """Тестируем разные варианты API"""
    
    # Тестовый ресторан БЕЗ preview меню
    test_slug = "coffee-boom-zheltoksan"
    
    print("=" * 80)
    print("ТЕСТИРОВАНИЕ WOLT MENU API")
    print("=" * 80)
    print(f"Тестовый ресторан: {test_slug}")
    print()
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'ru-RU,ru;q=0.9',
        'Origin': 'https://wolt.com',
        'Referer': f'https://wolt.com/ru/kaz/shymkent/restaurant/{test_slug}'
    }
    
    # Вариант 1: Menu API v1
    print("[1] Тестирую: Menu API v1")
    url1 = f"https://restaurant-api.wolt.com/v1/pages/restaurant/{test_slug}/menu"
    try:
        with httpx.Client(headers=headers, timeout=10) as client:
            resp = client.get(url1)
            print(f"    Status: {resp.status_code}")
            print(f"    Size: {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                print(f"    ✓ JSON получен!")
                print(f"    Keys: {list(data.keys())}")
                # Сохраняем для анализа
                with open(BASE_DIR / "exports" / "test_menu_v1.json", 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                return True
    except Exception as e:
        print(f"    ✗ Ошибка: {e}")
    print()
    
    # Вариант 2: Menu API v4
    print("[2] Тестирую: Menu API v4")
    url2 = f"https://restaurant-api.wolt.com/v4/venues/slug/{test_slug}/menu"
    try:
        with httpx.Client(headers=headers, timeout=10) as client:
            resp = client.get(url2)
            print(f"    Status: {resp.status_code}")
            print(f"    Size: {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                print(f"    ✓ JSON получен!")
                print(f"    Keys: {list(data.keys())}")
                with open(BASE_DIR / "exports" / "test_menu_v4.json", 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                return True
    except Exception as e:
        print(f"    ✗ Ошибка: {e}")
    print()
    
    # Вариант 3: Pages API (как для каталога но для конкретного ресторана)
    print("[3] Тестирую: Pages API")
    url3 = f"https://restaurant-api.wolt.com/v1/pages/restaurant/{test_slug}"
    try:
        with httpx.Client(headers=headers, timeout=10) as client:
            resp = client.get(url3)
            print(f"    Status: {resp.status_code}")
            print(f"    Size: {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                print(f"    ✓ JSON получен!")
                print(f"    Keys: {list(data.keys())}")
                with open(BASE_DIR / "exports" / "test_menu_pages.json", 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                return True
    except Exception as e:
        print(f"    ✗ Ошибка: {e}")
    print()
    
    # Вариант 4: Venue API
    print("[4] Тестирую: Venue API")
    url4 = f"https://restaurant-api.wolt.com/v1/venue/slug/{test_slug}"
    try:
        with httpx.Client(headers=headers, timeout=10) as client:
            resp = client.get(url4)
            print(f"    Status: {resp.status_code}")
            print(f"    Size: {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                print(f"    ✓ JSON получен!")
                print(f"    Keys: {list(data.keys())}")
                with open(BASE_DIR / "exports" / "test_menu_venue.json", 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                return True
    except Exception as e:
        print(f"    ✗ Ошибка: {e}")
    print()
    
    # Вариант 5: Menu с lat/lon параметрами
    print("[5] Тестирую: Menu API с координатами")
    url5 = f"https://restaurant-api.wolt.com/v1/pages/restaurant/{test_slug}?lat=42.3417&lon=69.5901"
    try:
        with httpx.Client(headers=headers, timeout=10) as client:
            resp = client.get(url5)
            print(f"    Status: {resp.status_code}")
            print(f"    Size: {len(resp.content)} bytes")
            if resp.status_code == 200 and len(resp.content) > 100:
                data = resp.json()
                print(f"    ✓ JSON получен!")
                print(f"    Keys: {list(data.keys())}")
                with open(BASE_DIR / "exports" / "test_menu_coords.json", 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                return True
    except Exception as e:
        print(f"    ✗ Ошибка: {e}")
    print()
    
    return False

if __name__ == "__main__":
    success = test_menu_api()
    print()
    print("=" * 80)
    if success:
        print("✓ Найден рабочий API endpoint!")
        print("Проверьте exports/test_menu_*.json для анализа структуры")
    else:
        print("✗ Ни один endpoint не вернул данные")
        print("Возможно нужна авторизация или другой подход")
    print("=" * 80)
