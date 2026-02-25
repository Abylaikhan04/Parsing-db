"""
Парсинг ресторанов и меню из Glovo (Шымкент) + поиск данных в 2GIS
"""

import httpx
import json
import time
from pathlib import Path
from typing import Optional

# === КООРДИНАТЫ ШЫМКЕНТА ===
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901

# === API КЛЮЧИ ===
API_2GIS = "f405caee-425c-48c4-8b7d-d18128b938f0"

# === HEADERS для Glovo ===
HEADERS_GLOVO = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    "Referer": "https://glovoapp.com/ru/kz/shymkent/",
    "Origin": "https://glovoapp.com",
    "glovo-api-version": "14",
    "glovo-app-platform": "web",
    "glovo-app-type": "customer",
    "glovo-language-code": "ru",
}


def normalize_name_for_2gis(name):
    """Убирает суффиксы для поиска в 2GIS"""
    suffixes = [
        ", кафе", ", ресторан", ", бар", ", пиццерия", ", кофейня",
        ", столовая", ", чайхана", ", суши-бар", ", лаундж-бар",
        ", фаст-фуд", ", fast food", ", burger"
    ]
    
    normalized = name
    for suffix in suffixes:
        if normalized.lower().endswith(suffix.lower()):
            normalized = normalized[:-len(suffix)]
            break
    
    return normalized.strip()


# ============================================================
# GLOVO API
# ============================================================

def fetch_glovo_stores():
    """Получить список всех магазинов/ресторанов Glovo в Шымкенте"""
    
    # API endpoint для получения списка магазинов
    # Из URL https://glovoapp.com/ru/kz/shymkent/ видно city code: shymkent
    url = "https://api.glovoapp.com/v3/stores"
    
    headers = HEADERS_GLOVO.copy()
    headers["glovo-location-city-code"] = "SYM"  # Shymkent code
    
    params = {
        "latitude": SHYMKENT_LAT,
        "longitude": SHYMKENT_LON,
        "cityCode": "SYM",
    }
    
    all_stores = []
    
    print("[*] Загружаем рестораны из Glovo (Шымкент)...")
    
    try:
        response = httpx.get(url, headers=headers, params=params, timeout=30)
        
        if response.status_code != 200:
            print(f"    [!] Ошибка API: HTTP {response.status_code}")
            print(f"    Response: {response.text[:200]}")
            return []
        
        data = response.json()
        
        # Glovo может возвращать разные структуры
        stores = []
        if isinstance(data, list):
            stores = data
        elif "stores" in data:
            stores = data["stores"]
        elif "data" in data:
            stores = data["data"]
        
        print(f"    [✓] Получено {len(stores)} магазинов из API")
        
        # Фильтруем только рестораны/еду
        food_categories = ["FOOD", "RESTAURANT", "COFFEE", "DRINKS", "BREAKFAST"]
        
        for store in stores:
            category = store.get("category", "").upper()
            
            # Проверяем категорию или наличие меню
            if any(cat in category for cat in food_categories) or store.get("hasMenu"):
                restaurant = {
                    "id": store.get("id"),
                    "name": store.get("name"),
                    "slug": store.get("slug"),
                    "category": store.get("category"),
                    "rating": store.get("rating"),
                    "delivery_time": store.get("estimatedDelivery"),
                    "is_open": store.get("isOpen", True)
                }
                all_stores.append(restaurant)
        
        print(f"    [✓] Найдено {len(all_stores)} ресторанов")
        
    except Exception as e:
        print(f"    [X] Ошибка: {e}")
    
    return all_stores


def fetch_glovo_menu(store_id: str) -> list:
    """Получить меню ресторана по ID"""
    
    url = f"https://api.glovoapp.com/v3/stores/{store_id}/menu"
    
    headers = HEADERS_GLOVO.copy()
    
    try:
        response = httpx.get(url, headers=headers, timeout=30)
        
        if response.status_code != 200:
            return []
        
        data = response.json()
        
        dishes = []
        
        # Структура меню Glovo: categories -> products
        categories = data.get("categories", [])
        
        for category in categories:
            cat_name = category.get("name", "")
            products = category.get("products", [])
            
            for product in products:
                dish = {
                    "name": product.get("name", ""),
                    "price": product.get("price", 0),
                    "description": product.get("description", ""),
                    "category": cat_name,
                    "image": product.get("imageUrl", "")
                }
                dishes.append(dish)
        
        return dishes
        
    except Exception as e:
        return []


# ============================================================
# 2GIS API
# ============================================================

