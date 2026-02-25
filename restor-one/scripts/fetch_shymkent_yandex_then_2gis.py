"""
НОВАЯ СТРАТЕГИЯ для Шымкента:
1. Качаем ВСЕ рестораны из Яндекс.Еды (название + меню)
2. Для КАЖДОГО ищем данные в 2GIS по названию (адрес, координаты, телефон)
3. Объединяем: Яндекс меню + 2GIS данные
"""

import httpx
import json
import time
from pathlib import Path

# === КООРДИНАТЫ ШЫМКЕНТА ===
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901
REGION_ID_SHYMKENT = 165  # ID региона Шымкент в Яндекс.Еде

# === API КЛЮЧИ ===
API_2GIS = "f405caee-425c-48c4-8b7d-d18128b938f0"

# === HEADERS для Яндекс.Еды ===
HEADERS_YANDEX = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "x-device-id": "web_shymkent_device",
    "x-platform": "mobile_web",
    "x-app-version": "18.8.9",
}


def normalize_name_for_2gis(name):
    """Убирает суффиксы типа ', кафе' для поиска в 2GIS"""
    suffixes = [
        ", кафе", ", ресторан", ", бар", ", пиццерия", ", кофейня",
        ", столовая", ", чайхана", ", суши-бар", ", лаундж-бар",
        ", караоке-бар", ", караоке бар", ", сеть ресторанов",
        ", кафе быстрого питания", ", пекарня", ", служба доставки"
    ]
    
    normalized = name
    for suffix in suffixes:
        if normalized.lower().endswith(suffix.lower()):
            normalized = normalized[:-len(suffix)]
            break
    
    return normalized.strip()


# ============================================================
# ШАБЛОН 1: КАЧАЕМ ВСЕ РЕСТОРАНЫ ИЗ ЯНДЕКС.ЕДЫ (ШЫМКЕНТ)
# ============================================================

def fetch_all_yandex_restaurants():
    """Получить все рестораны Шымкента из Яндекс.Еды"""
    
    # Пробуем разные API endpoints
    api_endpoints = [
        f"https://eda.yandex.kz/api/v2/catalog/places?latitude={SHYMKENT_LAT}&longitude={SHYMKENT_LON}",
        f"https://eda.yandex.kz/api/v1/places?latitude={SHYMKENT_LAT}&longitude={SHYMKENT_LON}&shippingType=delivery"
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'ru-RU,ru;q=0.9',
        'Referer': 'https://eda.yandex.kz/shymkent',
    }
    
    all_restaurants = []
    
    print("[*] Загружаем рестораны из Яндекс.Еды (Шымкент)...")
    
    # Пробуем каждый API endpoint
    for api_url in api_endpoints:
        print(f"    [*] Пробую API: {api_url[:70]}...")
        
        try:
            response = httpx.get(api_url, headers=headers, timeout=30)
            if response.status_code != 200:
                print(f"    [!] Ошибка: HTTP {response.status_code}")
                continue
            
            data = response.json()
            
            # Ищем рестораны в разных возможных структурах ответа
            places = []
            
            # Структура 1: payload.places
            if "payload" in data and "places" in data["payload"]:
                places = data["payload"]["places"]
            # Структура 2: places напрямую
            elif "places" in data:
                places = data["places"]
            # Структура 3: result.places
            elif "result" in data and "places" in data["result"]:
                places = data["result"]["places"]
            
            if not places:
                print(f"    [!] Рестораны не найдены в ответе")
                continue
            
            print(f"    [✓] Найдено {len(places)} ресторанов")
            
            for place in places:
                restaurant = {
                    "slug": place.get("slug"),
                    "name": place.get("name"),
                    "yandex_id": place.get("id"),
                    "is_new": place.get("is_new", False),
                    "rating": place.get("rating"),
                    "price_category": place.get("price_category", {}).get("value") if isinstance(place.get("price_category"), dict) else None
                }
                all_restaurants.append(restaurant)
            
            print(f"    [✓] Всего загружено: {len(all_restaurants)} ресторанов")
            break  # Успешно получили данные, выходим
            
        except Exception as e:
            print(f"    [X] Ошибка: {e}")
            continue
    
    return all_restaurants


