"""
Скрипт для парсинга данных ресторанов с сайта shym.restoran.kz
"""
import json
import re
import time
import ssl
from urllib.request import urlopen, Request
from urllib.parse import urljoin
from html.parser import HTMLParser

class RestoranParser(HTMLParser):
    """HTML парсер для извлечения данных о ресторанах"""
    
    def __init__(self):
        super().__init__()
        self.restaurants = []
        self.current_restaurant = {}
        self.in_card = False
        self.in_title = False
        self.in_address = False
        self.in_rating = False
        self.current_link = None
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        # Ищем карточку ресторана
        if tag == 'div' and 'class' in attrs_dict:
            if 'place-card' in attrs_dict.get('class', ''):
                self.in_card = True
                self.current_restaurant = {}
        
        # Ссылка на ресторан
        if self.in_card and tag == 'a' and 'href' in attrs_dict:
            href = attrs_dict['href']
            if '/restaurant/' in href or '/cafe/' in href:
                self.current_link = href
                self.in_title = True
        
        # Изображение ресторана
        if self.in_card and tag == 'img' and 'src' in attrs_dict:
            self.current_restaurant['image_url'] = attrs_dict['src']
            if 'alt' in attrs_dict:
                self.current_restaurant['name'] = attrs_dict['alt']
    
    def handle_data(self, data):
        data = data.strip()
        if not data:
            return
            
        if self.in_title and self.current_link:
            self.current_restaurant['name'] = data
            self.current_restaurant['url'] = self.current_link
            self.in_title = False
            self.current_link = None
        
        # Адрес, рейтинг и другие данные
        if self.in_card and data:
            if 'address' not in self.current_restaurant and any(word in data.lower() for word in ['ул.', 'пр.', 'проспект', 'улица']):
                self.current_restaurant['address'] = data
            elif data.replace('.', '').replace(',', '').isdigit() and 'rating' not in self.current_restaurant:
                try:
                    rating = float(data.replace(',', '.'))
                    if 0 <= rating <= 5:
                        self.current_restaurant['rating'] = rating
                except:
                    pass
    
    def handle_endtag(self, tag):
        if tag == 'div' and self.in_card:
            if self.current_restaurant.get('name'):
                self.restaurants.append(self.current_restaurant.copy())
            self.in_card = False
            self.current_restaurant = {}

def fetch_page(url, max_retries=3):
    """Загружает страницу с повторными попытками"""
    context = ssl._create_unverified_context()
    
    for attempt in range(max_retries):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            req = Request(url, headers=headers)
            with urlopen(req, timeout=30, context=context) as response:
                return response.read().decode('utf-8')
        except Exception as e:
            print(f"Ошибка загрузки {url} (попытка {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                return None

def extract_restaurants_simple(html):
    """Простое извлечение ресторанов через регулярные выражения"""
    restaurants = []
    
    # Ищем ссылки на рестораны
    restaurant_links = re.findall(r'href="(/restaurant/\d+-[^"]+)"', html)
    cafe_links = re.findall(r'href="(/cafe/\d+-[^"]+)"', html)
    
    all_links = set(restaurant_links + cafe_links)
    
    for link in all_links:
        # Извлекаем ID и название из URL
        match = re.search(r'/(?:restaurant|cafe)/(\d+)-(.+)', link)
        if match:
            rest_id = match.group(1)
            rest_name = match.group(2).replace('-', ' ').title()
            
            restaurants.append({
                'id': rest_id,
                'name': rest_name,
                'url': f'https://shym.restoran.kz{link}',
                'type': 'restaurant' if '/restaurant/' in link else 'cafe'
            })
    
    return restaurants

def parse_restaurant_page(url):
    """Парсит страницу отдельного ресторана"""
    print(f"Загрузка деталей: {url}")
    html = fetch_page(url)
    if not html:
        return {}
    
    details = {}
    
    # Название
    name_match = re.search(r'<h1[^>]*>([^<]+)</h1>', html)
    if name_match:
        details['name'] = name_match.group(1).strip()
    
    # Адрес
    address_match = re.search(r'class="address[^"]*"[^>]*>([^<]+)</span>', html)
    if address_match:
        details['address'] = address_match.group(1).strip()
    
    # Телефон
    phone_match = re.search(r'class="phone[^"]*"[^>]*>([^<]+)</a>', html)
    if phone_match:
        details['phone'] = phone_match.group(1).strip()
    
    # Рейтинг
    rating_match = re.search(r'class="rating[^"]*"[^>]*>(\d+\.?\d*)</span>', html)
    if rating_match:
        details['rating'] = float(rating_match.group(1))
    
    # Фото
    photo_match = re.search(r'<img[^>]+src="([^"]+)"[^>]*class="main-photo', html)
    if photo_match:
        details['image_url'] = photo_match.group(1)
    
    # Описание
    desc_match = re.search(r'class="description[^"]*"[^>]*>([^<]+)</div>', html, re.DOTALL)
    if desc_match:
        details['description'] = desc_match.group(1).strip()
    
    time.sleep(0.5)  # Задержка между запросами
    return details

def main():
    print("Парсинг ресторанов с shym.restoran.kz...")
    
    # Категории для парсинга
    categories = [
        ('restaurant', 'Рестораны'),
        ('banquet', 'Банкетные залы'),
        ('pub', 'Пабы, бары'),
        ('cafe', 'Кафе'),
        ('karaoke', 'Караоке'),
        ('summer', 'Летние площадки'),
        ('coffee', 'Кофейни'),
        ('bakery', 'Кулинарии, кондитерские'),
        ('canteen', 'Столовые')
    ]
    
    all_restaurants = []
    
    for category, name in categories:
        print(f"\n{'='*60}")
        print(f"Парсинг категории: {name}")
        print(f"{'='*60}")
        
        url = f'https://shym.restoran.kz/{category}'
        html = fetch_page(url)
        
        if not html:
            print(f"Не удалось загрузить {url}")
            continue
        
        # Извлекаем рестораны
        restaurants = extract_restaurants_simple(html)
        print(f"Найдено ресторанов: {len(restaurants)}")
        
        # Загружаем детали для каждого ресторана (опционально)
        parse_details = input(f"Загрузить детали для {name}? (y/n): ").lower() == 'y'
        
        if parse_details:
            for i, restaurant in enumerate(restaurants, 1):
                print(f"{i}/{len(restaurants)}: {restaurant['name']}")
                details = parse_restaurant_page(restaurant['url'])
                restaurant.update(details)
                
                # Сохраняем промежуточные результаты
                if i % 10 == 0:
                    with open(f'restoran_kz_partial_{category}.json', 'w', encoding='utf-8') as f:
                        json.dump(restaurants[:i], f, ensure_ascii=False, indent=2)
        
        all_restaurants.extend(restaurants)
    
    # Сохраняем все данные
    output_file = 'restoran_kz_shymkent_all.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_restaurants, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*60}")
    print(f"Готово!")
    print(f"Всего ресторанов: {len(all_restaurants)}")
    print(f"Данные сохранены в: {output_file}")
    print(f"{'='*60}")
    
    # Статистика
    by_type = {}
    for r in all_restaurants:
        rtype = r.get('type', 'unknown')
        by_type[rtype] = by_type.get(rtype, 0) + 1
    
    print("\nСтатистика по типам:")
    for rtype, count in by_type.items():
        print(f"  {rtype}: {count}")

if __name__ == "__main__":
    main()
