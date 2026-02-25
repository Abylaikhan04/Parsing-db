"""
Скрипт для получения меню из Яндекс.Еда для ресторанов Шымкента из 2GIS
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

# Координаты Шымкента
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901

def normalize_name(name):
    """Нормализует название ресторана для поиска"""
    suffixes = [
        ", кафе", ", ресторан", ", бар", ", пиццерия", ", кофейня",
        ", столовая", ", чайхана", ", суши-бар", ", лаундж-бар",
        ", караоке-бар", ", караоке бар", ", ресто-бар", ", гриль-бар", 
        ", паб", ", пивной ресторан", ", семейный ресторан", 
        ", сеть пиццерий", ", кафе быстрого питания", 
        ", служба доставки суши и пиццы", ", служба доставки"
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
    headers["x-ya-coordinates"] = f"longitude={SHYMKENT_LON},latitude={SHYMKENT_LAT}"
    
    payload = {
        "location": {
            "latitude": SHYMKENT_LAT,
            "longitude": SHYMKENT_LON
        },
        "text": normalize_name(restaurant_name),
        "place_type": "restaurant",
        "region_id": 165  # region_id для Шымкента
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
    headers["x-ya-coordinates"] = f"longitude={SHYMKENT_LON},latitude={SHYMKENT_LAT}"
    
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
    
    # Загружаем 2GIS рестораны Шымкента
    print("[*] Загружаем рестораны из 2GIS (Шымкент)...")
    json_file = exports_dir / "2gis_shymkent_restaurants.json"
    
    if not json_file.exists():
        print(f"[!] Файл не найден: {json_file}")
        print("[!] Сначала запустите: fetch_2gis_shymkent.py")
        return
    
    with open(json_file, "r", encoding="utf-8") as f:
        restaurants = json.load(f)
    print(f"    Всего: {len(restaurants)}")
    
    print("\n[*] Начинаем поиск и загрузку меню из Яндекс.Еда...")
    print("-" * 80)
    
    results = []
    found_count = 0
    menu_count = 0
    total_dishes = 0
    
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant["name"]
        two_gis_id = restaurant.get("two_gis_id", "")
        
        print(f"\n[{i}/{len(restaurants)}] {name[:60]}")
        
        # Поиск в Яндекс.Еда
        result = {
            "two_gis_id": two_gis_id,
            "name_2gis": name,
            "found_in_yandex": False,
            "yandex_slug": None,
            "yandex_name": None,
            "dishes": []
        }
        
        print(f"    [*] Ищем в Яндекс.Еда: '{normalize_name(name)}'")
        search_result = search_restaurant_yandex(name)
        
        if search_result["found"]:
            found_count += 1
            result["found_in_yandex"] = True
            result["yandex_slug"] = search_result["slug"]
            result["yandex_name"] = search_result["name"]
            
            print(f"    [+] Найден: {search_result['name']} ({search_result['slug']})")
            print(f"    [*] Загружаем меню...")
            
            time.sleep(0.5)  # Задержка перед запросом меню
            
            dishes = get_menu_yandex(search_result["slug"])
            if dishes:
                menu_count += 1
                result["dishes"] = dishes
                total_dishes += len(dishes)
                print(f"    [✓] Получено блюд: {len(dishes)}")
            else:
                print(f"    [-] Меню пустое или не загрузилось")
        else:
            print(f"    [-] Не найден в Яндекс.Еда")
        
        results.append(result)
        
        # Задержка между ресторанами
        time.sleep(0.3)
        
        # Промежуточное сохранение каждые 20 ресторанов
        if i % 20 == 0:
            print(f"\n[STATS] Обработано: {i}/{len(restaurants)}")
            print(f"        Найдено в Яндекс: {found_count}")
            print(f"        С меню: {menu_count}")
            print(f"        Всего блюд: {total_dishes}")
            
            # Сохраняем промежуточный результат
            temp_file = exports_dir / "shymkent_menus_TEMP.json"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Финальная статистика
    print("\n" + "=" * 80)
    print("[ИТОГО]")
    print(f"  Обработано ресторанов: {len(restaurants)}")
    print(f"  Найдено в Яндекс.Еда: {found_count}")
    print(f"  С меню: {menu_count}")
    print(f"  Всего блюд: {total_dishes}")
    print("=" * 80)
    
    # Сохраняем финальный результат
    output_file = exports_dir / "shymkent_menus_from_yandex.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Результаты сохранены: {output_file}")
    
    # Удаляем временный файл
    temp_file = exports_dir / "shymkent_menus_TEMP.json"
    if temp_file.exists():
        temp_file.unlink()

if __name__ == "__main__":
    main()
