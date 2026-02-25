"""
Парсер фотографий из 2GIS для наших заведений Шымкента
Без использования API - прямой парсинг HTML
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
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
            }
            req = Request(url, headers=headers)
            with urlopen(req, timeout=30, context=context) as response:
                data = response.read()
                # Проверяем gzip
                if response.info().get('Content-Encoding') == 'gzip':
                    import gzip
                    data = gzip.decompress(data)
                return data.decode('utf-8', errors='ignore')
        except Exception as e:
            print(f"  ⚠️  Ошибка (попытка {attempt + 1}): {str(e)[:100]}")
            if attempt < max_retries - 1:
                time.sleep(2)
    return None

def search_2gis(name, city="shymkent"):
    """Ищет заведение в 2GIS"""
    # URL поиска в 2GIS
    search_query = quote(name)
    search_url = f'https://2gis.kz/shymkent/search/{search_query}'
    
    print(f"  🔍 Поиск: {search_url}")
    html = fetch_page(search_url)
    
    if not html:
        return None
    
    # Ищем JSON с результатами поиска (2GIS вставляет данные в скрипты)
    # Паттерн для поиска ID организаций
    org_ids = re.findall(r'"id":"(\d+)"[^}]*"type":"branch"', html)
    
    if not org_ids:
        # Пробуем другой паттерн
        org_ids = re.findall(r'firmId["\s:]+(\d+)', html)
    
    if not org_ids:
        return None
    
    # Берем первый результат (обычно самый релевантный)
    org_id = org_ids[0]
    org_url = f'https://2gis.kz/shymkent/firm/{org_id}'
    
    return org_id, org_url

def get_2gis_photos(org_id, org_url):
    """Получает фотографии организации из 2GIS"""
    print(f"  📸 Загрузка фото: {org_url}")
    
    html = fetch_page(org_url)
    if not html:
        return []
    
    photos = []
    
    # Ищем фотографии в разных форматах
    patterns = [
        r'"photos":\s*\[(.*?)\]',
        r'"preview":\s*"(https?://[^"]+\.2gis\.[^"]+)"',
        r'src="(https?://[^"]+\.2gis\.[^"]+\.(?:jpg|jpeg|png|webp))',
        r'data-src="(https?://[^"]+\.2gis\.[^"]+\.(?:jpg|jpeg|png|webp))',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                match = match[0]
            
            # Если это массив URL'ов в JSON
            if '{' in match or '[' in match:
                urls = re.findall(r'"(https?://[^"]+\.(?:jpg|jpeg|png|webp)[^"]*)"', match)
                photos.extend(urls)
            else:
                photos.append(match)
    
    # Убираем дубликаты
    unique_photos = []
    seen = set()
    
    for photo in photos:
        # Очищаем URL от параметров
        clean_url = re.sub(r'[?&](?:w|h|width|height)=\d+', '', photo)
        
        # Пропускаем иконки и маленькие картинки
        if any(skip in photo.lower() for skip in ['icon', 'logo', 'marker', '32x32', '64x64', 'pin']):
            continue
        
        if clean_url not in seen:
            seen.add(clean_url)
            # Меняем размер на максимальный
            photo = re.sub(r'/\d+x\d+/', '/orig/', photo)
            unique_photos.append(photo)
    
    return unique_photos[:15]  # Максимум 15 фото

def main():
    print("="*80)
    print(" 📸 ПАРСИНГ ФОТОГРАФИЙ ИЗ 2GIS")
    print("="*80)
    
    # Загружаем наши заведения
    print("\n📂 Загрузка данных...")
    with open('shymkent_with_restaurant_photos.json', 'r', encoding='utf-8') as f:
        our_restaurants = json.load(f)
    
    print(f"✅ Загружено: {len(our_restaurants)} заведений")
    
    results = []
    found_count = 0
    total_photos = 0
    
    print(f"\n🔍 Начинаем поиск в 2GIS...")
    
    for i, restaurant in enumerate(our_restaurants, 1):
        name = restaurant.get('name', '')
        address = restaurant.get('address', '')
        
        print(f"\n[{i}/{len(our_restaurants)}] {name}")
        
        # Ищем в 2GIS
        result = search_2gis(name)
        
        if result:
            org_id, org_url = result
            print(f"  ✅ Найдено: ID {org_id}")
            found_count += 1
            
            # Получаем фотографии
            photos = get_2gis_photos(org_id, org_url)
            
            if photos:
                print(f"  📸 Фото: {len(photos)} шт.")
                total_photos += len(photos)
                
                restaurant['2gis_id'] = org_id
                restaurant['2gis_url'] = org_url
                restaurant['2gis_photos'] = photos
                
                # Если нет основного фото, берем из 2GIS
                if not restaurant.get('img_url') or 'googleusercontent' in restaurant.get('img_url', ''):
                    restaurant['img_url'] = photos[0]
                    print(f"  ⭐ Установлено главное фото")
            else:
                print(f"  ⚠️  Фото не найдены")
                restaurant['2gis_id'] = org_id
                restaurant['2gis_url'] = org_url
                restaurant['2gis_photos'] = []
        else:
            print(f"  ❌ Не найдено в 2GIS")
            restaurant['2gis_id'] = None
            restaurant['2gis_url'] = None
            restaurant['2gis_photos'] = []
        
        results.append(restaurant)
        
        # Сохраняем прогресс каждые 10 заведений
        if i % 10 == 0:
            with open('shymkent_2gis_progress.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"  💾 Сохранен прогресс")
        
        time.sleep(1.5)  # Пауза между запросами
    
    # Финальное сохранение
    output_file = 'shymkent_with_2gis_photos.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Генерируем SQL для обновления
    sql_file = 'UPDATE_photos_from_2gis.sql'
    with open(sql_file, 'w', encoding='utf-8') as f:
        f.write("-- Обновление фотографий из 2GIS\n")
        f.write("-- Сгенерировано автоматически\n\n")
        
        for r in results:
            if r.get('2gis_photos'):
                name = r['name'].replace("'", "''")
                img_url = r['2gis_photos'][0].replace("'", "''")
                
                f.write(f"-- {r['name']}\n")
                f.write(f"UPDATE restaurants SET img_url = '{img_url}' WHERE name = '{name}';\n\n")
    
    print(f"\n{'='*80}")
    print(f"✅ ГОТОВО!")
    print(f"{'='*80}")
    print(f"📊 Обработано: {len(our_restaurants)} заведений")
    print(f"✅ Найдено в 2GIS: {found_count} ({found_count/len(our_restaurants)*100:.1f}%)")
    print(f"📸 Получено фотографий: {total_photos}")
    print(f"📁 JSON: {output_file}")
    print(f"📁 SQL: {sql_file}")
    print(f"{'='*80}")
    
    # Статистика
    with_photos = sum(1 for r in results if r.get('2gis_photos'))
    print(f"\n📈 Статистика:")
    print(f"  С фото из 2GIS: {with_photos}")
    print(f"  Без фото: {len(results) - with_photos}")

if __name__ == "__main__":
    main()
