"""
Скрипт для скачивания фотографий ресторанов с Google Places API
и сохранения их локально на сервере
"""
import json
import os
import time
import re
import ssl
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlparse, parse_qs

# Настройки
INPUT_JSON = "shymkent_with_restaurant_photos.json"
OUTPUT_DIR = "project/httpdocs/images/restaurants"
SQL_OUTPUT = "update_photos_local.sql"

# Создаем директорию для изображений
os.makedirs(OUTPUT_DIR, exist_ok=True)

def sanitize_filename(name):
    """Преобразует название ресторана в безопасное имя файла"""
    # Убираем специальные символы
    name = re.sub(r'[^\w\s-]', '', name)
    # Заменяем пробелы на подчеркивания
    name = re.sub(r'\s+', '_', name)
    # Ограничиваем длину
    return name[:50].lower()

def download_image(url, output_path):
    """Скачивает изображение по URL"""
    try:
        # Отключаем проверку SSL сертификата
        context = ssl._create_unverified_context()
        with urlopen(url, timeout=30, context=context) as response:
            data = response.read()
        
        with open(output_path, 'wb') as f:
            f.write(data)
        
        return True
    except Exception as e:
        print(f"Ошибка загрузки {url}: {e}")
        return False

def main():
    print("Загрузка JSON файла...")
    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    
    print(f"Найдено ресторанов: {len(restaurants)}")
    
    sql_updates = []
    sql_updates.append("-- Обновление фотографий ресторанов на локальные пути")
    sql_updates.append(f"-- Дата: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    sql_updates.append("")
    
    downloaded_count = 0
    skipped_count = 0
    
    for i, restaurant in enumerate(restaurants, 1):
        name = restaurant.get('name', '')
        address = restaurant.get('address', '')
        image_url = restaurant.get('restaurant_image_url', '')
        
        if not image_url or 'googleapis.com' not in image_url:
            print(f"{i}/{len(restaurants)}: Пропуск {name} - нет URL")
            skipped_count += 1
            continue
        
        # Создаем имя файла
        safe_name = sanitize_filename(name)
        filename = f"{safe_name}_{i}.jpg"
        output_path = os.path.join(OUTPUT_DIR, filename)
        
        # Проверяем, не скачан ли уже файл
        if os.path.exists(output_path):
            print(f"{i}/{len(restaurants)}: Уже существует {filename}")
            local_url = f"/images/restaurants/{filename}"
            
            # Создаем SQL запрос
            safe_address = address.replace('%', '%%').replace("'", "''")[:20]
            safe_name = name.replace("'", "''")
            sql_updates.append(
                f"UPDATE `restaurants` SET `img_url` = '{local_url}' "
                f"WHERE `name` = '{safe_name}' AND `address` LIKE '%{safe_address}%';"
            )
            downloaded_count += 1
            continue
        
        # Скачиваем изображение
        print(f"{i}/{len(restaurants)}: Скачивание {name}...")
        if download_image(image_url, output_path):
            downloaded_count += 1
            
            # Локальный путь для базы данных
            local_url = f"/images/restaurants/{filename}"
            
            # Создаем SQL запрос для обновления
            safe_address = address.replace('%', '%%').replace("'", "''")[:20]
            safe_name = name.replace("'", "''")
            sql_updates.append(
                f"UPDATE `restaurants` SET `img_url` = '{local_url}' "
                f"WHERE `name` = '{safe_name}' AND `address` LIKE '%{safe_address}%';"
            )
            
            # Небольшая задержка, чтобы не перегружать API
            time.sleep(0.5)
        else:
            skipped_count += 1
    
    # Сохраняем SQL файл
    print(f"\nСоздание SQL файла...")
    with open(SQL_OUTPUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sql_updates))
    
    print(f"\n{'='*60}")
    print(f"Готово!")
    print(f"Скачано: {downloaded_count}")
    print(f"Пропущено: {skipped_count}")
    print(f"Изображения сохранены в: {OUTPUT_DIR}")
    print(f"SQL файл создан: {SQL_OUTPUT}")
    print(f"{'='*60}")
    
    # Создаем README
    readme_content = f"""# Локальные фотографии ресторанов

## Статистика
- Всего ресторанов: {len(restaurants)}
- Фотографий скачано: {downloaded_count}
- Пропущено: {skipped_count}
- Дата: {time.strftime('%Y-%m-%d %H:%M:%S')}

## Инструкция по использованию

1. **Загрузите изображения на сервер**
   Скопируйте папку `{OUTPUT_DIR}` на ваш сервер в соответствующую директорию.

2. **Выполните SQL скрипт**
   Откройте файл `{SQL_OUTPUT}` и выполните его в вашей базе данных.

3. **Проверьте результат**
   После выполнения SQL скрипта все фотографии будут указывать на локальные файлы.

## Преимущества локального хранения

✅ **Экономия денег** - больше не платите за каждый запрос к Google API
✅ **Быстрая загрузка** - изображения загружаются с вашего сервера
✅ **Независимость** - не зависите от Google API
✅ **Контроль** - можете редактировать/оптимизировать изображения

## Размер изображений
Рекомендуется оптимизировать изображения перед загрузкой на сервер для экономии места и ускорения загрузки.
"""
    
    with open("update_photos_local_README.md", 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("\nREADME файл создан: update_photos_local_README.md")

if __name__ == "__main__":
    main()
