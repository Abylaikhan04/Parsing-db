"""
Скрипт для получения меню из Яндекс.Еда для всех 343 ресторанов из 2GIS
"""

import httpx
import json
import time
import re
from pathlib import Path

# Яндекс.Еда API headers
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "x-device-id": "web_test_device_id_12345",
    "x-platform": "mobile_web",
    "x-app-version": "18.8.9",
}

ALMATY_LAT = 43.238293
ALMATY_LON = 76.945465

def normalize_name(name):
    """Нормализует название ресторана для поиска"""
    suffixes = [
        ", кафе", ", ресторан", ", бар", ", пиццерия", ", кофейня",
        ", столовая", ", чайхана", ", суши-бар", ", лаундж-бар",
        ", караоке-бар", ", ресто-бар", ", гриль-бар", ", паб",
        ", пивной ресторан", ", семейный ресторан", ", сеть пиццерий"
    ]
    
    normalized = name
    for suffix in suffixes:
        if normalized.endswith(suffix):
            normalized = normalized[:-len(suffix)]
            break
    
    return normalized.strip()

def search_restaurant_yandex(restaurant_name):
    """Поиск ресторана в Яндекс.Еда"""
    url = "https://eda.yandex.kz/eats/v1/full-text-search/v1/search"
    
    headers = HEADERS.copy()
    headers["x-ya-coordinates"] = f"longitude={ALMATY_LON},latitude={ALMATY_LAT}"
    
    payload = {
        "location": {
            "latitude": ALMATY_LAT,
            "longitude": ALMATY_LON
        },
        "text": normalize_name(restaurant_name),
        "place_type": "restaurant",
        "region_id": 162
    }
    
    try:
        response = httpx.post(url, json=payload, headers=headers, timeout=30)
        if response.status_code == 200:
            data = response.json()
            blocks = data.get("payload", {}).get("blocks", [])
            
            # Ищем блок с результатами
            for block in blocks:
                if block.get("type") == "open":
                    items = block.get("payload", {}).get("items", [])
                    if items:
                        # Берем первый результат
                        first = items[0]
                        return {
                            "slug": first.get("slug"),
                            "name": first.get("name"),
                            "found": True
                        }
        return {"found": False}
    except Exception as e:
        print(f"      [X] Ошибка поиска: {e}")
        return {"found": False}

def get_menu_yandex(slug):
    """Получить меню ресторана по slug"""
    url = f"https://eda.yandex.kz/api/v2/menu/retrieve/{slug}"
    
    headers = HEADERS.copy()
    headers["x-ya-coordinates"] = f"longitude={ALMATY_LON},latitude={ALMATY_LAT}"
    
    try:
        response = httpx.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            data = response.json()
            
            # Извлекаем блюда из категорий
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
        return []
    except Exception as e:
        print(f"      [X] Ошибка получения меню: {e}")
        return []

def main():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # Загружаем 2GIS рестораны
    print("[*] Загружаем рестораны из 2GIS...")
    with open(exports_dir / "2gis_almaty_restaurants.json", "r", encoding="utf-8") as f:
        restaurants = json.load(f)
    print(f"    Всего: {len(restaurants)}")
    
    # Загружаем уже собранные данные Яндекс.Еда для сопоставления
    print("[*] Загружаем существующие данные Яндекс.Еда...")
    with open(exports_dir / "yandex_eda_all_restaurants.json", "r", encoding="utf-8") as f:
        yandex_restaurants = json.load(f)
    
    # Создаем индекс по нормализованным названиям
    yandex_index = {}
    for yr in yandex_restaurants:
        normalized = normalize_name(yr["name"]).lower()
        yandex_index[normalized] = yr
    print(f"    Яндекс.Еда ресторанов: {len(yandex_restaurants)}")
    
    print("\n[*] Начинаем поиск и загрузку меню...")
    print("-" * 80)
    
    results = []
    found_count = 0
    menu_count = 0
    total_dishes = 0
    
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant["name"]
        print(f"[{i}/{len(restaurants)}] {name[:60]}")
        
        # Сначала пробуем найти в уже собранных данных
        normalized = normalize_name(name).lower()
        
        slug = None
        yandex_name = None
        
        if normalized in yandex_index:
            # Найдено в локальном индексе
            yr = yandex_index[normalized]
            slug = yr["slug"]
            yandex_name = yr["name"]
            print(f"    Найдено локально: {yandex_name[:40]}")
        else:
            # Поиск через API
            print(f"    Поиск через API...", end=" ")
            search_result = search_restaurant_yandex(name)
            
            if search_result["found"]:
                slug = search_result["slug"]
                yandex_name = search_result["name"]
                found_count += 1
                print(f"[OK] {yandex_name[:40]}")
            else:
                print("[X] Не найден")
        
        if slug:
            found_count += 1
            # Получаем меню
            print(f"    Меню...", end=" ")
            menu = get_menu_yandex(slug)
            
            if menu:
                menu_count += 1
                total_dishes += len(menu)
                print(f"[OK] {len(menu)} блюд")
                
                results.append({
                    "gis_restaurant": restaurant,
                    "yandex_slug": slug,
                    "yandex_name": yandex_name,
                    "menu": menu
                })
            else:
                print("[X] Меню пустое")
        
        # Статистика каждые 20 ресторанов
        if i % 20 == 0:
            print(f"\n[STATS] Обработано: {i}/{len(restaurants)}")
            print(f"    Найдено в Яндекс.Еда: {found_count}")
            print(f"    С меню: {menu_count}")
            print(f"    Всего блюд: {total_dishes}\n")
            time.sleep(1)
        else:
            time.sleep(0.3)
    
    print("\n" + "=" * 80)
    print(f"[ИТОГО]")
    print(f"    Ресторанов обработано: {len(restaurants)}")
    print(f"    Найдено в Яндекс.Еда: {found_count}")
    print(f"    Получено меню: {menu_count}")
    print(f"    Всего блюд: {total_dishes}")
    if menu_count > 0:
        print(f"    Среднее блюд на ресторан: {total_dishes / menu_count:.1f}")
    
    # Сохраняем результаты
    print("\n[*] Сохраняем результаты...")
    
    output_file = exports_dir / "2gis_restaurants_with_yandex_menus.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] {output_file}")
    print(f"    Ресторанов с меню: {len(results)}")

if __name__ == "__main__":
    main()
