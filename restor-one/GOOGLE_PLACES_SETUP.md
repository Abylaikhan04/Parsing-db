# 🖼️ Настройка Google Places API для фото ресторанов

## 🎯 Цель
Получить фотографии фасадов/интерьеров ресторанов через Google Places API.

---

## 📋 Шаг 1: Получение API ключа

### 1.1 Создать проект в Google Cloud
1. Перейти: https://console.cloud.google.com/
2. Нажать **"Select a project"** → **"New Project"**
3. Название: `Restor-One-Photos`
4. Нажать **"Create"**

### 1.2 Включить Places API
1. В меню слева: **APIs & Services** → **Library**
2. Найти: `Places API`
3. Нажать **"Enable"**

### 1.3 Создать API ключ
1. В меню слева: **APIs & Services** → **Credentials**
2. Нажать **"Create Credentials"** → **"API Key"**
3. Скопировать ключ (формат: `AIzaSy...`)
4. **ВАЖНО:** Нажать **"Edit API key"** и ограничить:
   - **API restrictions:** Places API
   - **Application restrictions:** HTTP referrers (optional)

---

## 💰 Стоимость

### Google Places API Pricing (2026)
- **Text Search:** $32 за 1000 запросов
- **Place Photos:** Бесплатно (если есть photo_reference)

**Для 335 ресторанов Шымкента:**
- Text Search: 335 запросов × $0.032 = **$10.72**

**💡 Экономия:**
- Первые $200 бесплатно (новый аккаунт Google Cloud)
- Хватит на ~6000 ресторанов!

---

## 🚀 Использование

### 2.1 Установить API ключ

**В файле:** `restor-one/scripts/fetch_google_restaurant_photos.py`

```python
# Строка 15
GOOGLE_API_KEY = "AIzaSyDJeeJLAgyVV2DEoNa5ublYPunTXjTFa7I"  # Ваш ключ
```

### 2.2 Запустить скрипт

```bash
cd "restor-one/scripts"
python fetch_google_restaurant_photos.py
```

**Результат:**
```
🖼️  ПОЛУЧЕНИЕ ФОТОГРАФИЙ РЕСТОРАНОВ ЧЕРЕЗ GOOGLE PLACES API

📖 Читаю exports/shymkent_wolt_2gis_merged.json
   ✓ Загружено 335 ресторанов

[1/335] Restaurant Name
   ✅ Фото добавлено

[2/335] Another Restaurant
   ⚠️  Фото не найдено

📊 Прогресс: 10/335 | Успешно: 8 | Не найдено: 2

...

✅ ЗАВЕРШЕНО
Всего ресторанов: 335
Фото добавлено: 320 (95.5%)
Фото не найдено: 15 (4.5%)

📄 Результат: exports/shymkent_with_restaurant_photos.json
```

### 2.3 Результат

**Файл:** `exports/shymkent_with_restaurant_photos.json`

**Добавлено 2 новых поля:**
```json
{
  "name": "Restaurant Name",
  "address": "ул. Тауке-хана, 123",
  "restaurant_image_url": "https://maps.googleapis.com/maps/api/place/photo?maxwidth=800&photo_reference=...",
  "google_place_id": "ChIJXXXXXXXXXXXXXXXXXXXXXX",
  ...
}
```

---

## 🔧 Добавление в генератор SQL

### 3.1 Обновить структуру БД

**SQL для добавления колонки:**
```sql
ALTER TABLE restaurants 
ADD COLUMN restaurant_image_url TEXT AFTER two_gis_id;
```

### 3.2 Обновить generate_shymkent_full_sql_v2.py

**Изменить строку ~156:**
```python
# Старое
sql = f"INSERT INTO restaurants (id, name, address, city, phone, rating, latitude, longitude, two_gis_id, created_at) VALUES "
sql += f"({restaurant_id}, '{name}', '{address}', 'Shymkent', {phone_sql}, {rating_sql}, {lat_sql}, {lon_sql}, {two_gis_sql}, NOW());\n"

# Новое
restaurant_image = restaurant.get('restaurant_image_url', '')
image_sql = f"'{escape_sql(restaurant_image)}'" if restaurant_image else 'NULL'

sql = f"INSERT INTO restaurants (id, name, address, city, phone, rating, latitude, longitude, two_gis_id, restaurant_image_url, created_at) VALUES "
sql += f"({restaurant_id}, '{name}', '{address}', 'Shymkent', {phone_sql}, {rating_sql}, {lat_sql}, {lon_sql}, {two_gis_sql}, {image_sql}, NOW());\n"
```

### 3.3 Изменить MERGED_FILE

**Строка ~19:**
```python
# Использовать файл с фото
MERGED_FILE = EXPORTS_DIR / "shymkent_with_restaurant_photos.json"
```

### 3.4 Регенерировать SQL

```bash
python generate_shymkent_full_sql_v2.py
```

---

## 📊 Альтернативы (если не хочешь платить)

### Вариант 1: 2GIS (бесплатно, но меньше фото)
```python
# В fetch_2gis_shymkent.py добавить:
params = {
    'fields': 'items.photos',  # Запросить фото
    ...
}
```

### Вариант 2: Wolt Scraping (уже есть, но только блюда)
Wolt даёт фото **блюд**, но не **ресторанов**.

### Вариант 3: Вручную (бесплатно, но долго)
Скачать по 1 фото для каждого ресторана с Google Maps вручную.

### Вариант 4: Без фото ресторанов
Оставить только фото блюд (уже есть в `dishes.image_url`).

---

## ⚠️ Важные моменты

### ✅ Что можно:
- Использовать Google Places API с оплатой
- Кэшировать результаты (не делать повторные запросы)
- Использовать фото в коммерческом приложении (если есть attribution)

### ❌ Что нельзя:
- Скачивать фото напрямую и хранить локально (нарушение ToS)
- Использовать без указания "Powered by Google"
- Превышать лимиты запросов без оплаты

### 💡 Рекомендация:
**Хранить только URL фото**, не скачивать файлы:
```python
restaurant_image_url = "https://maps.googleapis.com/maps/api/place/photo?..."
```

При отображении в приложении делать прямой запрос к Google.

---

## 🎨 Использование в приложении

### PHP (backend):
```php
// В API endpoint
$restaurant = [
    'id' => 475,
    'name' => 'Restaurant Name',
    'restaurant_image_url' => 'https://maps.googleapis.com/...',
    // ...
];

echo json_encode($restaurant);
```

### JavaScript (frontend):
```javascript
// Отображение фото ресторана
<img 
  src={restaurant.restaurant_image_url} 
  alt={restaurant.name}
  loading="lazy"
/>
```

### Fallback (если фото нет):
```javascript
const imageUrl = restaurant.restaurant_image_url || '/assets/default-restaurant.jpg';
```

---

## 📞 Поддержка

**Google Cloud Console:** https://console.cloud.google.com/
**Places API Docs:** https://developers.google.com/maps/documentation/places/web-service
**Pricing:** https://developers.google.com/maps/documentation/places/web-service/usage-and-billing

---

## ✅ Чеклист

- [ ] Создать проект Google Cloud
- [ ] Включить Places API
- [ ] Получить API ключ
- [ ] Ограничить ключ (только Places API)
- [ ] Установить ключ в `fetch_google_restaurant_photos.py`
- [ ] Запустить скрипт
- [ ] Добавить колонку `restaurant_image_url` в БД
- [ ] Обновить `generate_shymkent_full_sql_v2.py`
- [ ] Регенерировать SQL файлы
- [ ] Импортировать в БД
- [ ] Проверить в приложении
