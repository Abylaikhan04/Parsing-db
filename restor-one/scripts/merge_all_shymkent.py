#!/usr/bin/env python3
"""
Быстрое объединение: берёт все 335 из Wolt каталога
Для уже обработанных (220) использует данные с 2GIS
Для остальных (115) просто добавляет с координатами Wolt
"""

import json
from pathlib import Path

def main():
    # Загружаем полный каталог Wolt (335)
    wolt_file = Path("restor-one/exports/shymkent_wolt_catalog.json")
    # Загружаем частично обработанные (220 с поиском в 2GIS)
    merged_temp = Path("restor-one/exports/shymkent_wolt_2gis_merged_TEMP.json")
    
    print("=" * 80)
    print("ОБЪЕДИНЕНИЕ ВСЕХ 335 РЕСТОРАНОВ")
    print("=" * 80)
    print()
    
    with open(wolt_file, 'r', encoding='utf-8') as f:
        wolt_catalog = json.load(f)
    
    # Загружаем уже обработанные
    if merged_temp.exists():
        with open(merged_temp, 'r', encoding='utf-8') as f:
            processed = json.load(f)
    else:
        processed = []
    
    print(f"[*] Всего в каталоге Wolt: {len(wolt_catalog)}")
    print(f"[*] Уже обработано с 2GIS: {len(processed)}")
    print(f"[*] Нужно добавить: {len(wolt_catalog) - len(processed)}")
    print()
    
    # Создаём словарь обработанных по wolt_slug
    processed_dict = {item.get('wolt_slug'): item for item in processed}
    
    # Объединяем все
    all_restaurants = []
    skipped = 0
    
    for i, wolt_rest in enumerate(wolt_catalog, 1):
        slug = wolt_rest.get('slug', '')
        name = wolt_rest.get('name', '')
        
        # Если уже обработан - берём готовое
        if slug in processed_dict:
            all_restaurants.append(processed_dict[slug])
            if i % 50 == 0:
                print(f"[{i}/{len(wolt_catalog)}] Обработано...")
            continue
        
        # Иначе создаём новую запись только с данными Wolt
        address = wolt_rest.get('address', '')
        location = wolt_rest.get('location', [])
        
        if len(location) == 2:
            wolt_lon, wolt_lat = location
        else:
            print(f"[!] Пропущен {name}: нет координат")
            skipped += 1
            continue
        
        # Проверка координат Шымкента
        if not (41 <= wolt_lat <= 44 and 68 <= wolt_lon <= 71):
            print(f"[!] Пропущен {name}: координаты вне Шымкента ({wolt_lat}, {wolt_lon})")
            skipped += 1
            continue
        
        merged_item = {
            "name": name,
            "address": address,
            "latitude": wolt_lat,
            "longitude": wolt_lon,
            "phone": None,
            "two_gis_id": None,
            "wolt_slug": slug,
            "wolt_id": wolt_rest.get('id', ''),
            "rating": wolt_rest.get('rating', {}).get('score'),
            "rating_count": wolt_rest.get('rating', {}).get('volume'),
            "description": wolt_rest.get('short_description', ''),
            "tags": wolt_rest.get('tags', []),
            "price_range": wolt_rest.get('price_range'),
            "delivery_time": wolt_rest.get('estimate_range', ''),
            "source": "wolt"
        }
        
        all_restaurants.append(merged_item)
        
        if i % 50 == 0:
            print(f"[{i}/{len(wolt_catalog)}] Обработано...")
    
    # Сохраняем результат
    output_file = Path("restor-one/exports/shymkent_wolt_2gis_merged.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_restaurants, f, ensure_ascii=False, indent=2)
    
    with_2gis = sum(1 for r in all_restaurants if r.get('two_gis_id'))
    
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Всего ресторанов: {len(all_restaurants)}")
    print(f"С данными 2GIS: {with_2gis} ({with_2gis/len(all_restaurants)*100:.1f}%)")
    print(f"Только Wolt: {len(all_restaurants) - with_2gis}")
    print(f"Пропущено: {skipped}")
    print()
    print(f"Результат сохранен: {output_file}")
    print()


if __name__ == "__main__":
    main()
