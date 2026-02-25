"""
Парсинг меню из Wolt с авторизацией через cookies браузера
"""

import httpx
import json
import time
from pathlib import Path

# === КООРДИНАТЫ (из токена - Алматы) ===
# Токен содержит координаты: lat=43.245132&lon=76.954158 (Алматы)
# Используем их для тестов
CITY_LAT = 43.245132
CITY_LON = 76.954158

# Шымкент (если понадобится)
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901

# === АВТОРИЗАЦИЯ WOLT ===
AUTHORIZATION_TOKEN = "Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjY5NTM3OWVlMDAwMDAwMDAwMDAwMDAwMCIsInR5cCI6IngudXNlcitqd3QifQ.eyJhdWQiOlsiZ2lmdC1jYXJkLXNob3AiLCJpbnRlZ3JhdGlvbi1jb25maWctc2VydmljZSIsImxpc3QtZXZlcnl0aGluZy1kYXRhc3RvcmUiLCJ0b3B1cC1zZXJ2aWNlIiwid2xzLWN1c3RvbWVyLXNlcnZpY2UiLCJkYWFzLXB1YmxpYy1hcGkiLCJkaWZmdXNpb24iLCJ3b2x0YXV0aCIsImNvdXJpZXJjbGllbnQiLCJwYXltZW50LXNlcnZpY2UiLCJyZXR1cm5zLWFwaSIsInBlZHJlZ2FsIiwiZS13YWxsZXQtc2VydmljZSIsImFjdGl2aXR5LWh1YiIsIm1lYWwtYmVuZWZpdHMtc2VydmljZSIsInN1YnNjcmlwdGlvbi1zZXJ2aWNlIiwib3JkZXItdHJhY2tpbmciLCJ2ZW51ZS1jb250ZW50LWFwaSIsInBheW1lbnRzLXRpcHMtc2VydmljZSIsIndvbHQtY29tIiwic3VwcG9ydC1mdW5uZWwiLCJjb3Jwb3JhdGUtcG9ydGFsLWFwaSIsInJlc3RhdXJhbnQtYXBpIiwiYWQtaW5zaWdodHMiLCJjb25zdW1lci1hc3NvcnRtZW50IiwibG95YWx0eS1nYXRld2F5Iiwib3JkZXIteHAiLCJjb252ZXJzZS13aWRnZXQtY29uc3VtZXIiLCJsb3lhbHR5LXByb2dyYW0tYXBpIl0sImlzcyI6IndvbHRhdXRoIiwianRpIjoiYmJkYWY3YzRlYWZjMTFmMGI1NjAyYTQxY2M0NWQ3MmQiLCJ1c2VyIjp7ImlkIjoiNjk1ZDAyN2M5NzQzZWRiYjFjOGM3MDJiIiwibmFtZSI6eyJmaXJzdF9uYW1lIjoiUmVzdG9yIiwibGFzdF9uYW1lIjoib25lIn0sImVtYWlsIjoicmVzdG9yb25lMTIzQGdtYWlsLmNvbSIsInJvbGVzIjpbInVzZXIiXSwiZW1haWxfdmVyaWZpZWQiOnRydWUsInBob25lX251bWJlcl92ZXJpZmllZCI6ZmFsc2UsImNvdW50cnkiOiJLQVoiLCJwZWRyZWdhbF9pZCI6IjM4YzExMzk0LThmYzYtNGE3My1iMTZkLWFhMzAwOGI2NWU5OSIsInBlcm1pc3Npb25zIjpbXSwicGhvbmVfbnVtYmVyIjoiKzc3MDUzMDEyNzc1IiwidGVuYW50Ijoid29sdCJ9LCJpYXQiOjE3Njc3MDMxNjUsImV4cCI6MTc2NzcwNDk2NSwiYW1yIjpbXSwic2lkIjoiNjk1ZDAyN2QxZTlhYjNhYTgxYTQxYWFkIn0.2tSeOgtEGjZX9LybyeE6kTjsRTYQ0R3XK1itbgVawb8hMGspVcwiPjVQ5lxjAQwPmzgxd_UnmCWbNc4Rp5J_Qg"

