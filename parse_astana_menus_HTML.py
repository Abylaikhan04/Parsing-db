"""
Парсинг меню из HTML страниц Wolt для Астаны
Использует список из astana_wolt_restaurants.json
"""

import httpx
import json
import time
import re
from pathlib import Path

# === КООРДИНАТЫ АСТАНЫ ===
ASTANA_LAT = 51.169392
ASTANA_LON = 71.449074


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
                        
                        # Извлекаем URL изображения
                        if "image" in item:
                            image_data = item["image"]
                            if isinstance(image_data, str):
                                dish["image"] = image_data
                            elif isinstance(image_data, dict):
                                dish["image"] = image_data.get("url", "")
                        else:
                            dish["image"] = ""
                        
                        dishes.append(dish)
                
                if dishes:
                    return dishes
                    
            except Exception as e:
                print(f"        [!] Ошибка парсинга JSON: {e}")
                continue
    
    return dishes


def fetch_menu_from_webpage(venue_slug):
    """Загружает страницу ресторана и парсит меню"""
    url = f"https://wolt.com/ru/kaz/astana/restaurant/{venue_slug}"
    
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
            print(f"        [!] HTTP {response.status_code}")
            return []
        
        html = response.text
        dishes = parse_menu_from_html(html)
        
        return dishes
        
    except Exception as e:
        print(f"        [!] Ошибка: {e}")
        return []


def main():
    # Загружаем каталог ресторанов
    catalog_file = Path("astana_wolt_restaurants.json")
    
    if not catalog_file.exists():
        print(f"[!] Файл {catalog_file.name} не найден!")
        return
    
    print("=" * 80)
    print("ПАРСИНГ МЕНЮ ИЗ HTML СТРАНИЦ WOLT (АСТАНА)")
    print("=" * 80)
    
    with open(catalog_file, "r", encoding="utf-8") as f:
        restaurants = json.load(f)
    
    print(f"[✓] Загружено {len(restaurants)} ресторанов из каталога")
    
    # Загружаем прогресс если есть
    progress_file = Path("astana_menus_HTML_progress.json")
    
    if progress_file.exists():
        print(f"[*] Найден файл прогресса, загружаем...")
        with open(progress_file, "r", encoding="utf-8") as f:
            progress = json.load(f)
        print(f"[✓] Загружено {len(progress)} записей")
    else:
        progress = {}
    
    # Статистика
    stats = {
        "total": len(restaurants),
        "processed": len(progress),
        "success": sum(1 for v in progress.values() if v.get("menu")),
        "failed": sum(1 for v in progress.values() if not v.get("menu")),
        "total_dishes": sum(len(v.get("menu", [])) for v in progress.values())
    }
    
    print(f"\n[STATS] Обработано: {stats['processed']}/{stats['total']}")
    print(f"        Успешно: {stats['success']}")
    print(f"        Не найдено: {stats['failed']}")
    print(f"        Всего блюд: {stats['total_dishes']}")
    
    # Парсим меню
    print("\n" + "=" * 80)
    print("ЗАГРУЗКА МЕНЮ")
    print("=" * 80)
    
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant.get("name", "Без названия")
        slug = restaurant.get("slug", "")
        
        # Пропускаем если уже обработан
        if slug in progress:
            continue
        
        if not slug:
            progress[slug] = {
                "name": name,
                "error": "no_slug",
                "menu": []
            }
            continue
        
        print(f"\n[{i}/{len(restaurants)}] {name[:60]}")
        print(f"    Slug: {slug}")
        print(f"    [*] Загружаем HTML страницу...")
        
        menu = fetch_menu_from_webpage(slug)
        
        if menu:
            progress[slug] = {
                "name": name,
                "menu": menu,
                "restaurant_data": restaurant
            }
            stats["success"] += 1
            stats["total_dishes"] += len(menu)
            print(f"    [✓] Получено {len(menu)} блюд!")
        else:
            progress[slug] = {
                "name": name,
                "error": "no_menu_in_html",
                "menu": [],
                "restaurant_data": restaurant
            }
            stats["failed"] += 1
            print(f"    [-] Меню не найдено в HTML")
        
        stats["processed"] += 1
        
        time.sleep(2)  # Задержка для вежливости
        
        # Промежуточное сохранение каждые 10 ресторанов
        if i % 10 == 0:
            with open(progress_file, "w", encoding="utf-8") as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)
            
            print(f"\n[STATS] Обработано: {stats['processed']}/{stats['total']}")
            print(f"        Успешно: {stats['success']}")
            print(f"        Не найдено: {stats['failed']}")
            print(f"        Всего блюд: {stats['total_dishes']}")
    
    # ФИНАЛ
    print("\n" + "=" * 80)
    print("ИТОГОВАЯ СТАТИСТИКА")
    print("=" * 80)
    print(f"Всего ресторанов: {stats['total']}")
    print(f"Обработано: {stats['processed']}")
    print(f"Успешно: {stats['success']}")
    print(f"Не найдено: {stats['failed']}")
    print(f"Всего блюд: {stats['total_dishes']}")
    
    # Сохраняем финальный результат
    with open(progress_file, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)
    print(f"\n[✓] Прогресс сохранён: {progress_file}")
    
    # Сохраняем также в формате списка для удобства
    results_file = Path("astana_menus_HTML.json")
    results = []
    
    for slug, data in progress.items():
        if data.get("menu"):
            results.append({
                "name": data.get("name"),
                "slug": slug,
                "menu": data.get("menu"),
                "restaurant_data": data.get("restaurant_data", {})
            })
    
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[✓] Результаты сохранены: {results_file}")
    
    print("\n" + "=" * 80)
    print("[✓] ГОТОВО!")
    print("=" * 80)


if __name__ == "__main__":
    main()
