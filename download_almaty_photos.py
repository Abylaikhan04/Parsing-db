"""
Скрипт для скачивания фотографий ресторанов Алматы из Google Places API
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
OUTPUT_DIR = "project/httpdocs/images/restaurants_almaty"

def sanitize_filename(name):
    """Очищает название для использования в имени файла"""
    name = name.lower()
    name = re.sub(r'[^\w\s-]', '', name)
    name = re.sub(r'[-\s]+', '_', name)
    return name[:50]

def search_place(name, lat, lng):
    """Ищет место в Google Places по координатам и названию"""
    try:
        # Поиск по координатам и названию
        query = urllib.parse.quote(name)
        url = f"https://maps.googleapis.com/maps/api/place/nearbysearch/json?location={lat},{lng}&radius=100&keyword={query}&key={API_KEY}"
        
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(url, context=context, timeout=30) as response:
            data = json.loads(response.read().decode())
            
            if data.get('status') == 'OK' and data.get('results'):
                return data['results'][0]  # Первый результат
    except Exception as e:
        print(f"  Ошибка поиска: {e}")
    
    return None

def get_photo_url(place):
    """Получает URL фотографии из информации о месте"""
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
    print(" 📸 СКАЧИВАНИЕ ФОТОГРАФИЙ РЕСТОРАНОВ АЛМАТЫ")
    print("="*70)
    
    # Создаем папку для фото
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Загружаем данные
    print("\n📂 Загрузка JSON файла...")
    with open('almaty_wolt_restaurants.json', 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Найдено ресторанов: {len(restaurants)}")
    
    # Статистика
    downloaded = 0
    skipped = 0
    errors = 0
    
    # SQL файл
    sql_lines = []
    sql_lines.append("-- Обновление фотографий ресторанов Алматы на локальные пути\n")
    sql_lines.append(f"-- Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    
    start_time = time.time()
    
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant.get('name', '')
        lat = restaurant.get('latitude')
        lng = restaurant.get('longitude')
        address = restaurant.get('address', '')
        
        print(f"\n[{i}/{len(restaurants)}] {name}")
        
        if not lat or not lng:
            print(f"  ⚠️  Нет координат")
            skipped += 1
            continue
        
        # Ищем место в Google
        place = search_place(name, lat, lng)
        
        if not place:
            print(f"  ❌ Не найдено в Google")
            skipped += 1
            continue
        
        # Получаем URL фото
        photo_url = get_photo_url(place)
        
        if not photo_url:
            print(f"  ⚠️  Нет фото")
            skipped += 1
            continue
        
        # Скачиваем фото
        filename = f"{sanitize_filename(name)}_{i}.jpg"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        # Проверяем, не скачан ли уже файл
        if os.path.exists(filepath):
            print(f"  ⏭️  Уже скачан: {filename}")
            downloaded += 1
            
            # Добавляем в SQL
            local_path = f"/images/restaurants_almaty/{filename}"
            name_escaped = name.replace("'", "''")
            address_escaped = address[:20].replace("'", "''") if address else ""
            
            sql_lines.append(f"-- {name}\n")
            if address_escaped:
                sql_lines.append(f"UPDATE `restaurants` SET `img_url` = '{local_path}' WHERE `name` = '{name_escaped}' AND `address` LIKE '%{address_escaped}%';\n\n")
            else:
                sql_lines.append(f"UPDATE `restaurants` SET `img_url` = '{local_path}' WHERE `name` = '{name_escaped}';\n\n")
            continue
        
        if download_image(photo_url, filepath):
            print(f"  ✅ Скачано: {filename}")
            downloaded += 1
            
            # Добавляем в SQL
            local_path = f"/images/restaurants_almaty/{filename}"
            name_escaped = name.replace("'", "''")
            address_escaped = address[:20].replace("'", "''") if address else ""
            
            sql_lines.append(f"-- {name}\n")
            if address_escaped:
                sql_lines.append(f"UPDATE `restaurants` SET `img_url` = '{local_path}' WHERE `name` = '{name_escaped}' AND `address` LIKE '%{address_escaped}%';\n\n")
            else:
                sql_lines.append(f"UPDATE `restaurants` SET `img_url` = '{local_path}' WHERE `name` = '{name_escaped}';\n\n")
        else:
            print(f"  ❌ Ошибка скачивания")
            errors += 1
        
        # Сохраняем прогресс каждые 50 ресторанов
        if i % 50 == 0:
            with open('update_photos_almaty_local.sql', 'w', encoding='utf-8') as f:
                f.writelines(sql_lines)
            
            elapsed = time.time() - start_time
            avg_time = elapsed / i
            remaining = (len(restaurants) - i) * avg_time
            
            print(f"\n  💾 Прогресс сохранен")
            print(f"  ⏱️  Осталось примерно: {int(remaining/60)} минут")
        
        time.sleep(0.5)  # Пауза между запросами
    
    # Сохраняем финальный SQL
    with open('update_photos_almaty_local.sql', 'w', encoding='utf-8') as f:
        f.writelines(sql_lines)
    
    # Также создаем README
    with open('README_ALMATY_PHOTOS.txt', 'w', encoding='utf-8') as f:
        f.write("ИНСТРУКЦИЯ ПО УСТАНОВКЕ ФОТОГРАФИЙ АЛМАТЫ\n")
        f.write("="*50 + "\n\n")
        f.write(f"Скачано фотографий: {downloaded}\n")
        f.write(f"Пропущено: {skipped}\n")
        f.write(f"Ошибок: {errors}\n\n")
        f.write("ШАГ 1: Загрузите папку на сервер\n")
        f.write(f"  Папка: {OUTPUT_DIR}\n")
        f.write(f"  Путь на сервере: /images/restaurants_almaty/\n\n")
        f.write("ШАГ 2: Выполните SQL в phpMyAdmin\n")
        f.write(f"  Файл: update_photos_almaty_local.sql\n\n")
        f.write("ГОТОВО!\n")
    
    elapsed_time = time.time() - start_time
    
    print(f"\n{'='*70}")
    print(f"✅ ЗАВЕРШЕНО!")
    print(f"{'='*70}")
    print(f"📊 Обработано: {len(restaurants)} ресторанов")
    print(f"✅ Скачано: {downloaded} фото")
    print(f"⏭️  Пропущено: {skipped}")
    print(f"❌ Ошибок: {errors}")
    print(f"⏱️  Время: {int(elapsed_time/60)} минут {int(elapsed_time%60)} секунд")
    print(f"\n📁 Фото сохранены в: {OUTPUT_DIR}")
    print(f"📁 SQL скрипт: update_photos_almaty_local.sql")
    print(f"📁 Инструкция: README_ALMATY_PHOTOS.txt")
    print(f"{'='*70}")

if __name__ == "__main__":
    main()
