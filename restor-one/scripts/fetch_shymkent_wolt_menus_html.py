"""
Парсинг меню из веб-страниц Wolt для уже загруженных ресторанов
Использует список из shymkent_wolt_catalog.json
"""

import httpx
import json
import time
import re
from pathlib import Path

# === КООРДИНАТЫ ШЫМКЕНТА ===
SHYMKENT_LAT = 42.3417
SHYMKENT_LON = 69.5901


def parse_menu_from_html(html):
    """Парсит меню из HTML страницы Wolt"""
    dishes = []
    
    # Ищем JSON с данными меню в HTML
    # Wolt встраивает данные в <script> теги
    patterns = [
        r'window\.__INITIAL_STATE__\s*=\s*({.+?});',
        r'window\.__PRELOADED_STATE__\s*=\s*({.+?});',
        r'"menu":\s*({.+?"categories".+?})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, html, re.DOTALL)
        if match:
            try:
                json_str = match.group(1)
                data = json.loads(json_str)
                
                # Ищем categories в структуре
                categories = []
                
                if "menu" in data:
                    menu_data = data["menu"]
                    if "categories" in menu_data:
                        categories = menu_data["categories"]
                elif "categories" in data:
                    categories = data["categories"]
                
                # Извлекаем блюда
                for category in categories:
                    cat_name = category.get("name", "")
                    items = category.get("items", [])
                    
                    for item in items:
                        # Разные форматы цен
                        price = 0
                        if "baseprice" in item:
                            price = item.get("baseprice", 0) / 100
                        elif "price" in item:
                            price_data = item["price"]
                            if isinstance(price_data, (int, float)):
                                price = price_data
                            elif isinstance(price_data, dict):
                                price = price_data.get("amount", 0) / 100
                        
                        dish = {
                            "name": item.get("name", ""),
                            "price": price,
                            "description": item.get("description", ""),
                            "category": cat_name
                        }
                        dishes.append(dish)
                
                if dishes:
                    return dishes
                    
            except:
                continue
    
    return dishes


def fetch_menu_from_webpage(venue_slug):
    """Загружает страницу ресторана и парсит меню"""
    url = f"https://wolt.com/ru/kaz/shymkent/restaurant/{venue_slug}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=30, follow_redirects=True)
        
        if response.status_code != 200:
            return []
        
        html = response.text
        dishes = parse_menu_from_html(html)
        
        return dishes
        
    except Exception as e:
        return []


def main():
    exports_dir = Path(__file__).parent.parent / "exports"
    
    # Загружаем каталог ресторанов из предыдущего скрипта
    catalog_file = exports_dir / "shymkent_wolt_catalog.json"
    
    if not catalog_file.exists():
        print(f"[!] Файл {catalog_file.name} не найден!")
        print("[!] Сначала запустите fetch_shymkent_wolt.py")
        return
    
    print("=" * 80)
    print("ПАРСИНГ МЕНЮ ИЗ ВЕБ-СТРАНИЦ WOLT")
    print("=" * 80)
    
    with open(catalog_file, "r", encoding="utf-8") as f:
        restaurants = json.load(f)
    
    print(f"[✓] Загружено {len(restaurants)} ресторанов из каталога")
    
    # Загружаем уже обработанные результаты если есть
    results_file = exports_dir / "shymkent_wolt_2gis_full.json"
    
    if results_file.exists():
        print(f"[*] Найден файл с результатами, загружаем...")
        with open(results_file, "r", encoding="utf-8") as f:
            existing_data = json.load(f)
            results = existing_data.get("restaurants", [])
        print(f"[✓] Загружено {len(results)} уже обработанных ресторанов")
    else:
        print(f"[!] Файл результатов не найден")
        print(f"[!] Сначала дождитесь завершения fetch_shymkent_wolt.py")
        return
    
    # Обновляем меню для ресторанов
    print("\n" + "=" * 80)
    print("ОБНОВЛЕНИЕ МЕНЮ ИЗ HTML")
    print("=" * 80)
    
    stats = {
        "total": len(results),
        "updated": 0,
        "with_menu": 0,
        "total_dishes": 0
    }
    
    for i, result in enumerate(results, 1):
        wolt_data = result.get("wolt_data", {})
        name = wolt_data.get("name", "Без названия")
        slug = wolt_data.get("slug", "")
        
        # Пропускаем если уже есть меню
        if result.get("menu") and len(result["menu"]) > 0:
            stats["with_menu"] += 1
            stats["total_dishes"] += len(result["menu"])
            continue
        
        if not slug:
            continue
        
        print(f"\n[{i}/{len(results)}] {name[:60]}")
        print(f"    [*] Загружаем HTML страницу...")
        
        menu = fetch_menu_from_webpage(slug)
        
        if menu:
            result["menu"] = menu
            stats["updated"] += 1
            stats["with_menu"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] Получено {len(menu)} блюд!")
        else:
            print(f"    [-] Меню не найдено в HTML")
        
        time.sleep(1)  # Больше задержка для веб-запросов
        
        # Промежуточное сохранение каждые 10 ресторанов
        if i % 10 == 0:
            temp_file = exports_dir / "shymkent_wolt_menus_TEMP.json"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump({
                    "stats": stats,
                    "restaurants": results
                }, f, ensure_ascii=False, indent=2)
            
            print(f"\n[STATS] Обновлено: {stats['updated']}")
            print(f"        С меню: {stats['with_menu']}/{len(results)}")
            print(f"        Всего блюд: {stats['total_dishes']}")
    
    # ФИНАЛ
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов: {stats['total']}")
    print(f"Обновлено меню: {stats['updated']}")
    print(f"С меню: {stats['with_menu']} ({stats['with_menu']/stats['total']*100:.1f}%)")
    print(f"Всего блюд: {stats['total_dishes']}")
    print("=" * 80)
    
    # Сохраняем обновленный результат
    output_file = exports_dir / "shymkent_wolt_2gis_full_UPDATED.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "stats": stats,
            "restaurants": results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n[✓] Обновленные результаты сохранены: {output_file}")
    
    # Удаляем временный
    temp_file = exports_dir / "shymkent_wolt_menus_TEMP.json"
    if temp_file.exists():
        temp_file.unlink()


if __name__ == "__main__":
    main()
