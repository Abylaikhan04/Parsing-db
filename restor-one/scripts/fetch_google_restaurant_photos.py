#!/usr/bin/env python3
"""
Получение фотографий ресторанов через Google Places API
Добавляет restaurant_image_url к существующим данным
"""

import json
import time
import urllib.request
import urllib.parse
import ssl
from pathlib import Path

# Константы
BASE_DIR = Path(__file__).parent.parent
EXPORTS_DIR = BASE_DIR / "exports"
MERGED_FILE = EXPORTS_DIR / "shymkent_wolt_2gis_merged.json"
OUTPUT_FILE = EXPORTS_DIR / "shymkent_with_restaurant_photos.json"

# ❗ ПОЛУЧИТЬ НА: https://console.cloud.google.com/apis/credentials
GOOGLE_API_KEY = "AIzaSyDJeeJLAgyVV2DEoNa5ublYPunTXjTFa7I"

# Настройки
MAX_PHOTO_WIDTH = 800  # Ширина фото (400, 800, 1600)
DELAY_BETWEEN_REQUESTS = 0.2  # Задержка между запросами (секунды)


def search_place(restaurant_name, address, city):
    """
    Поиск места через Google Places Text Search
    
    Args:
        restaurant_name: Название ресторана
        address: Адрес
        city: Город
        
    Returns:
        dict: Данные места или None
    """
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    
    # Формируем поисковый запрос
    query = f"{restaurant_name} {address} {city}"
    
    params = {
        'query': query,
        'key': GOOGLE_API_KEY,
        'language': 'ru'
    }
    
    try:
        url_with_params = f"{url}?{urllib.parse.urlencode(params)}"
        # Отключаем проверку SSL сертификатов
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        with urllib.request.urlopen(url_with_params, timeout=10, context=ctx) as response:
            data = json.loads(response.read().decode())
        
        if data['status'] == 'OK' and data['results']:
            return data['results'][0]
        elif data['status'] == 'ZERO_RESULTS':
            print(f"   ⚠️  Не найдено: {restaurant_name}")
            return None
        elif data['status'] == 'OVER_QUERY_LIMIT':
            print(f"   ❌ ОШИБКА: Превышен лимит запросов Google API")
            return None
        else:
            print(f"   ⚠️  Ошибка поиска ({data['status']}): {restaurant_name}")
            return None
            
    except Exception as e:
        print(f"   ❌ Ошибка запроса: {e}")
        return None


def get_photo_url(photo_reference):
    """
    Формирование URL фотографии
    
    Args:
        photo_reference: Референс фото из Places API
        
    Returns:
        str: URL фотографии
    """
    return (
        f"https://maps.googleapis.com/maps/api/place/photo"
        f"?maxwidth={MAX_PHOTO_WIDTH}"
        f"&photo_reference={photo_reference}"
        f"&key={GOOGLE_API_KEY}"
    )


def get_restaurant_photo(place_data):
    """
    Извлечение URL фото из данных места
    
    Args:
        place_data: Данные места от Google Places
        
    Returns:
        str: URL первого фото или None
    """
    if not place_data:
        return None
        
    if 'photos' not in place_data or not place_data['photos']:
        return None
    
    # Берём первое фото (обычно главное)
    photo_reference = place_data['photos'][0]['photo_reference']
    return get_photo_url(photo_reference)


def fetch_all_restaurant_photos():
    """Получение фото для всех ресторанов"""
    
    print("🖼️  ПОЛУЧЕНИЕ ФОТОГРАФИЙ РЕСТОРАНОВ ЧЕРЕЗ GOOGLE PLACES API\n")
    
    # Проверка API ключа
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_GOOGLE_API_KEY_HERE":
        print("❌ ОШИБКА: Установите GOOGLE_API_KEY в скрипте!")
        print("   Получить ключ: https://console.cloud.google.com/apis/credentials")
        return
        return
    
    # Загружаем данные
    print(f"📖 Читаю {MERGED_FILE}")
    with open(MERGED_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    print(f"   ✓ Загружено {len(restaurants)} ресторанов\n")
    
    # Счётчики
    total = len(restaurants)
    success = 0
    failed = 0
    
    # Обрабатываем каждый ресторан
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant.get('name', 'Unknown')
        address = restaurant.get('address', '')
        city = 'Shymkent'
        
        print(f"[{i}/{total}] {name}")
        
        # Поиск места
        place_data = search_place(name, address, city)
        time.sleep(DELAY_BETWEEN_REQUESTS)
        
        if place_data:
            # Получаем URL фото
            photo_url = get_restaurant_photo(place_data)
            
            if photo_url:
                restaurant['restaurant_image_url'] = photo_url
                restaurant['google_place_id'] = place_data.get('place_id')
                print(f"   ✅ Фото добавлено")
                success += 1
            else:
                restaurant['restaurant_image_url'] = None
                print(f"   ⚠️  Фото не найдено")
                failed += 1
        else:
            restaurant['restaurant_image_url'] = None
            failed += 1
        
        # Прогресс
        if i % 10 == 0:
            print(f"\n📊 Прогресс: {i}/{total} | Успешно: {success} | Не найдено: {failed}\n")
    
    # Сохраняем результат
    print(f"\n💾 Сохраняю результат в {OUTPUT_FILE}")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    
    # Статистика
    print(f"\n{'='*60}")
    print("✅ ЗАВЕРШЕНО")
    print(f"{'='*60}")
    print(f"Всего ресторанов: {total}")
    print(f"Фото добавлено: {success} ({success/total*100:.1f}%)")
    print(f"Фото не найдено: {failed} ({failed/total*100:.1f}%)")
    print(f"\n📄 Результат: {OUTPUT_FILE.relative_to(BASE_DIR)}")
    print(f"{'='*60}")


if __name__ == "__main__":
    try:
        fetch_all_restaurant_photos()
    except KeyboardInterrupt:
        print("\n\n⚠️  Прервано пользователем")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