COOKIE_STRING = "ravelinDeviceId=rjs-238154a5-91f7-4a2b-acb5-59972dad969d; _gcl_au=1.1.2070662331.1767011594; _ga=GA1.1.1835131170.1767011595; lastRskxRun=1767011595101; rskxRunCookie=0; rCookie=ji7r0j87j8ad6ojuo97aamjr52wrj; telemetryDeviceId=a6078895-14e6-4f77-a81e-05f1481978cd; __woltUid=a6078895-14e6-4f77-a81e-05f1481978cd; lantern=689a06bf-0357-4a60-84f0-30ae9574d2d8; _yjsu_yjad=1767011601.7e7dec5f-8c48-4603-aed1-7bac0c34c072; _gcl_aw=GCL.1767439975.CjwKCAiAmePKBhAfEiwAU3Ko3F7nvcNYOX7rvuZvIuC6MwOajKsU2bfIGkYTxZfiGIX1XqcVI7qN5BoCGq4QAvD_BwE; _gcl_gs=2.1.k1$i1767439969$u137557686; AwinChannelCookie=other; __woltAnalyticsId=57eccb4d-26d5-4c10-a9a5-0eb32c79993b; telemetrySessionId=57eccb4d-26d5-4c10-a9a5-0eb32c79993b; _clck=127nciv%5E2%5Eg2h%5E0%5E2189; cwc-consents={%22analytics%22:true%2C%22functional%22:true%2C%22interaction%22:{%22bundle%22:%22allow%22}%2C%22marketing%22:true%2C%22updatedAt%22:{%22analytics%22:%222025-12-29T12:33:20.000Z%22%2C%22functional%22:%222025-12-29T12:33:20.000Z%22%2C%22marketing%22:%222025-12-29T12:33:20.000Z%22%2C%22required%22:%222025-12-29T12:33:20.000Z%22%2C%22bundle%22:%222025-12-29T12:33:20.000Z%22}%2C%22userId%22:%22695d027c9743edbb1c8c702b%22%2C%22versions%22:{%22analytics%22:[%22716f579d-563b-43c4-9544-b7744e910922%22%2C%22866de2a7-f093-414c-bc8c-a744f9427c62%22]%2C%22functional%22:[%221ce7c01e-9264-4f9b-9485-4503c936e590%22%2C%22cdcacfa1-9cfe-4a31-970c-93ddf2c42d51%22]%2C%22marketing%22:[%2264deac7c-b440-4f76-a9b6-a8278e44592f%22%2C%22f9b2bbff-5d68-4cac-8585-2d545389fd06%22]%2C%22required%22:[%22581b8464-5d8a-4afa-b728-bb5c0df7f9c4%22%2C%2252a32bca-31d8-4f34-b232-5fb3d9757d2c%22]%2C%22bundle%22:[%226f6e0a18-e3dd-43e8-9e57-7e09f6d90239%22%2C%224900fd93-1d29-4f54-b165-82d98b47c9ce%22]}}; _clsk=1x2s45v%5E1767703477210%5E4%5E1%5Ea.clarity.ms%2Fcollect; _ga_CP7Z2F7NFM=GS2.1.s1767702981$o5$g1$t1767703546$j24$l0$h0; _uetsid=4ea238f0eafc11f0a5f8dbc2106f37d3; _uetvid=8fa52590e4b211f0930359cbf20a3491"

COOKIES = {}


def parse_cookie_string(cookie_str):
    """Парсит строку cookies в словарь"""
    if not cookie_str:
        return {}
    
    cookies = {}
    for item in cookie_str.split(';'):
        item = item.strip()
        if '=' in item:
            key, value = item.split('=', 1)
            cookies[key.strip()] = value.strip()
    return cookies


def fetch_wolt_menu_with_auth(venue_slug):
    """Загружает меню с авторизацией"""
    # Пробуем разные endpoints
    urls = [
        f"https://restaurant-api.wolt.com/v1/pages/venue/{venue_slug}",
        f"https://restaurant-api.wolt.com/v1/pages/restaurant/{venue_slug}",
        f"https://restaurant-api.wolt.com/v4/venues/slug/{venue_slug}/menu",
    ]
    
    # Объединяем cookies
    cookies = COOKIES.copy()
    if COOKIE_STRING:
        cookies.update(parse_cookie_string(COOKIE_STRING))
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Mobile Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ru,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Origin": "https://wolt.com",
        "Referer": f"https://wolt.com/ru/kaz/shymkent/restaurant/{venue_slug}",
        "Authorization": AUTHORIZATION_TOKEN,
        "app-language": "ru",
        "platform": "Web",
        "client-version": "1.16.66",
        "x-wolt-web-clientid": "a6078895-14e6-4f77-a81e-05f1481978cd",
    }
    
    params = {
        "lat": CITY_LAT,
        "lon": CITY_LON
    }
    
    for url in urls:
        try:
            response = httpx.get(
                url, 
                headers=headers, 
                params=params, 
                cookies=cookies,
                timeout=30
            )
            
            print(f"    Trying: {url.split('/')[-2]}/{url.split('/')[-1][:30]}")
            print(f"    Status: {response.status_code}")
            
            if response.status_code != 200:
                continue
            
            print(f"    Content-Type: {response.headers.get('content-type', 'unknown')}")
            print(f"    Response length: {len(response.text)} bytes")
            print(f"    Headers: {dict(response.headers)}")
            
            if len(response.text) == 0:
                continue
            
            data = response.json()
            dishes = []
            
            categories = data.get("categories", [])
            
            for category in categories:
                cat_name = category.get("name", "")
                items = category.get("items", [])
                
                for item in items:
                    price = 0
                    if "baseprice" in item:
                        price = item.get("baseprice", 0) / 100
                    elif "price" in item:
                        price_data = item["price"]
                        if isinstance(price_data, (int, float)):
                            price = price_data
                        elif isinstance(price_data, dict):
                            price = price_data.get("amount", 0) / 100
                    
                    dish = {
                        "name": item.get("name", ""),
                        "price": price,
                        "description": item.get("description", ""),
                        "category": cat_name
                    }
                    dishes.append(dish)
            
            return dishes
            
        except Exception as e:
            print(f"    Error: {e}")
            continue
    
    return []


