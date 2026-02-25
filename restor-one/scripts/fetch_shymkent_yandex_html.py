"""
Парсинг ресторанов + меню из Яндекс.Еды (Шымкент) через веб-страницу
Затем поиск данных (адрес, координаты) в 2GIS
"""

import httpx
import json
import time
import re
from pathlib import Path
from typing import Optional

# === КООРДИНАТЫ ШЫМКЕНТА ===
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901

# === API КЛЮЧИ ===
API_2GIS = "f405caee-425c-48c4-8b7d-d18128b938f0"

# === HEADERS ===
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ru-RU,ru;q=0.9",
}


def normalize_name_for_2gis(name):
    """Убирает суффиксы для поиска в 2GIS"""
    suffixes = [
        ", кафе", ", ресторан", ", бар", ", пиццерия", ", кофейня",
        ", столовая", ", чайхана", ", суши-бар"
    ]
    
    normalized = name
    for suffix in suffixes:
        if normalized.lower().endswith(suffix.lower()):
            normalized = normalized[:-len(suffix)]
            break
    
    return normalized.strip()


# ============================================================
# ПАРСИНГ ЯНДЕКС.ЕДЫ
# ============================================================

def fetch_yandex_eda_restaurants_html():
    """
    Получить рестораны из HTML страницы Яндекс.Еды Шымкент
    """
    # URL каталога ресторанов Шымкента
    url = "https://eda.yandex.kz/shymkent/restaurants"
    
    print("[*] Загружаем страницу Яндекс.Еды (Шымкент)...")
    print(f"    URL: {url}")
    
    try:
        response = httpx.get(url, headers=HEADERS, timeout=30, follow_redirects=True)
        
        if response.status_code != 200:
            print(f"    [!] Ошибка: HTTP {response.status_code}")
            return []
        
        html = response.text
        
        # В HTML Яндекс.Еды есть JSON с данными в тегах <script>
        # Ищем: window.__DATA__ = {...}
        pattern = r'window\.__DATA__\s*=\s*({.+?});'
        match = re.search(pattern, html, re.DOTALL)
        
        if not match:
            print("    [!] Не найден JSON с данными в HTML")
            print("    [*] Пробуем альтернативный паттерн...")
            
            # Альтернативный паттерн
            pattern2 = r'"places":\s*(\[.+?\])'
            match2 = re.search(pattern2, html, re.DOTALL)
            
            if match2:
                places_json = match2.group(1)
                places = json.loads(places_json)
                print(f"    [✓] Найдено {len(places)} ресторанов через альтернативный метод")
                return places
            
            return []
        
        data_json = match.group(1)
        data = json.loads(data_json)
        
        # Извлекаем рестораны из структуры данных
        restaurants = []
        
        # Возможные пути к данным
        if "initialState" in data:
            state = data["initialState"]
            
            # Ищем places
            if "places" in state:
                places = state["places"]
                if isinstance(places, dict):
                    restaurants = list(places.values())
                elif isinstance(places, list):
                    restaurants = places
        
        # Если не нашли, рекурсивно ищем в данных
        if not restaurants:
            def find_places(obj, path=""):
                if isinstance(obj, dict):
                    if "slug" in obj and "name" in obj:
                        return [obj]
                    result = []
                    for key, value in obj.items():
                        result.extend(find_places(value, f"{path}.{key}"))
                    return result
                elif isinstance(obj, list):
                    result = []
                    for item in obj:
                        result.extend(find_places(item, f"{path}[]"))
                    return result
                return []
            
            restaurants = find_places(data)
        
        print(f"    [✓] Найдено {len(restaurants)} ресторанов")
        return restaurants
        
    except Exception as e:
        print(f"    [X] Ошибка: {e}")
        return []


def fetch_yandex_menu(slug):
    """Получить меню ресторана по slug"""
    url = f"https://eda.yandex.kz/api/v2/menu/retrieve/{slug}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Referer": f"https://eda.yandex.kz/shymkent/restaurant/{slug}"
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=30)
        if response.status_code != 200:
            return []
        
        data = response.json()
        dishes = []
        categories = data.get("payload", {}).get("categories", [])
        
        for category in categories:
            cat_name = category.get("name", "")
            items = category.get("items", [])
            
            for item in items:
                dish = {
                    "name": item.get("name", ""),
                    "price": item.get("price", 0),
                    "description": item.get("description", ""),
                    "category": cat_name,
                    "image": item.get("picture", {}).get("uri", "") if item.get("picture") else ""
                }
                dishes.append(dish)
        
        return dishes
    except Exception as e:
        return []


