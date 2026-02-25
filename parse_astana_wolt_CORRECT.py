"""
Правильный парсер Wolt для Астаны (Nur-Sultan)
Использует реальные заголовки из браузера и город nur-sultan
"""
import json
import time
import re
import httpx
from pathlib import Path

# КООРДИНАТЫ АСТАНЫ
ASTANA_LAT = 51.169392
ASTANA_LON = 71.449074

# ВАЖНО: Wolt использует "nur-sultan" для Астаны!
CITY_SLUG = "nur-sultan"


def get_wolt_headers(session_id=None):
    """Заголовки как в реальном браузере"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Mobile Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ru,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Origin": "https://wolt.com",
        "Referer": "https://wolt.com/",
        "Platform": "Web",
        "Client-Version": "1.16.71-PR20546",
        "ClientVersionNumber": "1.16.71-PR20546",
        "App-Language": "ru",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
    }
    
    if session_id:
        headers["W-Wolt-Session-Id"] = session_id
    
    return headers


def fetch_restaurants_catalog():
    """Загружает каталог ресторанов через API"""
    url = "https://restaurant-api.wolt.com/v1/pages/restaurants"
    
    params = {
        "lat": ASTANA_LAT,
        "lon": ASTANA_LON
    }
    
    print(f"[*] Загружаем каталог ресторанов ({CITY_SLUG})...")
    print(f"    URL: {url}")
    print(f"    Координаты: {ASTANA_LAT}, {ASTANA_LON}")
    
    try:
        response = httpx.get(
            url, 
            headers=get_wolt_headers(), 
            params=params, 
            timeout=30,
            follow_redirects=True
        )
        
        print(f"    HTTP Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"    [!] Ошибка: {response.text[:500]}")
            return []
        
        data = response.json()
        restaurants = []
        
        # Извлекаем рестораны из секций
        if "sections" in data:
            for section in data["sections"]:
                items = section.get("items", [])
                for item in items:
                    venue = item.get("venue", {})
                    if venue and "slug" in venue:
                        restaurants.append(venue)
        
        print(f"    [✓] Найдено {len(restaurants)} ресторанов")
        return restaurants
        
    except Exception as e:
        print(f"    [X] Ошибка: {e}")
        return []


def fetch_menu_api(slug):
    """Пытается получить меню через разные API endpoints"""
    endpoints = [
        f"https://restaurant-api.wolt.com/v4/venues/slug/{slug}/menu",
        f"https://restaurant-api.wolt.com/v3/venues/slug/{slug}/menu",
        f"https://restaurant-api.wolt.com/v1/venues/slug/{slug}/menu",
        f"https://consumer-api.wolt.com/v1/pages/venue/{slug}/menu"
    ]
    
    params = {
        "lat": ASTANA_LAT,
        "lon": ASTANA_LON
    }
    
    for url in endpoints:
        try:
            response = httpx.get(
                url,
                headers=get_wolt_headers(),
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return parse_menu_from_api(data), "api"
        except:
            continue
    
    return [], "api_failed"


def fetch_menu_html(slug):
    """Получает меню из HTML страницы ресторана"""
    url = f"https://wolt.com/ru/kaz/{CITY_SLUG}/restaurant/{slug}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=30, follow_redirects=True)
        
        if response.status_code != 200:
            return [], "html_failed"
        
        html = response.text
        dishes = parse_menu_from_html(html)
        
        return dishes, "html"
        
    except Exception as e:
        return [], "html_failed"


def parse_menu_from_api(data):
    """Парсит меню из JSON API"""
    dishes = []
    
    if not data:
        return dishes
    
    try:
        categories = data.get("categories", [])
        
        # Альтернативная структура
        if not categories and "menu" in data:
            categories = data["menu"].get("categories", [])
        
        for category in categories:
            cat_name = category.get("name", "")
            items = category.get("items", [])
            
            for item in items:
                # Разные форматы цен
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
                    "category": cat_name,
                    "image": ""
                }
                
                # URL изображения
                if "image" in item:
                    image_data = item["image"]
                    if isinstance(image_data, str):
                        dish["image"] = image_data
                    elif isinstance(image_data, dict):
                        dish["image"] = image_data.get("url", "")
                
                if dish["name"]:
                    dishes.append(dish)
                    
    except Exception as e:
        print(f"        [!] Ошибка парсинга API: {e}")
    
    return dishes


def parse_menu_from_html(html):
    """Парсит меню из HTML страницы"""
    dishes = []
    
    # Ищем JSON с данными в HTML
    patterns = [
        r'window\.__INITIAL_STATE__\s*=\s*({.+?});',
        r'window\.__PRELOADED_STATE__\s*=\s*({.+?});',
        r'"menu":\s*({.+?"categories".+?})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html, re.DOTALL)
        if match:
            try:
                json_str = match.group(1)
                data = json.loads(json_str)
                
                categories = []
                
                if "menu" in data:
                    menu_data = data["menu"]
                    if "categories" in menu_data:
                        categories = menu_data["categories"]
                elif "categories" in data:
                    categories = data["categories"]
                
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
                            "category": cat_name,
                            "image": ""
                        }
                        
                        if "image" in item:
                            image_data = item["image"]
                            if isinstance(image_data, str):
                                dish["image"] = image_data
                            elif isinstance(image_data, dict):
                                dish["image"] = image_data.get("url", "")
                        
                        if dish["name"]:
                            dishes.append(dish)
                
                if dishes:
                    return dishes
                    
            except Exception as e:
                continue
    
    return dishes


def main():
    print("=" * 80)
    print("ПАРСИНГ WOLT - АСТАНА (NUR-SULTAN)")
    print("=" * 80)
    
    # ШАГ 1: Загружаем каталог ресторанов (или используем существующий)
    catalog_file = Path("astana_wolt_restaurants.json")
    
    if catalog_file.exists():
        print(f"[*] Используем существующий каталог: {catalog_file}")
        with open(catalog_file, "r", encoding="utf-8") as f:
            restaurants = json.load(f)
        print(f"[✓] Загружено {len(restaurants)} ресторанов")
    else:
        restaurants = fetch_restaurants_catalog()
        if restaurants:
            with open(catalog_file, "w", encoding="utf-8") as f:
                json.dump(restaurants, f, ensure_ascii=False, indent=2)
            print(f"[✓] Каталог сохранён: {catalog_file}")
        else:
            print("[!] Не удалось загрузить каталог")
            return
    
    # ШАГ 2: Загружаем меню
    progress_file = Path("astana_menus_progress_CORRECT.json")
    
    if progress_file.exists():
        print(f"[*] Загружаем прогресс...")
        with open(progress_file, "r", encoding="utf-8") as f:
            progress = json.load(f)
        print(f"[✓] Загружено {len(progress)} записей")
    else:
        progress = {}
    
    print("\n" + "=" * 80)
    print("ЗАГРУЗКА МЕНЮ")
    print("=" * 80)
    
    stats = {
        "total": len(restaurants),
        "processed": len(progress),
        "api_success": sum(1 for v in progress.values() if v.get("method") == "api"),
        "html_success": sum(1 for v in progress.values() if v.get("method") == "html"),
        "failed": sum(1 for v in progress.values() if "failed" in v.get("method", "")),
        "total_dishes": sum(len(v.get("menu", [])) for v in progress.values())
    }
    
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant.get("name", "Без названия")
        slug = restaurant.get("slug", "")
        
        # Пропускаем обработанные
        if slug in progress:
            continue
        
        if not slug:
            progress[slug] = {
                "name": name,
                "error": "no_slug",
                "menu": [],
                "method": "none"
            }
            continue
        
        print(f"\n[{i}/{len(restaurants)}] {name[:60]}")
        print(f"    Slug: {slug}")
        
        # Сначала пробуем API
        print(f"    [*] Пробуем API...")
        menu, method = fetch_menu_api(slug)
        
        # Если API не сработал, пробуем HTML
        if not menu:
            print(f"    [*] API failed, пробуем HTML...")
            time.sleep(1)
            menu, method = fetch_menu_html(slug)
        
        if menu:
            progress[slug] = {
                "name": name,
                "menu": menu,
                "method": method,
                "restaurant_data": restaurant
            }
            stats["processed"] += 1
            if method == "api":
                stats["api_success"] += 1
            elif method == "html":
                stats["html_success"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] Успех ({method})! Блюд: {len(menu)}")
        else:
            progress[slug] = {
                "name": name,
                "error": method,
                "menu": [],
                "method": method,
                "restaurant_data": restaurant
            }
            stats["failed"] += 1
            stats["processed"] += 1
            print(f"    [-] Не удалось: {method}")
        
        time.sleep(2)  # Пауза между запросами
        
        # Сохраняем каждые 10 ресторанов
        if i % 10 == 0:
            with open(progress_file, "w", encoding="utf-8") as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)
            
            print(f"\n[STATS] Обработано: {stats['processed']}/{stats['total']}")
            print(f"        API успешно: {stats['api_success']}")
            print(f"        HTML успешно: {stats['html_success']}")
            print(f"        Не удалось: {stats['failed']}")
            print(f"        Всего блюд: {stats['total_dishes']}")
    
    # ФИНАЛ
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов: {stats['total']}")
    print(f"Обработано: {stats['processed']}")
    print(f"API успешно: {stats['api_success']}")
    print(f"HTML успешно: {stats['html_success']}")
    print(f"Не удалось: {stats['failed']}")
    print(f"Всего блюд: {stats['total_dishes']}")
    
    with open(progress_file, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)
    print(f"\n[✓] Прогресс сохранён: {progress_file}")
    
    # Сохраняем в формате списка
    results_file = Path("astana_menus_CORRECT.json")
    results = []
    
    for slug, data in progress.items():
        if data.get("menu"):
            results.append({
                "name": data.get("name"),
                "slug": slug,
                "menu": data.get("menu"),
                "method": data.get("method"),
                "restaurant_data": data.get("restaurant_data", {})
            })
    
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[✓] Результаты: {results_file}")
    
    print("\n" + "=" * 80)
    print("[✓] ГОТОВО!")
    print("=" * 80)


if __name__ == "__main__":
    main()
