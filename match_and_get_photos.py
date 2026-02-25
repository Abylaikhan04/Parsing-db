"""
Скрипт для поиска наших заведений на shym.restoran.kz и получения фотографий
"""
import json
import re
import time
import ssl
from urllib.request import urlopen, Request
from urllib.parse import quote

def fetch_page(url, max_retries=3):
    """Загружает страницу"""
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
            if attempt < max_retries - 1:
                time.sleep(2)
    return None

def normalize_name(name):
    """Нормализует название для поиска"""
    if not name:
        return ""
    # Убираем спецсимволы, лишние пробелы
    name = re.sub(r'[^\w\s]', ' ', name.lower())
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def search_restaurant(name, address=None):
    """Ищет ресторан на shym.restoran.kz"""
    # Пробуем поиск по названию
    search_query = quote(name)
    search_url = f'https://shym.restoran.kz/search?q={search_query}'
    
    html = fetch_page(search_url)
    if not html:
        return None
    
    # Ищем результаты поиска с названиями
    # Ищем блоки с результатами поиска
    result_pattern = r'<div[^>]*class="[^"]*place-card[^"]*"[^>]*>.*?href="(/(restaurant|cafe|coffee|pub|banquet|karaoke|summer|cookery|dining)/\d+-[^"]+)".*?<.*?>(.*?)</.*?>'
    
    matches = re.findall(result_pattern, html, re.DOTALL | re.IGNORECASE)
    
    if not matches:
        # Пробуем простой поиск ссылок
        links = re.findall(r'href="(/(restaurant|cafe|coffee|pub|banquet|karaoke|summer|cookery|dining)/\d+-[^"]+)"', html)
        if not links:
            return None
        
        # Фильтруем - берем только те, где название похоже
        normalized_search = normalize_name(name)
        for link, category in links:
            # Извлекаем название из URL
            url_name = link.split('/')[-1].split('-', 1)[-1] if '-' in link else ''
            url_name = normalize_name(url_name)
            
            # Проверяем совпадение хотя бы части названия
            if normalized_search[:5] in url_name or url_name[:5] in normalized_search:
                return f'https://shym.restoran.kz{link}'
        
        return None
    
    # Если есть результаты с названиями, берем первый
    best_match = matches[0][0]
    return f'https://shym.restoran.kz{best_match}'

def get_restaurant_photos(url):
    """Получает фотографии заведения"""
    html = fetch_page(url)
    if not html:
        return []
    
    # Ищем изображения
    images = re.findall(r'<img[^>]*src="(https://restoran\.kz/[^"]*(?:images|photos|uploads)[^"]+\.(?:jpg|jpeg|png|webp)[^"]*)"', html, re.IGNORECASE)
    
    # Дополнительный поиск в атрибутах data-src
    data_images = re.findall(r'data-src="(https://restoran\.kz/[^"]*(?:images|photos|uploads)[^"]+\.(?:jpg|jpeg|png|webp)[^"]*)"', html, re.IGNORECASE)
    
    all_images = images + data_images
    
    # Убираем дубликаты и маленькие превьюшки
    unique_images = []
    seen = set()
    
    for img in all_images:
        # Пропускаем иконки и маленькие картинки
        if any(skip in img.lower() for skip in ['icon', 'logo', 'avatar', 'thumb', 'small', '50x50', '100x100']):
            continue
        
        # Убираем параметры размера из URL для дедупликации
        clean_url = re.sub(r'[\?&](?:w|h|width|height|size)=\d+', '', img)
        
        if clean_url not in seen:
            seen.add(clean_url)
            unique_images.append(img)
    
    return unique_images[:10]  # Максимум 10 фото

def main():
    print("="*70)
    print(" 📸 ПОИСК ФОТОГРАФИЙ ДЛЯ НАШИХ ЗАВЕДЕНИЙ")
    print("="*70)
    
    # Загружаем наши заведения
    print("\n📂 Загрузка данных...")
    with open('shymkent_with_restaurant_photos.json', 'r', encoding='utf-8') as f:
        our_restaurants = json.load(f)
    
    print(f"✅ Загружено {len(our_restaurants)} заведений")
    
    results = []
    found_count = 0
    photos_count = 0
    
    print(f"\n🔍 Начинаем поиск...")
    
    for i, restaurant in enumerate(our_restaurants, 1):
        name = restaurant.get('name', '')
        address = restaurant.get('address', '')
        
        print(f"\n[{i}/{len(our_restaurants)}] {name}")
        
        # Ищем заведение
        url = search_restaurant(name, address)
        
        if url:
            print(f"  ✅ Найдено: {url}")
            found_count += 1
            
            # Получаем фотографии
            photos = get_restaurant_photos(url)
            
            if photos:
                print(f"  📸 Фото: {len(photos)} шт.")
                photos_count += len(photos)
                
                restaurant['restoran_kz_url'] = url
                restaurant['restoran_kz_photos'] = photos
                
                # Если нет основного фото, берем первое
                if not restaurant.get('img_url') and photos:
                    restaurant['img_url'] = photos[0]
            else:
                print(f"  ⚠️  Фото не найдены")
                restaurant['restoran_kz_url'] = url
                restaurant['restoran_kz_photos'] = []
        else:
            print(f"  ❌ Не найдено на сайте")
            restaurant['restoran_kz_url'] = None
            restaurant['restoran_kz_photos'] = []
        
        results.append(restaurant)
        
        # Сохраняем прогресс каждые 10 заведений
        if i % 10 == 0:
            with open('shymkent_matched_progress.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"  💾 Сохранен прогресс")
        
        time.sleep(1)  # Пауза между запросами
    
    # Финальное сохранение
    output_file = 'shymkent_with_restoran_kz_photos.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*70}")
    print(f"✅ ГОТОВО!")
    print(f"{'='*70}")
    print(f"📊 Обработано заведений: {len(our_restaurants)}")
    print(f"✅ Найдено на restoran.kz: {found_count}")
    print(f"📸 Получено фотографий: {photos_count}")
    print(f"📁 Результат сохранен: {output_file}")
    print(f"{'='*70}")
    
    # Статистика
    with_photos = sum(1 for r in results if r.get('restoran_kz_photos'))
    print(f"\n📈 Статистика:")
    print(f"  С новыми фото: {with_photos}")
    print(f"  Без фото: {len(results) - with_photos}")

if __name__ == "__main__":
    main()
