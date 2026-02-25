#!/usr/bin/env python3
"""
Получение фотографий ресторанов через координаты
1. Сначала пробуем 2GIS API (более точные фото для Казахстана)
2. Если не находим - Google Places Nearby Search по координатам
"""

import json
import time
import urllib.request
import urllib.parse
import ssl
from pathlib import Path

# =============================================================================
# НАСТРОЙКИ
# =============================================================================

# API ключи
GOOGLE_API_KEY = "AIzaSyDJeeJLAgyVV2DEoNa5ublYPunTXjTFa7I"
TWOGIS_API_KEY = "rujrdp3400"  # Бесплатный ключ для тестирования

# Параметры поиска
SEARCH_RADIUS = 50  # метров (радиус поиска вокруг координат)
MAX_PHOTO_WIDTH = 800
DELAY_BETWEEN_REQUESTS = 0.3  # секунды

# Пути
SCRIPT_DIR = Path(__file__).parent
EXPORTS_DIR = SCRIPT_DIR.parent / "exports"
INPUT_FILE = EXPORTS_DIR / "shymkent_wolt_2gis_merged.json"
OUTPUT_FILE = EXPORTS_DIR / "shymkent_with_restaurant_photos.json"

# Отключаем проверку SSL сертификатов (для Windows)
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# =============================================================================
# 2GIS API
# =============================================================================

def search_2gis_by_coordinates(lat, lon, name):
    """
    Поиск организации в 2GIS по координатам
    Возвращает URL фото или None
    """
    try:
        # API 2GIS для поиска по координатам
        url = "https://catalog.api.2gis.com/3.0/items"
        params = {
            'key': TWOGIS_API_KEY,
            'lat': lat,
            'lon': lon,
            'radius': SEARCH_RADIUS,
            'q': name,
            'type': 'branch',
            'fields': 'items.photos'
        }
        
        url_with_params = f"{url}?{urllib.parse.urlencode(params)}"
        
        with urllib.request.urlopen(url_with_params, timeout=10, context=ssl_context) as response:
            data = json.loads(response.read().decode('utf-8'))
        
        # Проверяем результаты
        if data.get('meta', {}).get('code') == 200 and data.get('result', {}).get('items'):
            items = data['result']['items']
            
            # Ищем организацию с фото
            for item in items:
                if 'photos' in item and len(item['photos']) > 0:
                    # Берем первое фото
                    photo = item['photos'][0]
                    # 2GIS возвращает URL в формате: https://img.2gis.com/...
                    if 'preview_url' in photo:
                        return photo['preview_url']
                    elif 'url' in photo:
                        return photo['url']
        
        return None
        
    except Exception as e:
        print(f"      ⚠️  Ошибка 2GIS: {str(e)[:50]}")
        return None

# =============================================================================
# GOOGLE PLACES API (Nearby Search)
# =============================================================================

def search_google_by_coordinates(lat, lon, name):
    """
    Поиск места в Google Places по координатам (Nearby Search)
    Возвращает URL фото или None
    """
    try:
        # Nearby Search API - более точный поиск по координатам
        url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        params = {
            'location': f"{lat},{lon}",
            'radius': SEARCH_RADIUS,
            'keyword': name,
            'key': GOOGLE_API_KEY
        }
        
        url_with_params = f"{url}?{urllib.parse.urlencode(params)}"
        
        with urllib.request.urlopen(url_with_params, timeout=10, context=ssl_context) as response:
            data = json.loads(response.read().decode('utf-8'))
        
        # Проверяем результаты
        if data.get('status') == 'OK' and len(data.get('results', [])) > 0:
            # Берем первый результат (ближайший)
            place = data['results'][0]
            
            if 'photos' in place and len(place['photos']) > 0:
                photo_reference = place['photos'][0]['photo_reference']
                
                # Генерируем URL для получения фото
                photo_url = (
                    f"https://maps.googleapis.com/maps/api/place/photo?"
                    f"maxwidth={MAX_PHOTO_WIDTH}&"
                    f"photo_reference={photo_reference}&"
                    f"key={GOOGLE_API_KEY}"
                )
                return photo_url
        
        return None
        
    except Exception as e:
        print(f"      ⚠️  Ошибка Google: {str(e)[:50]}")
        return None

# =============================================================================
# ОСНОВНАЯ ЛОГИКА
# =============================================================================