def test_auth():
    """Тестирует авторизацию на одном ресторане"""
    
    print("=" * 80)
    print("ТЕСТ АВТОРИЗАЦИИ WOLT")
    print("=" * 80)
    
    # Проверяем наличие cookies
    cookies = COOKIES.copy()
    if COOKIE_STRING:
        cookies.update(parse_cookie_string(COOKIE_STRING))
    
    if not cookies:
        print("\n[!] COOKIES НЕ НАСТРОЕНЫ!")
        print("\nИНСТРУКЦИЯ:")
        print("1. Откройте https://wolt.com в браузере")
        print("2. Залогиньтесь (если требуется)")
        print("3. Откройте DevTools (F12)")
        print("4. Перейдите Network -> любой запрос на restaurant-api.wolt.com")
        print("5. Скопируйте заголовок Cookie полностью")
        print("6. Вставьте в COOKIE_STRING в этом скрипте")
        print("\nПРИМЕР:")
        print('COOKIE_STRING = "wolt_session=abc123; authentication_token=xyz789"')
        return
    
    print(f"\n[✓] Найдено cookies: {len(cookies)}")
    for key in cookies.keys():
        print(f"    - {key}")
    
    # Тестируем на первом ресторане из Алматы
    print("\n[*] Тестируем на ресторане: KFC (Алматы)")
    
    menu = fetch_wolt_menu_with_auth("kfc-rozybakieva")
    
    if menu:
        print(f"\n[✓✓✓] УСПЕХ! Получено {len(menu)} блюд!")
        print("\nПримеры блюд:")
        for dish in menu[:5]:
            print(f"  - {dish['name']}: {dish['price']} тг")
        print("\n[✓] Авторизация работает!")
        print("[✓] Можно запускать полный парсинг с меню")
    else:
        print("\n[!] Меню пустое")
        print("[!] Возможные причины:")
        print("    - Cookies устарели")
        print("    - Неправильные cookies")
        print("    - Требуется вход в аккаунт")


def main():
    """Основная функция - обновляет меню для всех ресторанов"""
    
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # Проверяем cookies
    cookies = COOKIES.copy()
    if COOKIE_STRING:
        cookies.update(parse_cookie_string(COOKIE_STRING))
    
    if not cookies:
        print("[!] Сначала настройте COOKIES и запустите test_auth()")
        test_auth()
        return
    
    # Загружаем результаты
    input_file = exports_dir / "shymkent_wolt_2gis_full.json"
    
    if not input_file.exists():
        print(f"[!] Файл {input_file.name} не найден!")
        return
    
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    restaurants = data.get("restaurants", [])
    
    print("=" * 80)
    print("ОБНОВЛЕНИЕ МЕНЮ С АВТОРИЗАЦИЕЙ")
    print("=" * 80)
    print(f"Ресторанов: {len(restaurants)}")
    
    stats = {
        "total": len(restaurants),
        "updated": 0,
        "with_menu": 0,
        "total_dishes": 0
    }
    
    for i, rest in enumerate(restaurants, 1):
        wolt_data = rest.get("wolt_data", {})
        name = wolt_data.get("name", "")
        slug = wolt_data.get("slug", "")
        
        # Пропускаем если уже есть меню
        if rest.get("menu") and len(rest["menu"]) > 0:
            stats["with_menu"] += 1
            stats["total_dishes"] += len(rest["menu"])
            continue
        
        print(f"\n[{i}/{len(restaurants)}] {name[:60]}")
        
        menu = fetch_wolt_menu_with_auth(slug)
        
        if menu:
            rest["menu"] = menu
            stats["updated"] += 1
            stats["with_menu"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] {len(menu)} блюд")
        else:
            print(f"    [-] Пусто")
        
        time.sleep(0.5)
        
        # Сохранение каждые 10
        if i % 10 == 0:
            output_file = exports_dir / "shymkent_wolt_2gis_WITH_MENUS.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump({
                    "stats": stats,
                    "restaurants": restaurants
                }, f, ensure_ascii=False, indent=2)
            
            print(f"\n[STATS] С меню: {stats['with_menu']}/{len(restaurants)}")
            print(f"        Блюд: {stats['total_dishes']}")
    
    # Финал
    print("\n" + "=" * 80)
    print("ИТОГО")
    print("=" * 80)
    print(f"Обновлено: {stats['updated']}")
    print(f"С меню: {stats['with_menu']}")
    print(f"Блюд: {stats['total_dishes']}")
    
    output_file = exports_dir / "shymkent_wolt_2gis_WITH_MENUS.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "stats": stats,
            "restaurants": restaurants
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Сохранено: {output_file.name}")


if __name__ == "__main__":
    # Раскомментируйте нужную функцию:
    
    # 1. Сначала тестируем авторизацию:
    test_auth()
    
    # 2. Если тест прошел успешно, запускаем полный парсинг:
    # main()
