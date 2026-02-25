#!/usr/bin/env python3
"""
Загрузка ПОЛНЫХ страниц ресторанов Wolt
Используем тот же API что работал для каталога
"""

import httpx
import json
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
CATALOG_FILE = BASE_DIR / "exports" / "shymkent_wolt_catalog.json"
OUTPUT_FILE = BASE_DIR / "exports" / "shymkent_wolt_full_pages.json"

def fetch_restaurant_page(slug):
    """Получает полную страницу ресторана"""
    
    # Используем тот же домен что работал для каталога
    url = f"https://restaurant-api.wolt.com/v1/pages/restaurants/{slug}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'ru-RU,ru;q=0.9',
        'Origin': 'https://wolt.com'
    }
    
    try:
        with httpx.Client(timeout=15, headers=headers) as client:
            resp = client.get(url)
            
            if resp.status_code == 200 and len(resp.content) > 100:
                return resp.json()
            else:
                return None
                
    except Exception as e:
        return None

def main():
    print("=" * 80)
    print("ЗАГРУЗКА ПОЛНЫХ СТРАНИЦ РЕСТОРАНОВ WOLT")
    print("=" * 80)
    print()
    
    # Загружаем каталог
    with open(CATALOG_FILE, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    
    # Тестируем на ресторанах БЕЗ preview меню
    test_restaurants = [r for r in catalog if not r.get('venue_preview_items')][:10]
    
    print(f"[*] Тестирование на {len(test_restaurants)} ресторанах без preview...")
    print()
    
    results = []
    success = 0
    
    for idx, rest in enumerate(test_restaurants, 1):
        slug = rest.get('slug', '')
        name = rest.get('name', 'Unknown')
        
        print(f"[{idx}/{len(test_restaurants)}] {name}")
        print(f"  URL: https://restaurant-api.wolt.com/v1/pages/restaurants/{slug}")
        
        if not slug:
            print(f"  ✗ Нет slug")
            continue
        
        page_data = fetch_restaurant_page(slug)
        
        if page_data:
            print(f"  ✓ Получено: {len(json.dumps(page_data))} bytes")
            
            # Анализируем структуру
            if isinstance(page_data, dict):
                print(f"  Keys: {list(page_data.keys())}")
                
                # Ищем меню
                menu_found = False
                if 'sections' in page_data:
                    for section in page_data.get('sections', []):
                        items = section.get('items', [])
                        if items:
                            print(f"    Section '{section.get('title', '')}': {len(items)} items")
                            menu_found = True
                
                if menu_found:
                    results.append({
                        'slug': slug,
                        'name': name,
                        'page_data': page_data
                    })
                    success += 1
        else:
            print(f"  ✗ Ошибка или пустой ответ")
        
        time.sleep(1)
        print()
    
    # Сохраняем результаты
    if results:
        print(f"[*] Сохраняю {len(results)} страниц...")
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Итоги
    print()
    print("=" * 80)
    print("РЕЗУЛЬТАТЫ")
    print("=" * 80)
    print(f"Протестировано: {len(test_restaurants)}")
    print(f"Успешно: {success}")
    print(f"Файл: {OUTPUT_FILE if results else 'нет данных'}")
    print()
    
    if success == 0:
        print("[!] Полные страницы не доступны через API")
        print("[!] Остается только Selenium для скрапинга HTML")

if __name__ == "__main__":
    main()
