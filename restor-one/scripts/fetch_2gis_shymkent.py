"""
Скрипт для получения ресторанов Шымкента из 2GIS API с полными данными.
Демо-ключ лимит: 1000 запросов/день
"""

import httpx
import json
import time
from pathlib import Path

# API ключ 2GIS
API_KEY = "f405caee-425c-48c4-8b7d-d18128b938f0"

# Координаты центра Шымкента
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901

# Радиус поиска в метрах (30 км)
SEARCH_RADIUS = 30000

# Категории для поиска ресторанов в 2GIS
CATEGORIES = [
    "cafe",
    "restaurant", 
    "fast_food",
    "bar",
    "pub",
    "pizzeria",
    "coffee_shop"
]

def search_2gis_places(query, category=None, page=1, page_size=10):
    """
    Поиск заведений через 2GIS API
    
    API Docs: https://docs.2gis.com/en/api/search/places/overview
    """
    url = "https://catalog.api.2gis.com/3.0/items"
    
    params = {
        "key": API_KEY,
        "q": query,
        "location": f"{SHYMKENT_LON},{SHYMKENT_LAT}",
        "radius": SEARCH_RADIUS,
        "type": "branch",
        "fields": "items.point,items.contact_groups,items.org,items.schedule,items.reviews",
        "page": page,
        "page_size": page_size,
        "locale": "ru_KZ"
    }
    
    if category:
        params["rubric_id"] = category
    
    try:
        response = httpx.get(url, params=params, timeout=30)
        
        if response.status_code != 200:
            print(f"\n[X] Ошибка HTTP {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return None
            
        data = response.json()
        
        # Debug
        if "result" not in data:
            print(f"\n[X] Нет поля result в ответе")
            print(f"Ответ: {json.dumps(data, indent=2, ensure_ascii=False)[:500]}")
            return None
            
        return data
        
    except Exception as e:
        print(f"\n[X] Ошибка при запросе к 2GIS: {e}")
        import traceback
        traceback.print_exc()
        return None

def extract_restaurant_info(item):
    """Извлекаем нужные данные из ответа 2GIS"""
    
    # Базовая информация
    restaurant = {
        "name": item.get("name", ""),
        "address": item.get("address_name", ""),
        "latitude": None,
        "longitude": None,
        "phone": None,
        "rating": None,
        "working_hours": None,
        "website": None,
        "two_gis_id": item.get("id", "")
    }
    
    # Координаты
    if "point" in item:
        restaurant["longitude"] = item["point"].get("lon")
        restaurant["latitude"] = item["point"].get("lat")
    
    # Телефон
    contact_groups = item.get("contact_groups", [])
    for group in contact_groups:
        contacts = group.get("contacts", [])
        for contact in contacts:
            if contact.get("type") == "phone":
                restaurant["phone"] = contact.get("text", "").replace(" ", "")
                break
        if restaurant["phone"]:
            break
    
    # Рейтинг
    reviews = item.get("reviews", {})
    if reviews:
        restaurant["rating"] = reviews.get("rating")
    
    # График работы
    schedule = item.get("schedule", {})
    if schedule:
        restaurant["working_hours"] = json.dumps(schedule, ensure_ascii=False)
    
    # Сайт
    org = item.get("org", {})
    if org:
        restaurant["website"] = org.get("url")
    
    return restaurant

def fetch_all_restaurants():
    """Получаем все рестораны Шымкента из 2GIS"""
    
    all_restaurants = []
    seen_ids = set()
    request_count = 0
    
    # Поисковые запросы для максимального охвата
    search_queries = [
        "кафе Шымкент",
        "ресторан Шымкент",
        "бар Шымкент",
        "пиццерия Шымкент",
        "кофейня Шымкент",
        "столовая Шымкент",
        "fast food Шымкент",
        "суши Шымкент",
        "бургер Шымкент",
        "шашлык Шымкент"
    ]
    
    print(f"[*] Начинаем поиск ресторанов в Шымкенте через 2GIS API")
    print(f"[*] Радиус поиска: {SEARCH_RADIUS/1000} км от центра")
    print(f"[!] Лимит запросов: 1000 (демо-ключ)")
    print("-" * 60)
    
    for query in search_queries:
        print(f"\n[Поиск]: '{query}'")
        
        page = 1
        while request_count < 950:  # Оставляем запас
            print(f"   [Страница {page}]...", end=" ")
            
            result = search_2gis_places(query, page=page, page_size=10)
            request_count += 1
            
            if not result or "result" not in result:
                print("[X] Нет данных")
                break
            
            items = result["result"].get("items", [])
            if not items:
                print("[OK] Конец результатов")
                break
            
            # Обрабатываем результаты
            new_count = 0
            for item in items:
                item_id = item.get("id")
                if item_id and item_id not in seen_ids:
                    seen_ids.add(item_id)
                    restaurant = extract_restaurant_info(item)
                    all_restaurants.append(restaurant)
                    new_count += 1
            
            print(f"[OK] +{new_count} новых (всего: {len(all_restaurants)})")
            
            # Проверяем, есть ли еще страницы
            total = result["result"].get("total", 0)
            if page * 10 >= total:
                print(f"   [i] Получены все {total} результатов для '{query}'")
                break
            
            page += 1
            time.sleep(0.3)  # Небольшая задержка между запросами
        
        print(f"[STATS] Использовано запросов: {request_count}/1000")
        
        if request_count >= 950:
            print("[!] Достигнут лимит запросов!")
            break
    
    print("\n" + "=" * 60)
    print(f"[ИТОГО] Собрано: {len(all_restaurants)} уникальных ресторанов")
    print(f"[STATS] Использовано запросов: {request_count}/1000")
    
    return all_restaurants

def save_results(restaurants):
    """Сохраняем результаты"""
    
    output_dir = Path(__file__).parent.parent / "exports"
    output_dir.mkdir(exist_ok=True)
    
    # JSON
    json_file = output_dir / "2gis_shymkent_restaurants.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] JSON: {json_file}")
    
    # CSV для анализа
    csv_file = output_dir / "2gis_shymkent_restaurants.csv"
    with open(csv_file, "w", encoding="utf-8-sig") as f:
        f.write("name;address;latitude;longitude;phone;rating;two_gis_id\n")
        for r in restaurants:
            f.write(f"{r['name']};{r['address']};{r['latitude']};{r['longitude']};{r['phone']};{r['rating']};{r['two_gis_id']}\n")
    print(f"[SAVE] CSV: {csv_file}")
    
    # Статистика
    with_phone = sum(1 for r in restaurants if r['phone'])
    with_coords = sum(1 for r in restaurants if r['latitude'] and r['longitude'])
    with_rating = sum(1 for r in restaurants if r['rating'])
    
    print(f"\n[STATS] Статистика:")
    print(f"   Всего ресторанов: {len(restaurants)}")
    print(f"   С адресом: {sum(1 for r in restaurants if r['address'])}")
    print(f"   С координатами: {with_coords}")
    print(f"   С телефоном: {with_phone}")
    print(f"   С рейтингом: {with_rating}")

if __name__ == "__main__":
    restaurants = fetch_all_restaurants()
    if restaurants:
        save_results(restaurants)
    else:
        print("[X] Не удалось получить данные")