# ============================================================
# 2GIS API
# ============================================================

def search_in_2gis(restaurant_name):
    """Поиск ресторана в 2GIS"""
    url = "https://catalog.api.2gis.com/3.0/items"
    
    search_query = normalize_name_for_2gis(restaurant_name)
    
    params = {
        "key": API_2GIS,
        "q": search_query + " Шымкент",
        "location": f"{SHYMKENT_LON},{SHYMKENT_LAT}",
        "radius": 15000,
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
        
    except Exception as e:
        return None


# ============================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ============================================================

def main():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # ШАГ 1: Парсим рестораны из Яндекс.Еды
    print("=" * 80)
    print("ШАГ 1: ПАРСИНГ РЕСТОРАНОВ ИЗ ЯНДЕКС.ЕДЫ (HTML)")
    print("=" * 80)
    
    yandex_restaurants = fetch_yandex_eda_restaurants_html()
    
    if not yandex_restaurants:
        print("[!] Не удалось получить рестораны из Яндекс.Еды")
        print("[!] Попробуйте запустить скрипт позже или проверьте доступность сайта")
        return
    
    print(f"\n[✓] Получено {len(yandex_restaurants)} ресторанов")
    
    # ШАГ 2: Для каждого загружаем меню и ищем в 2GIS
    print("\n" + "=" * 80)
    print("ШАГ 2: ЗАГРУЗКА МЕНЮ + ПОИСК В 2GIS")
    print("=" * 80)
    
    results = []
    stats = {
        "total": len(yandex_restaurants),
        "with_menu": 0,
        "found_in_2gis": 0,
        "total_dishes": 0
    }
    
    for i, restaurant in enumerate(yandex_restaurants, 1):
        name = restaurant.get("name", "")
        slug = restaurant.get("slug", "")
        
        if not slug:
            print(f"\n[{i}/{len(yandex_restaurants)}] Пропущен (нет slug): {name[:60]}")
            continue
        
        print(f"\n[{i}/{len(yandex_restaurants)}] {name[:60]}")
        
        result = {
            "yandex_data": restaurant,
            "menu": [],
            "gis_data": None
        }
        
        # 2.1. Загружаем меню
        print(f"    [*] Загружаем меню (slug: {slug})...")
        menu = fetch_yandex_menu(slug)
        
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
            if gis_data['latitude']:
                print(f"        Координаты: {gis_data['latitude']}, {gis_data['longitude']}")
            if gis_data['phone']:
                print(f"        Телефон: {gis_data['phone']}")
        else:
            print(f"    [-] Не найден в 2GIS")
        
        results.append(result)
        
        time.sleep(0.3)
        
        # Промежуточное сохранение
        if i % 10 == 0:
            print(f"\n[STATS] Обработано: {i}/{len(yandex_restaurants)}")
            print(f"        С меню: {stats['with_menu']}")
            print(f"        Найдено в 2GIS: {stats['found_in_2gis']}")
            print(f"        Всего блюд: {stats['total_dishes']}")
            
            temp_file = exports_dir / "shymkent_yandex_full_TEMP.json"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
    
    # ФИНАЛЬНАЯ СТАТИСТИКА
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов: {stats['total']}")
    print(f"С меню: {stats['with_menu']} ({stats['with_menu']/stats['total']*100:.1f}%)")
    print(f"Найдено в 2GIS: {stats['found_in_2gis']} ({stats['found_in_2gis']/stats['total']*100:.1f}%)")
    print(f"Всего блюд: {stats['total_dishes']}")
    print("=" * 80)
    
    # Сохраняем финальный результат
    output_file = exports_dir / "shymkent_yandex_2gis_full.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "stats": stats,
            "restaurants": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Результаты сохранены: {output_file}")
    
    # Удаляем временный
    temp_file = exports_dir / "shymkent_yandex_full_TEMP.json"
    if temp_file.exists():
        temp_file.unlink()
    
    print("\n[NEXT] Запустите generate_shymkent_full_sql.py для создания SQL")


if __name__ == "__main__":
    main()
