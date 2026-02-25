"""
Сопоставление 2GIS ресторанов с Яндекс.Еда по названиям (fuzzy match)
и получение меню
"""

import json
import time
from pathlib import Path
from difflib import SequenceMatcher
import httpx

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

def similarity(a, b):
    """Вычисляет схожесть двух строк (0-1)"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def normalize_name(name):
    """Нормализует название ресторана"""
    # Убираем типы заведений
    words_to_remove = [
        "кафе", "ресторан", "бар", "пиццерия", "кофейня", "столовая",
        "чайхана", "суши-бар", "лаундж-бар", "караоке-бар", "ресто-бар",
        "гриль-бар", "паб", "пивной", "семейный", "итальянский", "японский",
        "сеть", "киоск", "служба", "доставки", "магазин", "дом"
    ]
    
    # Убираем спецсимволы и приводим к lowercase
    normalized = name.lower()
    normalized = normalized.replace(",", "").replace("-", " ").replace("  ", " ")
    
    words = normalized.split()
    filtered_words = [w for w in words if w not in words_to_remove]
    
    return " ".join(filtered_words).strip()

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
        return []

def main():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # Загружаем 2GIS рестораны
    print("[*] Загружаем рестораны из 2GIS...")
    with open(exports_dir / "2gis_almaty_restaurants.json", "r", encoding="utf-8") as f:
        gis_restaurants = json.load(f)
    print(f"    Всего: {len(gis_restaurants)}")
    
    # Загружаем Яндекс.Еда рестораны
    print("[*] Загружаем рестораны из Яндекс.Еда...")
    with open(exports_dir / "yandex_eda_all_restaurants.json", "r", encoding="utf-8") as f:
        yandex_restaurants = json.load(f)
    print(f"    Всего: {len(yandex_restaurants)}")
    
    # Создаем индекс Яндекс ресторанов
    yandex_normalized = []
    for yr in yandex_restaurants:
        yandex_normalized.append({
            "original": yr,
            "normalized": normalize_name(yr["name"]),
            "slug": yr["slug"]
        })
    
    print("\n[*] Начинаем сопоставление и загрузку меню...")
    print("-" * 80)
    
    results = []
    matched_count = 0
    menu_count = 0
    total_dishes = 0
    
    for i, gis_rest in enumerate(gis_restaurants, 1):
        gis_name = gis_rest["name"]
        gis_norm = normalize_name(gis_name)
        
        print(f"[{i}/{len(gis_restaurants)}] {gis_name[:50]}")
        print(f"    Нормализовано: '{gis_norm}'")
        
        # Поиск лучшего совпадения
        best_match = None
        best_score = 0
        
        for yn in yandex_normalized:
            score = similarity(gis_norm, yn["normalized"])
            if score > best_score:
                best_score = score
                best_match = yn
        
        if best_score >= 0.6:  # Порог 60%
            matched_count += 1
            yandex_rest = best_match["original"]
            slug = best_match["slug"]
            
            print(f"    [MATCH] {yandex_rest['name'][:50]} ({best_score:.1%})")
            print(f"    Меню...", end=" ")
            
            menu = get_menu_yandex(slug)
            
            if menu:
                menu_count += 1
                total_dishes += len(menu)
                print(f"[OK] {len(menu)} блюд")
                
                results.append({
                    "gis_restaurant": gis_rest,
                    "yandex_slug": slug,
                    "yandex_name": yandex_rest["name"],
                    "similarity": best_score,
                    "menu": menu
                })
            else:
                print("[X] Пустое")
            
            time.sleep(0.2)
        else:
            print(f"    [X] Не найдено (лучшее: {best_score:.1%})")
        
        # Статистика
        if i % 20 == 0:
            print(f"\n[STATS] Обработано: {i}/{len(gis_restaurants)}")
            print(f"    Сопоставлено: {matched_count}")
            print(f"    С меню: {menu_count}")
            print(f"    Всего блюд: {total_dishes}\n")
    
    print("\n" + "=" * 80)
    print(f"[ИТОГО]")
    print(f"    Ресторанов обработано: {len(gis_restaurants)}")
    print(f"    Сопоставлено: {matched_count}")
    print(f"    Получено меню: {menu_count}")
    print(f"    Всего блюд: {total_dishes}")
    if menu_count > 0:
        print(f"    Среднее блюд на ресторан: {total_dishes / menu_count:.1f}")
    
    # Сохраняем результаты
    print("\n[*] Сохраняем результаты...")
    
    output_file = exports_dir / "2gis_with_menus_final.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] {output_file}")
    print(f"    Ресторанов с меню: {len(results)}")

if __name__ == "__main__":
    main()
