"""
Скрипт для получения детальной информации (телефоны, рейтинги) 
для всех ресторанов из 2GIS
"""

import httpx
import json
import time
from pathlib import Path

API_KEY = "f405caee-425c-48c4-8b7d-d18128b938f0"

def get_restaurant_details(restaurant_id):
    """Получить детали ресторана по ID"""
    url = "https://catalog.api.2gis.com/3.0/items/byid"
    
    params = {
        "key": API_KEY,
        "id": restaurant_id,
        "fields": "items.contact_groups,items.reviews,items.schedule,items.org",
        "locale": "ru_KZ"
    }
    
    try:
        response = httpx.get(url, params=params, timeout=30)
        if response.status_code == 200:
            data = response.json()
            if "result" in data and "items" in data["result"]:
                items = data["result"]["items"]
                if items:
                    return items[0]
        return None
    except Exception as e:
        print(f"[X] Ошибка: {e}")
        return None

def extract_details(item):
    """Извлечь телефон и рейтинг"""
    details = {
        "phone": None,
        "rating": None,
        "working_hours": None,
        "website": None
    }
    
    # Телефон
    contact_groups = item.get("contact_groups", [])
    for group in contact_groups:
        contacts = group.get("contacts", [])
        for contact in contacts:
            if contact.get("type") == "phone":
                details["phone"] = contact.get("text", "").replace(" ", "")
                break
        if details["phone"]:
            break
    
    # Рейтинг
    reviews = item.get("reviews", {})
    if reviews:
        details["rating"] = reviews.get("rating")
    
    # График работы
    schedule = item.get("schedule", {})
    if schedule:
        details["working_hours"] = json.dumps(schedule, ensure_ascii=False)
    
    # Сайт
    org = item.get("org", {})
    if org:
        details["website"] = org.get("url")
    
    return details

def main():
    # Загрузить существующие данные
    exports_dir = Path(__file__).parent.parent / "exports"
    json_file = exports_dir / "2gis_almaty_restaurants.json"
    
    print("[*] Загружаем данные о ресторанах...")
    with open(json_file, "r", encoding="utf-8") as f:
        restaurants = json.load(f)
    
    print(f"[*] Всего ресторанов: {len(restaurants)}")
    print(f"[*] Начинаем запрос деталей...")
    print("-" * 60)
    
    updated_count = 0
    request_count = 0
    
    for i, restaurant in enumerate(restaurants, 1):
        rest_id = restaurant.get("two_gis_id")
        if not rest_id:
            continue
        
        print(f"[{i}/{len(restaurants)}] {restaurant['name'][:40]}...", end=" ")
        
        details_data = get_restaurant_details(rest_id)
        request_count += 1
        
        if details_data:
            details = extract_details(details_data)
            
            # Обновляем данные
            if details["phone"]:
                restaurant["phone"] = details["phone"]
                updated_count += 1
                print(f"[OK] Phone: {details['phone']}", end="")
            
            if details["rating"]:
                restaurant["rating"] = details["rating"]
                print(f" Rating: {details['rating']}", end="")
            
            if details["working_hours"]:
                restaurant["working_hours"] = details["working_hours"]
            
            if details["website"]:
                restaurant["website"] = details["website"]
            
            print()
        else:
            print("[X] Нет данных")
        
        # Задержка между запросами
        if i % 10 == 0:
            print(f"[STATS] Обработано: {i}/{len(restaurants)}, запросов: {request_count}/1000")
            time.sleep(0.5)
        else:
            time.sleep(0.2)
        
        # Лимит запросов
        if request_count >= 900:
            print("[!] Достигнут лимит запросов!")
            break
    
    print("\n" + "=" * 60)
    print(f"[ИТОГО] Обновлено телефонов: {updated_count}/{len(restaurants)}")
    print(f"[STATS] Использовано запросов: {request_count}/1000")
    
    # Сохраняем обновленные данные
    print("\n[*] Сохраняем обновленные данные...")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] {json_file}")
    
    # Обновляем CSV
    csv_file = exports_dir / "2gis_almaty_restaurants.csv"
    with open(csv_file, "w", encoding="utf-8-sig") as f:
        f.write("name;address;latitude;longitude;phone;rating;two_gis_id\n")
        for r in restaurants:
            f.write(f"{r['name']};{r['address']};{r['latitude']};{r['longitude']};{r['phone']};{r['rating']};{r['two_gis_id']}\n")
    print(f"[SAVE] {csv_file}")
    
    # Финальная статистика
    with_phone = sum(1 for r in restaurants if r['phone'])
    with_rating = sum(1 for r in restaurants if r['rating'])
    
    print(f"\n[STATS] Финальная статистика:")
    print(f"   Всего ресторанов: {len(restaurants)}")
    print(f"   С телефоном: {with_phone}")
    print(f"   С рейтингом: {with_rating}")

if __name__ == "__main__":
    main()