def get_yandex_menu(slug):
    """Получить меню ресторана по slug"""
    url = f"https://eda.yandex.kz/api/v2/menu/retrieve/{slug}"
    
    headers = HEADERS_YANDEX.copy()
    headers["x-ya-coordinates"] = f"longitude={SHYMKENT_LON},latitude={SHYMKENT_LAT}"
    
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
# ШАБЛОН 2: ИЩЕМ ДАННЫЕ В 2GIS ПО НАЗВАНИЮ
# ============================================================

def search_in_2gis(restaurant_name):
    """Поиск ресторана в 2GIS по названию"""
    url = "https://catalog.api.2gis.com/3.0/items"
    
    # Нормализуем название для поиска
    search_query = normalize_name_for_2gis(restaurant_name)
    
    params = {
        "key": API_2GIS,
        "q": search_query + " Шымкент",  # Добавляем город
        "location": f"{SHYMKENT_LON},{SHYMKENT_LAT}",
        "radius": 10000,  # 10км от центра
        "type": "branch",
        "page_size": 5,  # Берем первые 5 результатов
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
        
        # Берем первый результат
        item = items[0]
        
        # Извлекаем данные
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
    
    # ШАГ 1: Загружаем все рестораны из Яндекс.Еды
    print("=" * 80)
    print("ШАГ 1: ЗАГРУЗКА РЕСТОРАНОВ ИЗ ЯНДЕКС.ЕДЫ")
    print("=" * 80)
    
    yandex_restaurants = fetch_all_yandex_restaurants()
    
    if not yandex_restaurants:
        print("[!] Не удалось загрузить рестораны из Яндекс.Еды")
        return
    
    print(f"\n[✓] Загружено {len(yandex_restaurants)} ресторанов из Яндекс.Еды")
    
    # ШАГ 2: Для каждого ресторана загружаем меню и ищем в 2GIS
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
        name = restaurant["name"]
        slug = restaurant["slug"]
        
        print(f"\n[{i}/{len(yandex_restaurants)}] {name[:60]}")
        
        result = {
            "yandex_data": restaurant,
            "menu": [],
            "gis_data": None
        }
        
        # 2.1. Загружаем меню из Яндекс.Еды
        print(f"    [*] Загружаем меню...")
        menu = get_yandex_menu(slug)
        
        if menu:
            result["menu"] = menu
            stats["with_menu"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] Меню: {len(menu)} блюд")
        else:
            print(f"    [-] Меню пустое")
        
        time.sleep(0.3)
        
        # 2.2. Ищем данные в 2GIS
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
        
        # Промежуточное сохранение каждые 20 ресторанов
        if i % 20 == 0:
            print(f"\n[STATS] Обработано: {i}/{len(yandex_restaurants)}")
            print(f"        С меню: {stats['with_menu']}")
            print(f"        Найдено в 2GIS: {stats['found_in_2gis']}")
            print(f"        Всего блюд: {stats['total_dishes']}")
            
            temp_file = exports_dir / "shymkent_combined_TEMP.json"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
    
    # ФИНАЛЬНАЯ СТАТИСТИКА
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов (Яндекс.Еда): {stats['total']}")
    print(f"С меню: {stats['with_menu']} ({stats['with_menu']/stats['total']*100:.1f}%)")
    print(f"Найдено в 2GIS: {stats['found_in_2gis']} ({stats['found_in_2gis']/stats['total']*100:.1f}%)")
    print(f"Всего блюд: {stats['total_dishes']}")
    print("=" * 80)
    
    # Сохраняем финальный результат
    output_file = exports_dir / "shymkent_yandex_2gis_combined.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "stats": stats,
            "restaurants": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Результаты сохранены: {output_file}")
    
    # Удаляем временный файл
    temp_file = exports_dir / "shymkent_combined_TEMP.json"
    if temp_file.exists():
        temp_file.unlink()
    
    print("\n[NEXT STEP] Запустите generate_shymkent_sql.py для создания SQL файлов")


if __name__ == "__main__":
    main()
