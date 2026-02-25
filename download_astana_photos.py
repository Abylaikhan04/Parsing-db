#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Скрипт для скачивания фотографий ресторанов Астаны из Google Places API
Использует координаты и название для точного поиска
Сохраняет фото в project/httpdocs/images/restaurants_astana/
"""
import json
import ssl
import urllib.request
import urllib.parse
import os
import re
import time
from datetime import datetime

# API ключ Google Places
API_KEY = "AIzaSyDJeeJLAgyVV2DEoNa5ublYPunTXjTFa7I"

# Папка для сохранения фото
OUTPUT_DIR = "project/httpdocs/images/restaurants_astana"

# ID смещение (Астана начинается с ID 2445 после Алматы 2444)
RESTAURANT_ID_START = 2445

def sanitize_filename(name):
    """Очищает название для использования в имени файла (транслитерация)"""
    translit_map = {
        'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Е': 'E', 'Ё': 'Yo',
        'Ж': 'Zh', 'З': 'Z', 'И': 'I', 'Й': 'Y', 'К': 'K', 'Л': 'L', 'М': 'M',
        'Н': 'N', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'У': 'U',
        'Ф': 'F', 'Х': 'Kh', 'Ц': 'Ts', 'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Shch',
        'Ъ': '', 'Ы': 'Y', 'Ь': '', 'Э': 'E', 'Ю': 'Yu', 'Я': 'Ya',
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
        'Ә': 'A', 'ә': 'a', 'Ғ': 'G', 'ғ': 'g', 'Қ': 'K', 'қ': 'k',
        'Ң': 'N', 'ң': 'n', 'Ө': 'O', 'ө': 'o', 'Ұ': 'U', 'ұ': 'u',
        'Ү': 'U', 'ү': 'u', 'Һ': 'H', 'һ': 'h', 'І': 'I', 'і': 'i'
    }
    
    result = ''
    for char in name:
        result += translit_map.get(char, char)
    
    # Очистка: только буквы, цифры, пробелы
    result = re.sub(r'[^\w\s-]', '', result)
    result = re.sub(r'[-\s]+', '_', result)
    return result.lower()[:50]

def search_place(name, lat, lng, address=""):
    """Ищет место в Google Places по координатам и названию"""
    try:
        # Сначала пробуем текстовый поиск с координатами
        query = urllib.parse.quote(f"{name} {address} Astana")
        url = f"https://maps.googleapis.com/maps/api/place/textsearch/json?query={query}&location={lat},{lng}&radius=500&key={API_KEY}"
        
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(url, context=context, timeout=30) as response:
            data = json.loads(response.read().decode())
            
            # Проверяем статус API
            if data.get('status') == 'REQUEST_DENIED':
                print(f"  ❌ API ключ недействителен: {data.get('error_message', '')}")
                return None
            elif data.get('status') == 'OVER_QUERY_LIMIT':
                print(f"  ❌ Превышен лимит запросов Google API")
                return None
            
            if data.get('status') == 'OK' and data.get('results'):
                return data['results'][0]
            
            # Если не нашли, пробуем расширенный поиск только по названию
            if data.get('status') == 'ZERO_RESULTS':
                query = urllib.parse.quote(f"{name} Astana Kazakhstan")
                url = f"https://maps.googleapis.com/maps/api/place/textsearch/json?query={query}&key={API_KEY}"
                with urllib.request.urlopen(url, context=context, timeout=30) as response:
                    data = json.loads(response.read().decode())
                    if data.get('status') == 'OK' and data.get('results'):
                        return data['results'][0]
                        
    except Exception as e:
        print(f"  Ошибка поиска: {e}")
    
    return None

def get_photo_url(place):
    """Получает URL первой фотографии из информации о месте"""
    if not place or 'photos' not in place:
        return None
    
    photo_reference = place['photos'][0]['photo_reference']
    return f"https://maps.googleapis.com/maps/api/place/photo?maxwidth=800&photo_reference={photo_reference}&key={API_KEY}"

def download_image(url, filepath):
    """Скачивает изображение по URL"""
    try:
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(url, context=context, timeout=30) as response:
            with open(filepath, 'wb') as f:
                f.write(response.read())
        return True
    except Exception as e:
        print(f"  Ошибка скачивания: {e}")
        return False

def main():
    print("="*70)
    print(" СКАЧИВАНИЕ ФОТОГРАФИЙ РЕСТОРАНОВ АСТАНЫ")
    print("="*70)
    
    # Создаем папку для фото
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Загружаем данные
    print("\nЗагрузка JSON файла...")
    with open('astana_wolt_restaurants_CORRECT.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Найдено ресторанов: {len(restaurants)}")
    
    # Статистика
    downloaded = 0
    skipped = 0
    failed = 0
    
    start_time = time.time()
    
    # Обрабатываем каждый ресторан
    for idx, restaurant in enumerate(restaurants, start=1):
        restaurant_id = RESTAURANT_ID_START + idx - 1
        name = restaurant.get('name', 'Unknown')
        lat = restaurant.get('latitude', 0)
        lng = restaurant.get('longitude', 0)
        address = restaurant.get('address', '')
        
        # Формируем имя файла
        safe_name = sanitize_filename(name)
        if not safe_name:
            safe_name = f'restaurant_{restaurant_id}'
        
        filename = f"{safe_name}_{restaurant_id}.jpg"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        # Пропускаем если уже скачано
        if os.path.exists(filepath):
            print(f"[{idx}/{len(restaurants)}] SKIP {name} - уже существует")
            skipped += 1
            continue
        
        print(f"[{idx}/{len(restaurants)}] SEARCH {name}")
        
        # Ищем место в Google
        place = search_place(name, lat, lng, address)
        
        if not place:
            print(f"  ERROR Не найдено в Google Places")
            failed += 1
            time.sleep(0.5)
            continue
        
        # Получаем URL фото
        photo_url = get_photo_url(place)
        
        if not photo_url:
            print(f"  WARN Нет фотографий")
            failed += 1
            time.sleep(0.5)
            continue
        
        # Скачиваем фото
        if download_image(photo_url, filepath):
            print(f"  OK Сохранено: {filename}")
            downloaded += 1
        else:
            print(f"  ERROR Ошибка скачивания")
            failed += 1
        
        # Задержка между запросами
        time.sleep(0.3)
        
        # Промежуточная статистика каждые 50 ресторанов
        if idx % 50 == 0:
            elapsed = time.time() - start_time
            avg_time = elapsed / idx
            remaining = (len(restaurants) - idx) * avg_time
            
            print(f"\nПрогресс: {idx}/{len(restaurants)} ({idx/len(restaurants)*100:.1f}%)")
            print(f"   Скачано: {downloaded}")
            print(f"   Пропущено: {skipped}")
            print(f"   Ошибок: {failed}")
            print(f"   Осталось: ~{remaining/60:.1f} минут\n")
    
    # Финальная статистика
    total_time = time.time() - start_time
    
    print("\n" + "="*70)
    print(" ГОТОВО!")
    print("="*70)
    print(f"Статистика:")
    print(f"   Всего ресторанов: {len(restaurants)}")
    print(f"   Скачано: {downloaded}")
    print(f"   Пропущено: {skipped} (уже существуют)")
    print(f"   Ошибок: {failed}")
    print(f"   Время: {total_time/60:.1f} минут")
    print(f"\nФото сохранены в: {OUTPUT_DIR}")
    print("="*70)

if __name__ == '__main__':
    main()
