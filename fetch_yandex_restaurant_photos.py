#!/usr/bin/env python3
"""
Получение фотографий ресторанов через Яндекс Карты API
Добавляет restaurant_image_url к существующим данным
"""

import json
import time
import urllib.request
import urllib.parse
import ssl
from pathlib import Path

# Константы
BASE_DIR = Path(__file__).parent
MERGED_FILE = BASE_DIR / "shymkent_wolt_2gis_merged.json"
OUTPUT_FILE = BASE_DIR / "shymkent_with_yandex_photos.json"

# ❗ API ключ Яндекс Карт (Поиск по организациям)
YANDEX_API_KEY = "15692a8e-6103-4f87-be63-7717669e9eb4"

# Настройки
DELAY_BETWEEN_REQUESTS = 0.3  # Задержка между запросами (секунды)


def search_organization(restaurant_name, address, latitude=None, longitude=None):
    """
    Поиск организации через Яндекс Карты API
    
    Args:
        restaurant_name: Название ресторана
        address: Адрес
        latitude: Широта (опционально, для уточнения)
        longitude: Долгота (опционально, для уточнения)
        
    Returns:
        dict: Данные организации или None
    """
    url = "https://search-maps.yandex.ru/v1/"
    
    # Формируем поисковый запрос
    query = f"{restaurant_name}, {address}, Шымкент"
    
    params = {
        'apikey': YANDEX_API_KEY,
        'text': query,
        'lang': 'ru_RU',
        'type': 'biz',  # Тип поиска: бизнес/организация
        'results': 3  # Берём 3 результата для надёжности
    }
    
    # Если есть координаты, добавляем их для уточнения
    if latitude and longitude:
        params['ll'] = f"{longitude},{latitude}"  # Яндекс использует lon,lat
        params['spn'] = "0.01,0.01"  # Область поиска
    
    try:
        url_with_params = f"{url}?{urllib.parse.urlencode(params)}"
        
        # Отключаем проверку SSL сертификатов
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        with urllib.request.urlopen(url_with_params, timeout=10, context=ctx) as response:
            data = json.loads(response.read().decode())
        
        if 'features' in data and data['features']:
            # Возвращаем первую найденную организацию
            return data['features'][0]
        else:
            return None
            
    except Exception as e:
        print(f"   ❌ Ошибка запроса: {e}")
        return None


def get_organization_photo(org_data):
    """
    Извлечение URL фото из данных организации
    
    Args:
        org_data: Данные организации от Яндекс Карт
        
    Returns:
        str: URL фото или None
    """
    if not org_data:
        return None
    
    try:
        properties = org_data.get('properties', {})
        company_meta = properties.get('CompanyMetaData', {})
        
        # Яндекс возвращает URL превью фото
        photo_url = company_meta.get('url_preview')
        
        # Альтернативный путь к фото
        if not photo_url:
            # Иногда фото может быть в других полях
            photo_url = properties.get('url')
        
        return photo_url
        
    except Exception as e:
        print(f"   ⚠️  Ошибка извлечения фото: {e}")
        return None


def get_organization_info(org_data):
    """
    Извлечение дополнительной информации об организации
    
    Args:
        org_data: Данные организации от Яндекс Карт
        
    Returns:
        dict: Дополнительная информация
    """
    if not org_data:
        return {}
    
    try:
        properties = org_data.get('properties', {})
        company_meta = properties.get('CompanyMetaData', {})
        
        info = {
            'yandex_name': properties.get('name'),
            'yandex_description': properties.get('description'),
            'yandex_address': company_meta.get('address'),
            'yandex_phone': company_meta.get('Phones', [{}])[0].get('formatted') if company_meta.get('Phones') else None,
            'yandex_url': company_meta.get('url'),
            'yandex_hours': company_meta.get('Hours', {}).get('text') if company_meta.get('Hours') else None,
        }
        
        return info
        
    except Exception as e:
        print(f"   ⚠️  Ошибка извлечения информации: {e}")
        return {}


def fetch_all_restaurant_photos():
    """Получение фото для всех ресторанов"""
    
    print("🗺️  ПОЛУЧЕНИЕ ФОТОГРАФИЙ РЕСТОРАНОВ ЧЕРЕЗ ЯНДЕКС КАРТЫ API\n")
    
    # Проверка API ключа
    if not YANDEX_API_KEY or YANDEX_API_KEY == "YOUR_YANDEX_API_KEY_HERE":
        print("❌ ОШИБКА: Установите YANDEX_API_KEY в скрипте!")
        print("   Получить ключ: https://developer.tech.yandex.ru/")
        return
    
    # Загружаем данные
    print(f"📖 Читаю {MERGED_FILE.name}")
    with open(MERGED_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    print(f"   ✓ Загружено {len(restaurants)} ресторанов\n")
    
    # Счётчики
    total = len(restaurants)
    success = 0
    failed = 0
    with_info = 0
    
    # Обрабатываем каждый ресторан
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant.get('name', 'Unknown')
        address = restaurant.get('address', '')
        lat = restaurant.get('latitude')
        lon = restaurant.get('longitude')
        
        print(f"[{i}/{total}] {name}")
        
        # Поиск организации
        org_data = search_organization(name, address, lat, lon)
        time.sleep(DELAY_BETWEEN_REQUESTS)
        
        if org_data:
            # Получаем URL фото
            photo_url = get_organization_photo(org_data)
            
            if photo_url:
                restaurant['restaurant_image_url'] = photo_url
                print(f"   ✅ Фото добавлено")
                success += 1
                
                # Добавляем дополнительную информацию
                extra_info = get_organization_info(org_data)
                if extra_info:
                    restaurant.update(extra_info)
                    with_info += 1
            else:
                restaurant['restaurant_image_url'] = None
                print(f"   ⚠️  Фото не найдено")
                failed += 1
        else:
            restaurant['restaurant_image_url'] = None
            print(f"   ⚠️  Организация не найдена")
            failed += 1
        
        # Прогресс
        if i % 10 == 0:
            print(f"\n📊 Прогресс: {i}/{total} | Успешно: {success} | Не найдено: {failed}\n")
    
    # Сохраняем результат
    print(f"\n💾 Сохраняю результат в {OUTPUT_FILE.name}")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(restaurants, f, ensure_ascii=False, indent=2)
    
    # Статистика
    print(f"\n{'='*60}")
    print("✅ ЗАВЕРШЕНО")
    print(f"{'='*60}")
    print(f"Всего ресторанов: {total}")
    print(f"Фото добавлено: {success} ({success/total*100:.1f}%)")
    print(f"С доп. информацией: {with_info} ({with_info/total*100:.1f}%)")
    print(f"Фото не найдено: {failed} ({failed/total*100:.1f}%)")
    print(f"\n📄 Результат: {OUTPUT_FILE.name}")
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
