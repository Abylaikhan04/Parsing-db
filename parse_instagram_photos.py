"""
Парсер фотографий из Instagram для наших заведений
Без использования API - парсинг через публичные страницы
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
                'Accept-Language': 'en-US,en;q=0.9,ru;q=0.8',
            }
            req = Request(url, headers=headers)
            with urlopen(req, timeout=30, context=context) as response:
                return response.read().decode('utf-8', errors='ignore')
        except Exception as e:
            print(f"  ⚠️  Ошибка (попытка {attempt + 1}): {str(e)[:100]}")
            if attempt < max_retries - 1:
                time.sleep(3)
    return None

def find_instagram_username(name):
    """Пытается найти Instagram аккаунт по названию заведения"""
    # Генерируем возможные варианты username
    base_name = re.sub(r'[^\w\s]', '', name.lower())
    base_name = re.sub(r'\s+', '', base_name)
    
    # Варианты username
    variants = [
        base_name,
        f"{base_name}shymkent",
        f"{base_name}shym",
        f"{base_name}kz",
        f"{base_name}_shymkent",
        f"{base_name}_shym",
        f"{base_name}.shymkent",
        f"{base_name}.kz",
    ]
    
    return variants

def get_instagram_photos(username):
    """Получает фотографии из Instagram профиля"""
    url = f'https://www.instagram.com/{username}/'
    
    print(f"  📸 Проверка: @{username}")
    html = fetch_page(url)
    
    if not html or 'Page Not Found' in html:
        return None
    
    photos = []
    
    # Instagram хранит данные в JSON внутри скриптов
    # Ищем JSON с данными профиля
    json_pattern = r'<script type="application/ld\+json">({.*?})</script>'
    json_matches = re.findall(json_pattern, html, re.DOTALL)
    
    for json_str in json_matches:
        try:
            data = json.loads(json_str)
            # Ищем изображения
            if 'image' in data:
                if isinstance(data['image'], list):
                    photos.extend(data['image'])
                else:
                    photos.append(data['image'])
        except:
            pass
    
    # Дополнительный поиск - изображения в meta тегах
    og_images = re.findall(r'<meta property="og:image" content="([^"]+)"', html)
    photos.extend(og_images)
    
    # Поиск в shared data
    shared_data_match = re.search(r'window\._sharedData = ({.*?});</script>', html, re.DOTALL)
    if shared_data_match:
        try:
            shared_data = json.loads(shared_data_match.group(1))
            
            # Навигация по структуре данных Instagram
            entry_data = shared_data.get('entry_data', {})
            profile_page = entry_data.get('ProfilePage', [{}])[0]
            graphql = profile_page.get('graphql', {})
            user = graphql.get('user', {})
            edge_owner = user.get('edge_owner_to_timeline_media', {})
            edges = edge_owner.get('edges', [])
            
            for edge in edges[:12]:  # Первые 12 постов
                node = edge.get('node', {})
                
                # Основное изображение
                display_url = node.get('display_url')
                if display_url:
                    photos.append(display_url)
                
                # Превью
                thumbnail = node.get('thumbnail_src')
                if thumbnail and thumbnail not in photos:
                    photos.append(thumbnail)
        except:
            pass
    
    # Убираем дубликаты
    unique_photos = []
    seen = set()
    
    for photo in photos:
        if photo not in seen and photo.startswith('http'):
            seen.add(photo)
            unique_photos.append(photo)
    
    if unique_photos:
        return unique_photos[:10]  # Максимум 10 фото
    
    return None

def search_instagram_for_restaurant(name):
    """Ищет Instagram аккаунт ресторана"""
    variants = find_instagram_username(name)
    
    for username in variants:
        photos = get_instagram_photos(username)
        if photos:
            return username, photos
        time.sleep(1)  # Пауза между проверками
    
    return None, []

def main():
    print("="*80)
    print(" 📸 ПАРСИНГ ФОТОГРАФИЙ ИЗ INSTAGRAM")
    print("="*80)
    print("\n⚠️  ВАЖНО: Instagram может блокировать частые запросы!")
    print("    Рекомендуется делать паузы и не парсить все сразу.\n")
    
    # Загружаем наши заведения
    print("📂 Загрузка данных...")
    with open('shymkent_with_restaurant_photos.json', 'r', encoding='utf-8') as f:
        our_restaurants = json.load(f)
    
    print(f"✅ Загружено: {len(our_restaurants)} заведений")
    
    # Спрашиваем, сколько обработать
    try:
        limit = int(input("\nСколько заведений обработать? (0 = все): ") or "0")
        if limit == 0:
            limit = len(our_restaurants)
    except:
        limit = len(our_restaurants)
    
    results = []
    found_count = 0
    total_photos = 0
    
    print(f"\n🔍 Начинаем поиск в Instagram (обработаем {limit} заведений)...")
    
    for i, restaurant in enumerate(our_restaurants[:limit], 1):
        name = restaurant.get('name', '')
        
        print(f"\n[{i}/{limit}] {name}")
        
        # Ищем в Instagram
        username, photos = search_instagram_for_restaurant(name)
        
        if username and photos:
            print(f"  ✅ Найдено: @{username}")
            print(f"  📸 Фото: {len(photos)} шт.")
            found_count += 1
            total_photos += len(photos)
            
            restaurant['instagram_username'] = username
            restaurant['instagram_url'] = f'https://www.instagram.com/{username}/'
            restaurant['instagram_photos'] = photos
            
            # Если нет основного фото, берем из Instagram
            if not restaurant.get('img_url') or 'googleusercontent' in restaurant.get('img_url', ''):
                restaurant['img_url'] = photos[0]
                print(f"  ⭐ Установлено главное фото")
        else:
            print(f"  ❌ Аккаунт не найден")
            restaurant['instagram_username'] = None
            restaurant['instagram_url'] = None
            restaurant['instagram_photos'] = []
        
        results.append(restaurant)
        
        # Сохраняем прогресс каждые 5 заведений
        if i % 5 == 0:
            with open('shymkent_instagram_progress.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"  💾 Сохранен прогресс")
        
        time.sleep(3)  # Пауза между запросами (важно для Instagram!)
    
    # Финальное сохранение
    output_file = 'shymkent_with_instagram_photos.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Генерируем SQL для обновления
    sql_file = 'UPDATE_photos_from_instagram.sql'
    with open(sql_file, 'w', encoding='utf-8') as f:
        f.write("-- Обновление фотографий из Instagram\n")
        f.write("-- Сгенерировано автоматически\n\n")
        
        for r in results:
            if r.get('instagram_photos'):
                name = r['name'].replace("'", "''")
                img_url = r['instagram_photos'][0].replace("'", "''")
                
                f.write(f"-- {r['name']} (@{r['instagram_username']})\n")
                f.write(f"UPDATE restaurants SET img_url = '{img_url}' WHERE name = '{name}';\n\n")
    
    print(f"\n{'='*80}")
    print(f"✅ ГОТОВО!")
    print(f"{'='*80}")
    print(f"📊 Обработано: {limit} заведений")
    print(f"✅ Найдено в Instagram: {found_count} ({found_count/limit*100:.1f}%)")
    print(f"📸 Получено фотографий: {total_photos}")
    print(f"📁 JSON: {output_file}")
    print(f"📁 SQL: {sql_file}")
    print(f"{'='*80}")
    
    # Статистика
    with_photos = sum(1 for r in results if r.get('instagram_photos'))
    print(f"\n📈 Статистика:")
    print(f"  С фото из Instagram: {with_photos}")
    print(f"  Без фото: {len(results) - with_photos}")
    
    print(f"\n💡 Найденные аккаунты:")
    for r in results:
        if r.get('instagram_username'):
            print(f"  @{r['instagram_username']} - {r['name']}")

if __name__ == "__main__":
    main()