def get_restaurant_photo(restaurant, idx, total):
    """
    Получает фото ресторана:
    1. Сначала пробует 2GIS
    2. Если не находит - Google Places
    """
    name = restaurant.get('name', 'Unknown')
    lat = restaurant.get('latitude')
    lon = restaurant.get('longitude')
    
    # Проверяем наличие координат
    if not lat or not lon:
        print(f"[{idx+1}/{total}] {name}")
        print(f"   ⚠️  Нет координат")
        return None
    
    print(f"[{idx+1}/{total}] {name}")
    print(f"   📍 {lat}, {lon}")
    
    # Шаг 1: Пробуем 2GIS
    print(f"   🔍 2GIS...", end=" ")
    photo_url = search_2gis_by_coordinates(lat, lon, name)
    
    if photo_url:
        print(f"✅ Найдено в 2GIS")
        return photo_url
    
    print(f"❌")
    
    # Небольшая задержка перед Google
    time.sleep(0.2)
    
    # Шаг 2: Пробуем Google Places
    print(f"   🔍 Google...", end=" ")
    photo_url = search_google_by_coordinates(lat, lon, name)
    
    if photo_url:
        print(f"✅ Найдено в Google")
        return photo_url
    
    print(f"❌")
    return None

def main():
    print("🖼️  ПОЛУЧЕНИЕ ФОТОГРАФИЙ РЕСТОРАНОВ ПО КООРДИНАТАМ")
    print("=" * 60)
    print(f"Стратегия: 1) 2GIS → 2) Google Places (Nearby Search)")
    print(f"Радиус поиска: {SEARCH_RADIUS}м")
    print("=" * 60)
    print()
    
    # Читаем входной файл
    print(f"📖 Читаю {INPUT_FILE}")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    print(f"   ✓ Загружено {len(restaurants)} ресторанов")
    print()
    
    # Статистика
    stats = {
        'total': len(restaurants),
        'from_2gis': 0,
        'from_google': 0,
        'not_found': 0,
        'no_coords': 0
    }
    
    # Обрабатываем каждый ресторан
    for idx, restaurant in enumerate(restaurants):
        # Проверяем координаты
        if not restaurant.get('latitude') or not restaurant.get('longitude'):
            stats['no_coords'] += 1
            restaurant['restaurant_image_url'] = None
            restaurant['photo_source'] = 'no_coords'
            continue
        
        # Получаем фото
        photo_url = get_restaurant_photo(restaurant, idx, len(restaurants))
        
        if photo_url:
            restaurant['restaurant_image_url'] = photo_url
            
            # Определяем источник
            if '2gis.com' in photo_url or 'img.2gis' in photo_url:
                restaurant['photo_source'] = '2gis'
                stats['from_2gis'] += 1
            else:
                restaurant['photo_source'] = 'google'
                stats['from_google'] += 1
        else:
            restaurant['restaurant_image_url'] = None
            restaurant['photo_source'] = 'not_found'
            stats['not_found'] += 1
        
        # Прогресс каждые 10 ресторанов
        if (idx + 1) % 10 == 0:
            print()
            print(f"📊 Прогресс: {idx+1}/{stats['total']}")
            print(f"   2GIS: {stats['from_2gis']} | Google: {stats['from_google']} | Не найдено: {stats['not_found']}")
            print()
        
        # Задержка между запросами
        time.sleep(DELAY_BETWEEN_REQUESTS)
    
    # Сохраняем результат
    print()
    print(f"💾 Сохраняю результат в {OUTPUT_FILE}")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    
    # Итоговая статистика
    print()
    print("=" * 60)
    print("✅ ЗАВЕРШЕНО")
    print("=" * 60)
    print(f"Всего ресторанов: {stats['total']}")
    print(f"Фото из 2GIS: {stats['from_2gis']} ({stats['from_2gis']/stats['total']*100:.1f}%)")
    print(f"Фото из Google: {stats['from_google']} ({stats['from_google']/stats['total']*100:.1f}%)")
    print(f"Фото не найдено: {stats['not_found']} ({stats['not_found']/stats['total']*100:.1f}%)")
    if stats['no_coords'] > 0:
        print(f"Нет координат: {stats['no_coords']}")
    print()
    total_found = stats['from_2gis'] + stats['from_google']
    print(f"Всего найдено: {total_found} ({total_found/stats['total']*100:.1f}%)")
    print()
    print(f"📄 Результат: {OUTPUT_FILE.relative_to(OUTPUT_FILE.parent.parent)}")
    print("=" * 60)

if __name__ == '__main__':
    main()