def search_in_2gis(restaurant_name):
    """Поиск ресторана в 2GIS по названию"""
    url = "https://catalog.api.2gis.com/3.0/items"
    
    search_query = normalize_name_for_2gis(restaurant_name)
    
    params = {
        "key": API_2GIS,
        "q": search_query + " Шымкент",
        "location": f"{SHYMKENT_LON},{SHYMKENT_LAT}",
        "radius": 15000,  # 15км
        "type": "branch",
        "page_size": 5,
        "page": 1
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
        
        # Координаты
        point = item.get("point", {})
        if point:
            result["latitude"] = point.get("lat")
            result["longitude"] = point.get("lon")
        
        # Телефон
        contacts = item.get("contact_groups", [])
        for group in contacts:
            for contact in group.get("contacts", []):
                if contact.get("type") == "phone":
                    result["phone"] = contact.get("text")
                    break
            if result["phone"]:
                break
        
        return result
        
    except Exception as e:
        return None


# ============================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ============================================================

def main():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # ШАГ 1: Загружаем рестораны из Glovo
    print("=" * 80)
    print("ШАГ 1: ЗАГРУЗКА РЕСТОРАНОВ ИЗ GLOVO (ШЫМКЕНТ)")
    print("=" * 80)
    
    glovo_stores = fetch_glovo_stores()
    
    if not glovo_stores:
        print("[!] Не удалось загрузить рестораны из Glovo")
        return
    
    print(f"\n[✓] Загружено {len(glovo_stores)} ресторанов из Glovo")
    
    # ШАГ 2: Для каждого загружаем меню и ищем в 2GIS
    print("\n" + "=" * 80)
    print("ШАГ 2: ЗАГРУЗКА МЕНЮ + ПОИСК В 2GIS")
    print("=" * 80)
    
    results = []
    stats = {
        "total": len(glovo_stores),
        "with_menu": 0,
        "found_in_2gis": 0,
        "total_dishes": 0
    }
    
    for i, store in enumerate(glovo_stores, 1):
        name = store["name"]
        store_id = store["id"]
        
        print(f"\n[{i}/{len(glovo_stores)}] {name[:60]}")
        
        result = {
            "glovo_data": store,
            "menu": [],
            "gis_data": None
        }
        
        # 2.1. Загружаем меню
        print(f"    [*] Загружаем меню (ID: {store_id})...")
        menu = fetch_glovo_menu(store_id)
        
        if menu:
            result["menu"] = menu
            stats["with_menu"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] Меню: {len(menu)} блюд")
        else:
            print(f"    [-] Меню пустое")
        
        time.sleep(0.5)
        
        # 2.2. Ищем в 2GIS
        print(f"    [*] Ищем в 2GIS: '{normalize_name_for_2gis(name)}'")
        gis_data = search_in_2gis(name)
        
        if gis_data:
            result["gis_data"] = gis_data
            stats["found_in_2gis"] += 1
            print(f"    [✓] 2GIS: {gis_data['name_2gis'][:50]}")
            print(f"        Адрес: {gis_data['address'][:60]}")
            print(f"        Координаты: {gis_data['latitude']}, {gis_data['longitude']}")
            if gis_data['phone']:
                print(f"        Телефон: {gis_data['phone']}")
        else:
            print(f"    [-] Не найден в 2GIS")
        
        results.append(result)
        
        time.sleep(0.3)
        
        # Промежуточное сохранение
        if i % 20 == 0:
            print(f"\n[STATS] Обработано: {i}/{len(glovo_stores)}")
            print(f"        С меню: {stats['with_menu']}")
            print(f"        Найдено в 2GIS: {stats['found_in_2gis']}")
            print(f"        Всего блюд: {stats['total_dishes']}")
            
            temp_file = exports_dir / "shymkent_glovo_TEMP.json"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
    
    # ФИНАЛЬНАЯ СТАТИСТИКА
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов (Glovo): {stats['total']}")
    print(f"С меню: {stats['with_menu']} ({stats['with_menu']/stats['total']*100:.1f}%)")
    print(f"Найдено в 2GIS: {stats['found_in_2gis']} ({stats['found_in_2gis']/stats['total']*100:.1f}%)")
    print(f"Всего блюд: {stats['total_dishes']}")
    print("=" * 80)
    
    # Сохраняем финальный результат
    output_file = exports_dir / "shymkent_glovo_2gis_combined.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "stats": stats,
            "restaurants": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Результаты сохранены: {output_file}")
    
    # Удаляем временный файл
    temp_file = exports_dir / "shymkent_glovo_TEMP.json"
    if temp_file.exists():
        temp_file.unlink()
    
    print("\n[NEXT STEP] Запустите generate_shymkent_glovo_sql.py для создания SQL файлов")


if __name__ == "__main__":
    main()
