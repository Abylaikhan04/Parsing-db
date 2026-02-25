"""
Парсер меню Алматы по образцу Шымкента
Извлекает JSON из HTML вместо использования Selenium
"""
import json
import re
import httpx
from pathlib import Path
from datetime import datetime

def parse_menu_from_html(html):
    """Извлекает меню из JSON встроенного в HTML"""
    dishes = []
    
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
                        # Разные форматы цен - ВАЖНО: цена в центах!
                        price = 0
                        if "baseprice" in item:
                            price = item.get("baseprice", 0) / 100
                        elif "price" in item:
                            price_data = item["price"]
                            if isinstance(price_data, (int, float)):
                                price = price_data / 100
                            elif isinstance(price_data, dict):
                                price = price_data.get("amount", 0) / 100
                        
                        # Изображение
                        image_url = ""
                        if "image" in item:
                            img_data = item["image"]
                            if isinstance(img_data, dict):
                                image_url = img_data.get("url", "")
                            elif isinstance(img_data, str):
                                image_url = img_data
                        
                        dish = {
                            "name": item.get("name", ""),
                            "price": price,
                            "description": item.get("description", ""),
                            "category": cat_name,
                            "image_url": image_url
                        }
                        dishes.append(dish)
                
                if dishes:
                    return dishes
                    
            except Exception as e:
                print(f"      Ошибка парсинга JSON: {e}")
                continue
    
    return dishes


def fetch_menu_from_webpage(venue_slug):
    """Загружает страницу ресторана и парсит меню"""
    url = f"https://wolt.com/ru/kaz/almaty/restaurant/{venue_slug}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=30, follow_redirects=True)
        
        if response.status_code != 200:
            print(f"      HTTP {response.status_code}")
            return []
        
        html = response.text
        dishes = parse_menu_from_html(html)
        
        return dishes
        
    except Exception as e:
        print(f"      Ошибка: {e}")
        return []


def main():
    print("="*70)
    print("ПАРСИНГ МЕНЮ АЛМАТЫ (по образцу Шымкента)")
    print("="*70)
    
    # Загружаем каталог ресторанов
    catalog_file = Path("almaty_wolt_restaurants.json")
    
    if not catalog_file.exists():
        print(f"\n❌ Файл {catalog_file} не найден!")
        return
    
    with open(catalog_file, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"\n✅ Загружено ресторанов: {len(restaurants)}")
    
    # Загружаем прогресс если есть
    progress_file = Path("almaty_menus_progress.json")
    if progress_file.exists():
        with open(progress_file, 'r', encoding='utf-8') as f:
            progress_data = json.load(f)
        print(f"✅ Продолжаем с прогресса...")
    else:
        progress_data = restaurants.copy()
        for r in progress_data:
            r['menu'] = []
            r['menu_parsed'] = False
    
    processed = len([r for r in progress_data if r.get('menu_parsed')])
    print(f"✅ Уже обработано: {processed}/{len(restaurants)}")
    print(f"\n{'='*70}\n")
    
    # Обрабатываем рестораны
    for idx, restaurant in enumerate(progress_data):
        if restaurant.get('menu_parsed'):
            continue
        
        name = restaurant.get('name', 'Unknown')
        slug = restaurant.get('slug', '')
        
        print(f"[{idx+1}/{len(restaurants)}] {name}")
        
        if not slug:
            print(f"   ⚠️  Нет slug")
            restaurant['menu_parsed'] = True
            continue
        
        menu = fetch_menu_from_webpage(slug)
        
        restaurant['menu'] = menu
        restaurant['menu_parsed'] = True
        
        if menu:
            print(f"   ✅ Собрано: {len(menu)} блюд")
            # Показываем примеры с ценами
            for dish in menu[:2]:
                print(f"      - {dish['name']} ({dish['price']}₸)")
        else:
            print(f"   ⚠️  Меню пустое")
        
        # Сохраняем каждые 10 ресторанов
        if (idx + 1) % 10 == 0:
            with open(progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress_data, f, ensure_ascii=False, indent=2)
            print(f"\n💾 Прогресс сохранён\n")
    
    # Финальное сохранение
    with open(progress_file, 'w', encoding='utf-8') as f:
        json.dump(progress_data, f, ensure_ascii=False, indent=2)
    
    # Статистика
    with_menu = len([r for r in progress_data if len(r.get('menu', [])) > 0])
    total_dishes = sum(len(r.get('menu', [])) for r in progress_data)
    
    print("\n" + "="*70)
    print("ПАРСИНГ ЗАВЕРШЁН!")
    print("="*70)
    print(f"Ресторанов с меню: {with_menu}/{len(restaurants)}")
    print(f"Всего блюд: {total_dishes}")
    print(f"Среднее: {total_dishes/with_menu if with_menu > 0 else 0:.1f} блюд/ресторан")
    print("="*70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Прервано пользователем")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
