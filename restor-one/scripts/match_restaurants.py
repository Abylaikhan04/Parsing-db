"""
Скрипт для сопоставления 2GIS ресторанов с меню из Яндекс.Еда
"""

import json
from pathlib import Path
from difflib import SequenceMatcher

def similarity(a, b):
    """Вычисляет схожесть двух строк (0-1)"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def normalize_name(name):
    """Нормализует название ресторана для сравнения"""
    # Убираем типичные суффиксы
    suffixes = [
        ", кафе", ", ресторан", ", бар", ", пиццерия", ", кофейня",
        ", столовая", ", чайхана", ", суши-бар", ", лаундж-бар",
        ", караоке-бар", ", ресто-бар", ", гриль-бар", ", паб"
    ]
    
    normalized = name.lower()
    for suffix in suffixes:
        if normalized.endswith(suffix):
            normalized = normalized[:-len(suffix)]
            break
    
    return normalized.strip()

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
    
    # Загружаем меню
    print("[*] Загружаем меню из Яндекс.Еда...")
    yandex_menus = {}
    for rest in yandex_restaurants:
        slug = rest.get("slug")
        if slug and rest.get("menu"):
            yandex_menus[slug] = rest["menu"]
    print(f"    Ресторанов с меню: {len(yandex_menus)}")
    
    # Создаем индекс Яндекс.Еда ресторанов по нормализованным названиям
    yandex_index = {}
    for rest in yandex_restaurants:
        normalized = normalize_name(rest["name"])
        yandex_index[normalized] = rest
    
    print("\n[*] Сопоставление ресторанов...")
    print("-" * 80)
    
    matches = []
    matched_gis_ids = set()
    matched_yandex_slugs = set()
    
    # Сопоставление
    for gis_rest in gis_restaurants:
        gis_name = gis_rest["name"]
        gis_normalized = normalize_name(gis_name)
        
        best_match = None
        best_score = 0
        
        # Точное совпадение
        if gis_normalized in yandex_index:
            best_match = yandex_index[gis_normalized]
            best_score = 1.0
        else:
            # Поиск по схожести
            for yandex_name, yandex_rest in yandex_index.items():
                score = similarity(gis_normalized, yandex_name)
                if score > best_score and score >= 0.8:  # Порог схожести 80%
                    best_score = score
                    best_match = yandex_rest
        
        if best_match and best_match.get("slug") in yandex_menus:
            matches.append({
                "gis_restaurant": gis_rest,
                "yandex_restaurant": best_match,
                "menu": yandex_menus[best_match["slug"]],
                "similarity": best_score
            })
            matched_gis_ids.add(gis_rest["two_gis_id"])
            matched_yandex_slugs.add(best_match["slug"])
            
            print(f"[MATCH {len(matches)}] {gis_name[:50]:<50} <=> {best_match['name'][:50]:<50} ({best_score:.2%})")
    
    print("\n" + "=" * 80)
    print(f"[ИТОГО] Найдено совпадений: {len(matches)}")
    print(f"    2GIS ресторанов с меню: {len(matched_gis_ids)}")
    print(f"    Яндекс.Еда ресторанов использовано: {len(matched_yandex_slugs)}")
    print(f"    2GIS ресторанов без меню: {len(gis_restaurants) - len(matched_gis_ids)}")
    print(f"    Яндекс.Еда меню не использовано: {len(yandex_menus) - len(matched_yandex_slugs)}")
    
    # Сохраняем результаты
    print("\n[*] Сохраняем результаты...")
    
    # Полные данные для импорта
    output_file = exports_dir / "matched_restaurants_with_menus.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(matches, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] {output_file}")
    
    # Список несопоставленных 2GIS ресторанов
    unmatched_gis = [r for r in gis_restaurants if r["two_gis_id"] not in matched_gis_ids]
    unmatched_file = exports_dir / "2gis_restaurants_without_menu.json"
    with open(unmatched_file, "w", encoding="utf-8") as f:
        json.dump(unmatched_gis, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] {unmatched_file}")
    print(f"    Ресторанов без меню: {len(unmatched_gis)}")
    
    # Статистика по блюдам
    total_dishes = sum(len(m["menu"]) for m in matches)
    print(f"\n[STATS] Всего блюд в меню: {total_dishes}")
    print(f"[STATS] Среднее блюд на ресторан: {total_dishes / len(matches):.1f}")

if __name__ == "__main__":
    main()
