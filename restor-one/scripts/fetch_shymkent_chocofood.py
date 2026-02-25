"""
Парсинг ресторанов + меню из Chocofood (Шымкент)
Chocofood работает в Казахстане и может иметь больше данных для Шымкента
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


def fetch_chocofood_restaurants():
    """
    Получить рестораны из Chocofood для Шымкента
    """
    # API endpoint для Chocofood
    url = "https://api.chocofood.kz/api/v2/catalog"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Accept-Language": "ru-RU,ru;q=0.9",
    }
    
    # Данные запроса
    payload = {
        "latitude": SHYMKENT_LAT,
        "longitude": SHYMKENT_LON,
        "city": "shymkent"  # или "shimkent"
    }
    
    print(f"[*] Загружаем каталог Chocofood (Шымкент)...")
    print(f"    URL: {url}")
    print(f"    Координаты: {SHYMKENT_LAT}, {SHYMKENT_LON}")
    
    try:
        # Пробуем GET
        response = httpx.get(url, headers=headers, params=payload, timeout=30)
        print(f"    Status (GET): {response.status_code}")
        
        if response.status_code != 200:
            # Пробуем POST
            response = httpx.post(url, headers=headers, json=payload, timeout=30)
            print(f"    Status (POST): {response.status_code}")
        
        if response.status_code != 200:
            print(f"    [!] Response: {response.text[:500]}")
            return []
        
        data = response.json()
        
        # Извлекаем рестораны
        restaurants = []
        
        # Разные варианты структуры ответа
        if "restaurants" in data:
            restaurants = data["restaurants"]
        elif "data" in data and "restaurants" in data["data"]:
            restaurants = data["data"]["restaurants"]
        elif "places" in data:
            restaurants = data["places"]
        
        print(f"    [✓] Найдено {len(restaurants)} ресторанов")
        return restaurants
        
    except Exception as e:
        print(f"    [X] Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return []


def fetch_chocofood_menu(restaurant_id):
    """Получить меню ресторана из Chocofood"""
    url = f"https://api.chocofood.kz/api/v2/restaurant/{restaurant_id}/menu"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json"
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=30)
        if response.status_code != 200:
            return []
        
        data = response.json()
        dishes = []
        
        # Извлекаем блюда из разных структур
        if "menu" in data:
            menu_data = data["menu"]
        elif "data" in data and "menu" in data["data"]:
            menu_data = data["data"]["menu"]
        else:
            menu_data = data
        
        # Проходим по категориям
        categories = menu_data.get("categories", [])
        for category in categories:
            cat_name = category.get("name", "")
            items = category.get("items", []) or category.get("products", [])
            
            for item in items:
                dish = {
                    "name": item.get("name", ""),
                    "price": item.get("price", 0),
                    "description": item.get("description", ""),
                    "category": cat_name,
                    "image": item.get("image", "")
                }
                dishes.append(dish)
        
        return dishes
    except:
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
    
    # ШАГ 1: Получаем рестораны из Chocofood
    print("=" * 80)
    print("ШАГ 1: ЗАГРУЗКА КАТАЛОГА CHOCOFOOD (ШЫМКЕНТ)")
    print("=" * 80)
    
    choco_restaurants = fetch_chocofood_restaurants()
    
    if not choco_restaurants:
        print("\n[!] Не удалось загрузить рестораны из Chocofood")
        print("[!] Возможные причины:")
        print("    - Chocofood не работает в Шымкенте")
        print("    - Неправильный endpoint API")
        print("    - Требуется авторизация")
        return
    
    print(f"\n[✓] Получено {len(choco_restaurants)} ресторанов")
    
    # Сохраняем каталог
    catalog_file = exports_dir / "shymkent_chocofood_catalog.json"
    with open(catalog_file, "w", encoding="utf-8") as f:
        json.dump(choco_restaurants, f, ensure_ascii=False, indent=2)
    print(f"[✓] Каталог сохранён: {catalog_file.name}")
    
    # ШАГ 2: Загружаем меню + ищем в 2GIS
    print("\n" + "=" * 80)
    print("ШАГ 2: ЗАГРУЗКА МЕНЮ + ПОИСК В 2GIS")
    print("=" * 80)
    
    results = []
    stats = {
        "total": len(choco_restaurants),
        "with_menu": 0,
        "found_in_2gis": 0,
        "total_dishes": 0
    }
    
    for i, restaurant in enumerate(choco_restaurants, 1):
        name = restaurant.get("name", "Без названия")
        rest_id = restaurant.get("id", "") or restaurant.get("restaurant_id", "")
        
        if not rest_id:
            continue
        
        print(f"\n[{i}/{len(choco_restaurants)}] {name[:60]}")
        
        result = {
            "choco_data": restaurant,
            "menu": [],
            "gis_data": None
        }
        
        # 2.1. Загружаем меню
        print(f"    [*] Загружаем меню (ID: {rest_id})...")
        menu = fetch_chocofood_menu(rest_id)
        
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
            temp_file = exports_dir / "shymkent_choco_full_TEMP.json"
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
    output_file = exports_dir / "shymkent_choco_2gis_full.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "stats": stats,
            "restaurants": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Результаты сохранены: {output_file}")
    
    # Удаляем временный файл
    temp_file = exports_dir / "shymkent_choco_full_TEMP.json"
    if temp_file.exists():
        temp_file.unlink()


if __name__ == "__main__":
    main()
