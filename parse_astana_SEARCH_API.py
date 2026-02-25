"""
Парсинг Wolt Астана через SEARCH API (POST /v1/pages/search)
Использует те же headers что и в браузере
"""
import json
import time
import httpx
from pathlib import Path

# Координаты Астаны
ASTANA_LAT = 51.169392
ASTANA_LON = 71.449074
CITY_SLUG = "nur-sultan"


def get_wolt_headers():
    """Заголовки из реального запроса браузера"""
    return {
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
        "App-Currency-Format": "McKgMjM0LDU2wqDCpA==",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
        "Sec-Ch-Ua": '"Chromium";v="142", "YaBrowser";v="25.12", "Not_A Brand";v="99", "Yowser";v="2.5"',
        "Sec-Ch-Ua-Mobile": "?1",
        "Sec-Ch-Ua-Platform": '"Android"',
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "Content-Type": "application/json",
    }


def search_restaurants(query=""):
    """POST запрос к /v1/pages/search для поиска ресторанов"""
    url = "https://restaurant-api.wolt.com/v1/pages/search"
    
    payload = {
        "lat": ASTANA_LAT,
        "lon": ASTANA_LON,
        "q": query  # Можно оставить пустым для всех ресторанов
    }
    
    try:
        response = httpx.post(
            url,
            headers=get_wolt_headers(),
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            print(f"    [!] HTTP {response.status_code}")
            return None
    except Exception as e:
        print(f"    [!] Ошибка: {e}")
        return None


def fetch_restaurant_page(slug):
    """GET запрос к странице ресторана для получения меню"""
    url = f"https://restaurant-api.wolt.com/v1/pages/venue/{slug}"
    
    params = {
        "lat": ASTANA_LAT,
        "lon": ASTANA_LON
    }
    
    try:
        response = httpx.get(
            url,
            headers=get_wolt_headers(),
            params=params,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return parse_menu_from_venue_page(data)
        else:
            return [], "venue_api_failed"
    except Exception as e:
        return [], "venue_api_error"


def parse_menu_from_venue_page(data):
    """Парсит меню из /v1/pages/venue/{slug}"""
    dishes = []
    
    if not data:
        return dishes
    
    try:
        # Ищем sections с меню
        sections = data.get("sections", [])
        
        for section in sections:
            # Ищем секции типа 'list' (обычно это меню)
            if section.get("type") != "list":
                continue
            
            items = section.get("items", [])
            
            for item in items:
                # Проверяем что это блюдо (имеет venue = False или отсутствует)
                if item.get("venue"):
                    continue  # Это ссылка на ресторан, а не блюдо
                
                # Берём данные из 'link' если есть или сразу из item
                dish_data = item.get("link", {})
                if not dish_data:
                    dish_data = item
                
                name = dish_data.get("name", item.get("name", ""))
                if not name:
                    continue
                
                # Ищем цену
                price = 0
                if "baseprice" in dish_data:
                    price = dish_data.get("baseprice", 0) / 100
                elif "price" in dish_data:
                    price_data = dish_data["price"]
                    if isinstance(price_data, (int, float)):
                        price = price_data / 100
                    elif isinstance(price_data, dict):
                        price = price_data.get("amount", 0) / 100
                
                dish = {
                    "name": name,
                    "price": price,
                    "description": dish_data.get("description", ""),
                    "category": section.get("title", ""),
                    "image": ""
                }
                
                # URL изображения
                if "image" in dish_data:
                    image_data = dish_data["image"]
                    if isinstance(image_data, str):
                        dish["image"] = image_data
                    elif isinstance(image_data, dict):
                        dish["image"] = image_data.get("url", "")
                
                if dish["name"]:
                    dishes.append(dish)
    
    except Exception as e:
        print(f"        [!] Ошибка парсинга: {e}")
    
    return dishes


def main():
    print("=" * 80)
    print("WOLT АСТАНА - ПАРСИНГ ЧЕРЕЗ SEARCH API")
    print("=" * 80)
    
    # Загружаем каталог (если есть, используем его)
    catalog_file = Path("astana_wolt_restaurants.json")
    
    if catalog_file.exists():
        print(f"[✓] Используем существующий каталог")
        with open(catalog_file, "r", encoding="utf-8") as f:
            restaurants = json.load(f)
        print(f"[✓] Загружено {len(restaurants)} ресторанов")
    else:
        print(f"[!] Каталог не найден: {catalog_file}")
        return
    
    # Загружаем прогресс
    progress_file = Path("astana_menus_SEARCH_progress.json")
    
    if progress_file.exists():
        with open(progress_file, "r", encoding="utf-8") as f:
            progress = json.load(f)
        print(f"[*] Прогресс загружен: {len(progress)} записей")
    else:
        progress = {}
    
    print("\n" + "=" * 80)
    print("ЗАГРУЗКА МЕНЮ")
    print("=" * 80)
    
    stats = {
        "total": len(restaurants),
        "processed": len(progress),
        "success": sum(1 for v in progress.values() if len(v.get("menu", [])) > 0),
        "failed": sum(1 for v in progress.values() if len(v.get("menu", [])) == 0),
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
                "menu": []
            }
            continue
        
        print(f"\n[{i}/{len(restaurants)}] {name[:60]}")
        print(f"    Slug: {slug}")
        print(f"    [*] Загружаем через venue API...")
        
        menu, status = fetch_restaurant_page(slug)
        
        if menu:
            progress[slug] = {
                "name": name,
                "menu": menu,
                "method": "venue_api",
                "restaurant_data": restaurant
            }
            stats["success"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] Успех! Блюд: {len(menu)}")
        else:
            progress[slug] = {
                "name": name,
                "error": status,
                "menu": [],
                "restaurant_data": restaurant
            }
            stats["failed"] += 1
            print(f"    [-] Не удалось: {status}")
        
        stats["processed"] += 1
        
        time.sleep(1.5)  # Пауза
        
        # Сохраняем каждые 10
        if i % 10 == 0:
            with open(progress_file, "w", encoding="utf-8") as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)
            
            print(f"\n[STATS] Обработано: {stats['processed']}/{stats['total']}")
            print(f"        Успешно: {stats['success']}")
            print(f"        Не удалось: {stats['failed']}")
            print(f"        Всего блюд: {stats['total_dishes']}")
    
    # ФИНАЛ
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов: {stats['total']}")
    print(f"Обработано: {stats['processed']}")
    print(f"Успешно: {stats['success']}")
    print(f"Не удалось: {stats['failed']}")
    print(f"Всего блюд: {stats['total_dishes']}")
    
    with open(progress_file, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)
    print(f"\n[✓] Прогресс сохранён: {progress_file}")
    
    # Сохраняем результаты
    results_file = Path("astana_menus_SEARCH.json")
    results = []
    
    for slug, data in progress.items():
        if data.get("menu"):
            results.append({
                "name": data.get("name"),
                "slug": slug,
                "menu": data.get("menu"),
                "restaurant_data": data.get("restaurant_data", {})
            })
    
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[✓] Результаты: {results_file} ({len(results)} ресторанов с меню)")
    
    print("\n" + "=" * 80)
    print("[✓] ГОТОВО!")
    print("=" * 80)


if __name__ == "__main__":
    main()
