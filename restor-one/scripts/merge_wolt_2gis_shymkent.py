#!/usr/bin/env python3
"""
Объединяет данные Wolt и 2GIS для Шымкента
Создает полный датасет с координатами и адресами из 2GIS
"""

import json
import httpx
import time
from pathlib import Path
from difflib import SequenceMatcher

# API ключ 2GIS
TWO_GIS_KEY = "f405caee-425c-48c4-8b7d-d18128b938f0"

# Координаты Шымкента
CITY_LAT = 42.3417
CITY_LON = 69.5901

def similarity(a: str, b: str) -> float:
    """Рассчитывает похожесть двух строк"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def search_in_2gis(name: str, address: str, lat: float, lon: float) -> dict:
    """Ищет ресторан в 2GIS по названию, адресу и координатам"""
    
    # Пробуем поиск по названию и адресу
    query = f"{name} {address}"
    url = "https://catalog.api.2gis.com/3.0/items"
    
    params = {
        "q": query,
        "type": "branch",
        "locale": "ru_KZ",
        "location": f"{lon},{lat}",
        "radius": 5000,
        "fields": "items.point,items.address,items.contact_groups,items.rubrics",
        "key": TWO_GIS_KEY,
        "sort_point": f"{lon},{lat}"
    }
    
    try:
        response = httpx.get(url, params=params, timeout=30)
        if response.status_code == 200:
            data = response.json()
            items = data.get("result", {}).get("items", [])
            
            if items:
                # Ищем наиболее подходящий результат
                best_match = None
                best_score = 0
                
                for item in items:
                    item_name = item.get("name", "")
                    item_address = item.get("address_name", "")
                    
                    # Рассчитываем похожесть названия и адреса
                    name_score = similarity(name, item_name)
                    address_score = similarity(address, item_address)
                    total_score = name_score * 0.7 + address_score * 0.3
                    
                    if total_score > best_score:
                        best_score = total_score
                        best_match = item
                
                # Если нашли с хорошей похожестью (>0.6), возвращаем
                if best_match and best_score > 0.6:
                    point = best_match.get("point", {})
                    contacts = best_match.get("contact_groups", [])
                    
                    phone = None
                    if contacts:
                        for contact in contacts[0].get("contacts", []):
                            if contact.get("type") == "phone":
                                phone = contact.get("text", "")
                                break
                    
                    return {
                        "two_gis_id": best_match.get("id", ""),
                        "name_2gis": best_match.get("name", ""),
                        "address_2gis": best_match.get("address_name", ""),
                        "latitude": point.get("lat"),
                        "longitude": point.get("lon"),
                        "phone": phone,
                        "match_score": best_score
                    }
    
    except Exception as e:
        print(f"        Error searching 2GIS: {e}")
    
    return None

def main():
    """Основная функция"""
    
    # Загружаем каталог Wolt
    wolt_file = Path("restor-one/exports/shymkent_wolt_catalog.json")
    gis_file = Path("restor-one/exports/2gis_shymkent_restaurants.json")
    
    if not wolt_file.exists():
        print("❌ Файл shymkent_wolt_catalog.json не найден!")
        return
    
    print("=" * 80)
    print("ОБЪЕДИНЕНИЕ ДАННЫХ WOLT + 2GIS ДЛЯ ШЫМКЕНТА")
    print("=" * 80)
    print()
    
    with open(wolt_file, 'r', encoding='utf-8') as f:
        wolt_restaurants = json.load(f)
    
    # Загружаем существующие данные 2GIS если есть
    gis_restaurants = {}
    if gis_file.exists():
        with open(gis_file, 'r', encoding='utf-8') as f:
            gis_data = json.load(f)
            for item in gis_data:
                gis_restaurants[item.get('id', '')] = item
    
    print(f"[*] Ресторанов Wolt: {len(wolt_restaurants)}")
    print(f"[*] Ресторанов 2GIS: {len(gis_restaurants)}")
    print()
    
    # Объединяем данные
    merged = []
    matched = 0
    not_matched = 0
    
    for i, wolt_rest in enumerate(wolt_restaurants, 1):
        name = wolt_rest.get('name', '')
        address = wolt_rest.get('address', '')
        location = wolt_rest.get('location', [])
        
        if len(location) == 2:
            wolt_lon, wolt_lat = location
        else:
            wolt_lon, wolt_lat = CITY_LON, CITY_LAT
        
        print(f"[{i}/{len(wolt_restaurants)}] {name[:50]}")
        
        # Ищем в 2GIS
        gis_data = search_in_2gis(name, address, wolt_lat, wolt_lon)
        
        if gis_data:
            matched += 1
            print(f"    ✓ 2GIS: {gis_data['name_2gis'][:40]} (score: {gis_data['match_score']:.2f})")
            
            merged_item = {
                "name": name,
                "address": address,
                "latitude": gis_data.get('latitude') or wolt_lat,
                "longitude": gis_data.get('longitude') or wolt_lon,
                "phone": gis_data.get('phone'),
                "two_gis_id": gis_data.get('two_gis_id'),
                "wolt_slug": wolt_rest.get('slug', ''),
                "wolt_id": wolt_rest.get('id', ''),
                "rating": wolt_rest.get('rating', {}).get('score'),
                "rating_count": wolt_rest.get('rating', {}).get('volume'),
                "description": wolt_rest.get('short_description', ''),
                "tags": wolt_rest.get('tags', []),
                "price_range": wolt_rest.get('price_range'),
                "delivery_time": wolt_rest.get('estimate_range', ''),
                "source": "wolt+2gis"
            }
        else:
            not_matched += 1
            print(f"    ⚠ Не найдено в 2GIS, используем данные Wolt")
            
            merged_item = {
                "name": name,
                "address": address,
                "latitude": wolt_lat,
                "longitude": wolt_lon,
                "phone": None,
                "two_gis_id": None,
                "wolt_slug": wolt_rest.get('slug', ''),
                "wolt_id": wolt_rest.get('id', ''),
                "rating": wolt_rest.get('rating', {}).get('score'),
                "rating_count": wolt_rest.get('rating', {}).get('volume'),
                "description": wolt_rest.get('short_description', ''),
                "tags": wolt_rest.get('tags', []),
                "price_range": wolt_rest.get('price_range'),
                "delivery_time": wolt_rest.get('estimate_range', ''),
                "source": "wolt"
            }
        
        merged.append(merged_item)
        
        # Пауза между запросами
        time.sleep(0.5)
        
        # Сохраняем прогресс
        if i % 20 == 0:
            output_file = Path("restor-one/exports/shymkent_wolt_2gis_merged_TEMP.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(merged, f, ensure_ascii=False, indent=2)
            print(f"\n[*] Прогресс сохранен: {i}/{len(wolt_restaurants)}\n")
    
    # Сохраняем финальный результат
    output_file = Path("restor-one/exports/shymkent_wolt_2gis_merged.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Всего ресторанов: {len(merged)}")
    print(f"Найдено в 2GIS: {matched} ({matched/len(merged)*100:.1f}%)")
    print(f"Только Wolt: {not_matched} ({not_matched/len(merged)*100:.1f}%)")
    print()
    print(f"Результат сохранен: {output_file}")
    print()


if __name__ == "__main__":
    main()
