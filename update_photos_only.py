#!/usr/bin/env python3
"""
Генерация SQL для обновления фотографий существующих ресторанов
Только UPDATE запросы для поля img_url
"""

import json
from pathlib import Path
from datetime import datetime

# Пути
INPUT_FILE = Path("shymkent_with_restaurant_photos.json")
OUTPUT_DIR = Path("update_photos_shymkent")

def escape_sql(text):
    """Экранирование строк для SQL"""
    if text is None or text == 'None' or text == '':
        return None
    return str(text).replace("'", "\\'").replace('"', '\\"')

def create_output_dir():
    """Создание директории для выходных файлов"""
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"📁 Создана директория: {OUTPUT_DIR}")

def load_restaurants():
    """Загрузка данных из JSON"""
    print(f"📖 Читаю {INPUT_FILE}")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    print(f"   ✓ Загружено {len(restaurants)} ресторанов\n")
    return restaurants

def generate_update_photos_sql(restaurants):
    """Генерация SQL для обновления фотографий"""
    print("📝 Генерирую UPDATE запросы для фотографий...")
    
    sql_lines = [
        "-- Обновление фотографий ресторанов Шымкента",
        f"-- Дата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"-- Всего ресторанов: {len(restaurants)}",
        "",
    ]
    
    with_photo = 0
    without_photo = 0
    
    for rest in restaurants:
        name = escape_sql(rest.get('name'))
        address = escape_sql(rest.get('address'))
        photo_url = rest.get('restaurant_image_url')
        
        if photo_url:
            photo_url_escaped = escape_sql(photo_url)
            # UPDATE по названию и адресу для точности
            sql_lines.append(
                f"UPDATE `restaurants` SET `img_url` = '{photo_url_escaped}' "
                f"WHERE `name` = '{name}' AND `address` LIKE '%{address[:20]}%';"
            )
            with_photo += 1
        else:
            without_photo += 1
    
    output_file = OUTPUT_DIR / "update_photos_shymkent.sql"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("\n".join(sql_lines))
    
    print(f"   ✅ Создан: {output_file}")
    print(f"   📊 С фото: {with_photo} | Без фото: {without_photo}\n")
    return with_photo, without_photo

def create_readme(with_photo, without_photo):
    """Создание README с инструкциями"""
    print("📝 Создаю README...")
    
    readme_content = f"""# 📸 Обновление фотографий ресторанов Шымкента

**Дата генерации:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📊 Содержимое

- **{with_photo} UPDATE запросов** для добавления фотографий
- Обновляет только поле `img_url`
- Не изменяет остальные данные ресторанов
- Покрытие: {with_photo}/{with_photo + without_photo} ({with_photo/(with_photo + without_photo)*100:.1f}%)

## 🚀 Как импортировать

### 1. Бэкап базы (обязательно!)

```sql
-- В phpMyAdmin: База → Экспорт → Быстрый → SQL
```

### 2. Проверьте структуру

```sql
-- Убедитесь, что поле img_url существует
SHOW COLUMNS FROM restaurants LIKE 'img_url';
```

Если поля нет:
```sql
ALTER TABLE restaurants ADD COLUMN img_url VARCHAR(500) DEFAULT NULL;
```

### 3. Импортируйте файл

**Через phpMyAdmin:**
1. Откройте базу данных
2. SQL → Обзор → Выберите `update_photos_shymkent.sql`
3. Выполнить

**Через командную строку:**
```bash
mysql -u username -p database_name < update_photos_shymkent.sql
```

### 4. Проверка

```sql
-- Сколько ресторанов получили фото
SELECT COUNT(*) FROM restaurants 
WHERE img_url IS NOT NULL AND city = 'Shymkent';
-- Должно быть: ~{with_photo}

-- Примеры обновлённых ресторанов
SELECT id, name, img_url 
FROM restaurants 
WHERE city = 'Shymkent' AND img_url IS NOT NULL
LIMIT 5;
```

## 🖼️ О фотографиях

- **Источник:** Google Places API
- **Формат:** Постоянные URL на Google CDN
- **Размер:** 800px ширина
- **Качество:** Официальные фото от Google Maps

## ⚠️ Важно

1. **Безопасно**: Скрипт только обновляет `img_url`, остальные данные не трогает
2. **Идемпотентность**: Можно запускать несколько раз
3. **Поиск по названию**: UPDATE использует название + часть адреса для точности

## 📈 Статистика

- Ресторанов с фото: **{with_photo}**
- Ресторанов без фото: **{without_photo}**
- Покрытие: **{with_photo/(with_photo + without_photo)*100:.1f}%**

---

✅ **Готово!** После импорта фотографии появятся у {with_photo} ресторанов Шымкента.
"""
    
    readme_file = OUTPUT_DIR / "README.md"
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"   ✅ Создан: {readme_file}\n")

def main():
    """Основная функция"""
    print("🔄 ГЕНЕРАЦИЯ UPDATE ЗАПРОСОВ ДЛЯ ФОТОГРАФИЙ\n")
    
    # Создание директории
    create_output_dir()
    
    # Загрузка данных
    restaurants = load_restaurants()
    
    # Генерация SQL
    with_photo, without_photo = generate_update_photos_sql(restaurants)
    
    # Создание README
    create_readme(with_photo, without_photo)
    
    # Итоги
    print("="*60)
    print("✅ ЗАВЕРШЕНО!")
    print("="*60)
    print(f"UPDATE запросов: {with_photo}")
    print(f"Без фото: {without_photo}")
    print(f"Покрытие: {with_photo/(with_photo + without_photo)*100:.1f}%")
    print(f"\n📂 Файлы в: {OUTPUT_DIR}/")
    print("="*60)
    print("\n📖 Читайте README.md для инструкций по импорту")

if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as e:
        print(f"❌ Файл не найден: {e}")
        print(f"   Убедитесь, что {INPUT_FILE} существует")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
