"""
Парсинг ресторанов + меню из Wolt (Шымкент)
Wolt активно работает в Казахстане и может иметь данные для Шымкента
"""

import httpx
import json
import time
from pathlib import Path

# === КООРДИНАТЫ ШЫМКЕНТА ===
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901

# === API 2GIS ===
API_2GIS = "f405caee-425c-48c4-8b7d-d18128b938f0"


def normalize_name_for_2gis(name):
    """Убирает суффиксы для поиска в 2GIS"""
    suffixes = [", кафе", ", ресторан", ", бар", ", пиццерия", ", кофейня", ", столовая"]
    normalized = name
    for suffix in suffixes:
        if normalized.lower().endswith(suffix):
            normalized = normalized[:-len(suffix)]
            break
    return normalized.strip()


def fetch_wolt_restaurants():
    """
    Получить рестораны из Wolt для Шымкента
    """
    # Wolt API endpoint для поиска ресторанов
    url = "https://restaurant-api.wolt.com/v1/pages/restaurants"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Accept-Language": "ru-RU,ru;q=0.9",
        "Origin": "https://wolt.com",
        "Referer": "https://wolt.com/",
    }
    
    # Параметры запроса
    params = {
        "lat": SHYMKENT_LAT,
        "lon": SHYMKENT_LON
    }
    
    print(f"[*] Загружаем каталог Wolt (Шымкент)...")
    print(f"    URL: {url}")
    print(f"    Координаты: {SHYMKENT_LAT}, {SHYMKENT_LON}")
    
    try:
        response = httpx.get(url, headers=headers, params=params, timeout=30, follow_redirects=True)
        print(f"    Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"    [!] Response: {response.text[:500]}")
            
            # Пробуем альтернативный endpoint
            print(f"    [*] Пробуем альтернативный API...")
            url2 = "https://consumer-api.wolt.com/v1/pages/restaurants"
            response = httpx.get(url2, headers=headers, params=params, timeout=30)
            print(f"    Status (v2): {response.status_code}")
            
            if response.status_code != 200:
                # Третья попытка - через поиск городов
                print(f"    [*] Ищем Шымкент в списке городов Wolt...")
                url3 = "https://consumer-api.wolt.com/v1/cities"
                response = httpx.get(url3, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    cities = response.json()
                    print(f"    [✓] Получено {len(cities)} городов")
                    
                    # Ищем Шымкент
                    shymkent_city = None
                    for city in cities:
                        name = city.get("name", "").lower()
                        if "shym" in name or "шым" in name:
                            shymkent_city = city
                            print(f"    [✓] Найден: {city.get('name')}, slug: {city.get('slug')}")
                            break
                    
                    if shymkent_city:
                        # Пробуем загрузить рестораны по slug города
                        city_slug = shymkent_city.get("slug")
                        url4 = f"https://restaurant-api.wolt.com/v1/pages/restaurants?lat={SHYMKENT_LAT}&lon={SHYMKENT_LON}"
                        response = httpx.get(url4, headers=headers, timeout=30)
                        print(f"    Status (city): {response.status_code}")
                
                if response.status_code != 200:
                    return []
        
        data = response.json()
        
        # Извлекаем рестораны из структуры Wolt
        restaurants = []
        
        # Wolt возвращает данные в sections
        if "sections" in data:
            for section in data["sections"]:
                items = section.get("items", [])
                for item in items:
                    venue = item.get("venue", {})
                    if venue and "slug" in venue:
                        restaurants.append(venue)
        
        # Альтернативная структура
        elif "results" in data:
            for result in data["results"]:
                if "venue" in result:
                    restaurants.append(result["venue"])
        
        # Еще вариант
        elif "venues" in data:
            restaurants = data["venues"]
        
        print(f"    [✓] Найдено {len(restaurants)} ресторанов")
        return restaurants
        
    except Exception as e:
        print(f"    [X] Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return []


def fetch_wolt_menu(venue_slug):
    """Получить меню ресторана из Wolt"""
    # Пробуем разные версии API
    urls = [
        f"https://restaurant-api.wolt.com/v4/venues/slug/{venue_slug}/menu",
        f"https://restaurant-api.wolt.com/v3/venues/slug/{venue_slug}/menu",
        f"https://restaurant-api.wolt.com/v1/venues/slug/{venue_slug}/menu",
        f"https://consumer-api.wolt.com/v1/pages/venue/{venue_slug}/menu"
    ]
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Origin": "https://wolt.com",
        "Referer": f"https://wolt.com/ru/kaz/shymkent/restaurant/{venue_slug}"
    }
    
    params = {
        "lat": SHYMKENT_LAT,
        "lon": SHYMKENT_LON
    }
    
    for url in urls:
        try:
            response = httpx.get(url, headers=headers, params=params, timeout=30)
            if response.status_code != 200:
                continue
            
            data = response.json()
            dishes = []
            
            # Wolt структура: categories -> items
            categories = data.get("categories", [])
            
            # Альтернативная структура
            if not categories and "menu" in data:
                categories = data["menu"].get("categories", [])
            
            # Еще вариант
            if not categories and "items" in data:
                categories = data.get("items", [])
            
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
                    
                    # Извлекаем URL изображения
                    if "image" in item:
                        image_data = item["image"]
                        if isinstance(image_data, str):
                            dish["image"] = image_data
                        elif isinstance(image_data, dict):
                            dish["image"] = image_data.get("url", "")
                    
                    dishes.append(dish)
            
            if dishes:
                return dishes
                
        except:
            continue
    
    return []


def search_in_2gis(restaurant_name):
    """Поиск ресторана в 2GIS"""
    url = "https://catalog.api.2gis.com/3.0/items"
    
    search_query = normalize_name_for_2gis(restaurant_name) + " Шымкент"
    
    params = {
        "key": API_2GIS,
        "q": search_query,
        "location": f"{SHYMKENT_LON},{SHYMKENT_LAT}",
        "radius": 15000,
        "type": "branch",
        "page_size": 5
    }
    
    try:
        response = httpx.get(url, params=params, timeout=10)
        if response.status_code != 200:
            return None
        
        data = response.json()
        items = data.get("result", {}).get("items", [])
        
        if not items:
            return None
        
        item = items[0]
        
        result = {
            "name_2gis": item.get("name", ""),
            "address": item.get("address_name", ""),
            "two_gis_id": item.get("id", ""),
            "latitude": None,
            "longitude": None,
            "phone": None
        }
        
        point = item.get("point", {})
        if point:
            result["latitude"] = point.get("lat")
            result["longitude"] = point.get("lon")
        
        contacts = item.get("contact_groups", [])
        for group in contacts:
            for contact in group.get("contacts", []):
                if contact.get("type") == "phone":
                    result["phone"] = contact.get("text")
                    break
            if result["phone"]:
                break
        
        return result
    except:
        return None


def main():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # ШАГ 1: Получаем рестораны из Wolt
    print("=" * 80)
    print("ШАГ 1: ЗАГРУЗКА КАТАЛОГА WOLT (ШЫМКЕНТ)")
    print("=" * 80)
    
    wolt_restaurants = fetch_wolt_restaurants()
    
    if not wolt_restaurants:
        print("\n[!] Не удалось загрузить рестораны из Wolt")
        print("[!] Возможные причины:")
        print("    - Wolt не работает в Шымкенте")
        print("    - Неправильный endpoint API")
        print("    - Требуется другой формат запроса")
        return
    
    print(f"\n[✓] Получено {len(wolt_restaurants)} ресторанов")
    
    # Сохраняем каталог
    catalog_file = exports_dir / "shymkent_wolt_catalog.json"
    with open(catalog_file, "w", encoding="utf-8") as f:
        json.dump(wolt_restaurants, f, ensure_ascii=False, indent=2)
    print(f"[✓] Каталог сохранён: {catalog_file.name}")
    
    # ШАГ 2: Загружаем меню + ищем в 2GIS
    print("\n" + "=" * 80)
    print("ШАГ 2: ЗАГРУЗКА МЕНЮ + ПОИСК В 2GIS")
    print("=" * 80)
    
    results = []
    stats = {
        "total": len(wolt_restaurants),
        "with_menu": 0,
        "found_in_2gis": 0,
        "total_dishes": 0
    }
    
    for i, restaurant in enumerate(wolt_restaurants, 1):
        name = restaurant.get("name", "Без названия")
        slug = restaurant.get("slug", "")
        
        if not slug:
            continue
        
        print(f"\n[{i}/{len(wolt_restaurants)}] {name[:60]}")
        
        result = {
            "wolt_data": restaurant,
            "menu": [],
            "gis_data": None
        }
        
        # 2.1. Загружаем меню
        print(f"    [*] Загружаем меню (slug: {slug})...")
        menu = fetch_wolt_menu(slug)
        
        if menu:
            result["menu"] = menu
            stats["with_menu"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] Меню: {len(menu)} блюд")
        else:
            print(f"    [-] Меню пустое")
        
        time.sleep(0.3)
        
        # 2.2. Ищем в 2GIS
        print(f"    [*] Ищем в 2GIS...")
        gis_data = search_in_2gis(name)
        
        if gis_data:
            result["gis_data"] = gis_data
            stats["found_in_2gis"] += 1
            print(f"    [✓] 2GIS: {gis_data['name_2gis'][:50]}")
            if gis_data['address']:
                print(f"        {gis_data['address'][:60]}")
        else:
            print(f"    [-] Не найден в 2GIS")
        
        results.append(result)
        time.sleep(0.2)
        
        # Промежуточное сохранение
        if i % 10 == 0:
            temp_file = exports_dir / "shymkent_wolt_full_TEMP.json"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            print(f"\n[STATS] Обработано: {i}/{stats['total']}")
            print(f"        С меню: {stats['with_menu']}")
            print(f"        В 2GIS: {stats['found_in_2gis']}")
            print(f"        Блюд: {stats['total_dishes']}")
    
    # ФИНАЛ
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов: {stats['total']}")
    print(f"С меню: {stats['with_menu']} ({stats['with_menu']/stats['total']*100:.1f}%)")
    print(f"Найдено в 2GIS: {stats['found_in_2gis']} ({stats['found_in_2gis']/stats['total']*100:.1f}%)")
    print(f"Всего блюд: {stats['total_dishes']}")
    print("=" * 80)
    
    # Сохраняем финальный результат
    output_file = exports_dir / "shymkent_wolt_2gis_full.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "stats": stats,
            "restaurants": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Результаты сохранены: {output_file}")
    
    # Удаляем временный файл
    temp_file = exports_dir / "shymkent_wolt_full_TEMP.json"
    if temp_file.exists():
        temp_file.unlink()
    
    print("\n[NEXT] Если данные получены, запустите скрипт для генерации SQL")


if __name__ == "__main__":
    main()
