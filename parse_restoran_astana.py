"""
Парсер ресторанов Астаны с сайта restoran.kz
По аналогии с успешными парсерами для Алматы и Шымкента
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime

# Базовый URL
BASE_URL = "https://restoran.kz"

# Категории для парсинга
CATEGORIES = {
    'restaurant': 'Рестораны',
    'cafe': 'Кафе',
    'pub': 'Пабы и бары',
    'coffee': 'Кофейни',
    'fast-food': 'Фастфуд',
    'banquet': 'Банкетные залы',
    'karaoke': 'Караоке',
    'summer': 'Летние площадки'
}

def parse_category(category_slug):
    """Парсит одну категорию"""
    
    all_places = []
    page = 1
    
    print(f"\n📂 Категория: {CATEGORIES.get(category_slug, category_slug)}")
    
    while True:
        url = f"{BASE_URL}/{category_slug}?city=astana&page={page}"
        
        try:
            print(f"   Страница {page}...", end=" ")
            
            response = requests.get(url, timeout=15)
            
            if response.status_code != 200:
                print(f"❌ Ошибка {response.status_code}")
                break
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Ищем карточки ресторанов
            cards = soup.find_all('div', class_='place-card') or soup.find_all('a', class_='place-item')
            
            if not cards:
                print(f"✅ Конец (нет карточек)")
                break
            
            print(f"найдено {len(cards)} заведений")
            
            for card in cards:
                try:
                    # Извлекаем данные
                    place = {}
                    
                    # Название
                    name_elem = card.find('h3') or card.find('div', class_='place-name')
                    if name_elem:
                        place['name'] = name_elem.get_text(strip=True)
                    
                    # Адрес
                    address_elem = card.find('div', class_='place-address') or card.find('span', class_='address')
                    if address_elem:
                        place['address'] = address_elem.get_text(strip=True)
                    
                    # Телефон
                    phone_elem = card.find('div', class_='place-phone') or card.find('a', href=lambda x: x and 'tel:' in x)
                    if phone_elem:
                        place['phone'] = phone_elem.get_text(strip=True)
                    
                    # Ссылка
                    link_elem = card.find('a', href=True)
                    if link_elem:
                        place['url'] = BASE_URL + link_elem['href'] if not link_elem['href'].startswith('http') else link_elem['href']
                    
                    # Фото
                    img_elem = card.find('img', src=True)
                    if img_elem:
                        place['photo_url'] = img_elem['src'] if img_elem['src'].startswith('http') else BASE_URL + img_elem['src']
                    
                    # Категория
                    place['category'] = CATEGORIES.get(category_slug, category_slug)
                    place['city'] = 'Astana'
                    place['parsed_at'] = datetime.now().isoformat()
                    
                    if place.get('name'):
                        all_places.append(place)
                
                except Exception as e:
                    continue
            
            # Переход на следующую страницу
            page += 1
            time.sleep(1)  # Пауза между запросами
            
            # Ограничение страниц
            if page > 20:
                print(f"⚠️ Достигнут лимит страниц (20)")
                break
        
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            break
    
    print(f"✅ Итого: {len(all_places)} заведений в категории '{CATEGORIES.get(category_slug, category_slug)}'")
    return all_places

def main():
    print("=" * 80)
    print("🍽️  ПАРСИНГ РЕСТОРАНОВ АСТАНЫ С RESTORAN.KZ")
    print("=" * 80)
    
    all_establishments = []
    
    # Парсим каждую категорию
    for category_slug in CATEGORIES.keys():
        places = parse_category(category_slug)
        all_establishments.extend(places)
        
        # Сохраняем промежуточный результат
        with open('astana_restoran_kz_progress.json', 'w', encoding='utf-8') as f:
            json.dump(all_establishments, f, ensure_ascii=False, indent=2)
    
    # Убираем дубликаты по названию+адресу
    unique_places = {}
    for place in all_establishments:
        key = (place.get('name', '').lower(), place.get('address', '').lower())
        if key not in unique_places:
            unique_places[key] = place
    
    final_list = list(unique_places.values())
    
    # Финальное сохранение
    with open('astana_restoran_kz_all.json', 'w', encoding='utf-8') as f:
        json.dump(final_list, f, ensure_ascii=False, indent=2)
    
    # Статистика
    print()
    print("=" * 80)
    print("✅ ПАРСИНГ ЗАВЕРШЁН!")
    print("=" * 80)
    print(f"📊 Всего собрано: {len(all_establishments)} записей")
    print(f"✨ Уникальных: {len(final_list)} заведений")
    print(f"📁 Файл: astana_restoran_kz_all.json")
    print()
    
    # Статистика по категориям
    print("📊 По категориям:")
    for category in CATEGORIES.values():
        count = sum(1 for p in final_list if p.get('category') == category)
        if count > 0:
            print(f"   {category}: {count}")
    
    print("=" * 80)

if __name__ == '__main__':
    main()
