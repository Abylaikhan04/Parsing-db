"""
Полный парсер всех заведений Шымкента с restoran.kz (с пагинацией)
"""
import json
import re
import time
import ssl
from urllib.request import urlopen, Request
from urllib.parse import urljoin

def fetch_page(url, max_retries=3):
    """Загружает страницу с повторными попытками"""
    context = ssl._create_unverified_context()
    
    for attempt in range(max_retries):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            req = Request(url, headers=headers)
            with urlopen(req, timeout=30, context=context) as response:
                return response.read().decode('utf-8')
        except Exception as e:
            print(f"  Ошибка загрузки (попытка {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
    return None

def extract_restaurants_from_page(html, category):
    """Извлекает рестораны из HTML страницы"""
    restaurants = []
    
    # Ищем все ссылки на заведения этой категории
    pattern = rf'href="(/{category}/\d+-[^"]+)"'
    links = re.findall(pattern, html)
    
    seen = set()
    for link in links:
        # Пропускаем дубликаты и ссылки с параметрами
        if link in seen or '?' in link or '#' in link:
            continue
        seen.add(link)
        
        # Извлекаем ID и название из URL
        match = re.search(rf'/{category}/(\d+)-([^/?#]+)', link)
        if match:
            rest_id = match.group(1)
            rest_name = match.group(2).replace('-', ' ').title()
            
            restaurants.append({
                'id': rest_id,
                'name': rest_name,
                'url': f'https://shym.restoran.kz{link}',
                'category': category
            })
    
    return restaurants

def get_total_pages(html):
    """Определяет общее количество страниц из пагинации"""
    # Ищем ссылки пагинации типа ?page=2, ?page=3 и т.д.
    pages = re.findall(r'\?page=(\d+)', html)
    if pages:
        return max(int(p) for p in pages)
    return 1

def parse_restaurant_details(url):
    """Парсит детали заведения"""
    html = fetch_page(url)
    if not html:
        return {}
    
    details = {}
    
    # Адрес
    addr_match = re.search(r'<span class="adr">([^<]+)</span>', html)
    if addr_match:
        details['address'] = addr_match.group(1).strip()
    
    # Телефон
    phone_match = re.search(r'<a[^>]*class="[^"]*tel[^"]*"[^>]*>([^<]+)</a>', html)
    if phone_match:
        details['phone'] = phone_match.group(1).strip()
    
    # Рейтинг
    rating_match = re.search(r'"ratingValue">([0-9.]+)</span>', html)
    if rating_match:
        details['rating'] = float(rating_match.group(1))
    
    # Фото
    images = re.findall(r'<img[^>]*src="(https://restoran\.kz/[^"]*images[^"]+)"', html)
    if images:
        details['images'] = list(set(images))[:5]  # Первые 5 уникальных
    
    # Описание
    desc_match = re.search(r'<div class="description">([^<]+)', html)
    if desc_match:
        details['description'] = desc_match.group(1).strip()
    
    # Часы работы
    hours_match = re.search(r'<div class="schedule">([^<]+)</div>', html)
    if hours_match:
        details['hours'] = hours_match.group(1).strip()
    
    return details

def parse_category_all_pages(category, category_name):
    """Парсит все страницы категории"""
    print(f"\n{'='*70}")
    print(f"📂 Категория: {category_name}")
    print(f"{'='*70}")
    
    all_restaurants = []
    
    # Загружаем первую страницу чтобы узнать количество страниц
    first_page_url = f'https://shym.restoran.kz/{category}'
    print(f"Загрузка: {first_page_url}")
    html = fetch_page(first_page_url)
    
    if not html:
        print(f"❌ Не удалось загрузить {first_page_url}")
        return []
    
    # Извлекаем рестораны с первой страницы
    restaurants = extract_restaurants_from_page(html, category)
    all_restaurants.extend(restaurants)
    print(f"  Страница 1: найдено {len(restaurants)} заведений")
    
    # Определяем количество страниц
    total_pages = get_total_pages(html)
    print(f"📄 Всего страниц: {total_pages}")
    
    # Парсим остальные страницы
    for page in range(2, total_pages + 1):
        page_url = f'https://shym.restoran.kz/{category}?page={page}'
        print(f"  Загрузка страницы {page}/{total_pages}...")
        
        html = fetch_page(page_url)
        if html:
            restaurants = extract_restaurants_from_page(html, category)
            all_restaurants.extend(restaurants)
            print(f"    Найдено: {len(restaurants)} заведений")
        
        time.sleep(1)  # Пауза между запросами
    
    # Убираем дубликаты по ID
    unique_restaurants = {}
    for r in all_restaurants:
        unique_restaurants[r['id']] = r
    
    result = list(unique_restaurants.values())
    print(f"✅ Итого уникальных заведений: {len(result)}")
    
    return result

def main():
    print("="*70)
    print(" 🍽️  ПОЛНЫЙ ПАРСИНГ ЗАВЕДЕНИЙ ШЫМКЕНТА")
    print("="*70)
    
    categories = [
        ('restaurant', 'Рестораны', 692),
        ('banquet', 'Банкетные залы', 338),
        ('pub', 'Пабы, бары', 296),
        ('cafe', 'Кафе', 1137),
        ('karaoke', 'Караоке', 84),
        ('summer', 'Летние площадки', 93),
        ('coffee', 'Кофейни', 792),
        ('cookery', 'Кулинарии, кондитерские', 330),
        ('dining', 'Столовые', 47)
    ]
    
    all_data = []
    
    for category, name, expected in categories:
        restaurants = parse_category_all_pages(category, name)
        
        # Спрашиваем, нужно ли загружать детали
        if restaurants:
            print(f"\n💡 Найдено {len(restaurants)} из ожидаемых {expected}")
            load_details = input(f"Загрузить детали для категории '{name}'? (y/n): ").lower()
            
            if load_details == 'y':
                print(f"⏳ Загрузка деталей для {len(restaurants)} заведений...")
                for i, restaurant in enumerate(restaurants, 1):
                    print(f"  [{i}/{len(restaurants)}] {restaurant['name']}")
                    details = parse_restaurant_details(restaurant['url'])
                    restaurant.update(details)
                    
                    # Сохраняем прогресс каждые 50 заведений
                    if i % 50 == 0:
                        with open(f'progress_{category}.json', 'w', encoding='utf-8') as f:
                            json.dump(restaurants[:i], f, ensure_ascii=False, indent=2)
                        print(f"    💾 Сохранен прогресс: {i} заведений")
                    
                    time.sleep(0.5)  # Пауза между запросами
        
        all_data.extend(restaurants)
        
        # Сохраняем промежуточный результат
        with open('shymkent_all_progress.json', 'w', encoding='utf-8') as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)
    
    # Финальное сохранение
    output_file = 'shymkent_all_establishments.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*70}")
    print(f"✅ ГОТОВО!")
    print(f"{'='*70}")
    print(f"📊 Всего заведений: {len(all_data)}")
    print(f"📁 Данные сохранены: {output_file}")
    print(f"{'='*70}")
    
    # Статистика по категориям
    print("\n📈 Статистика:")
    by_category = {}
    for r in all_data:
        cat = r.get('category', 'unknown')
        by_category[cat] = by_category.get(cat, 0) + 1
    
    for cat, count in sorted(by_category.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")

if __name__ == "__main__":
    main()
