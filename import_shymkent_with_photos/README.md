# 📦 Импорт ресторанов Шымкента с фотографиями

**Дата генерации:** 2026-01-08 15:21:57

## 📊 Содержимое

- **335 ресторанов** с координатами
- **270 ресторанов с фотографиями** (80.6% покрытие)
- Все данные с Wolt (рейтинги, описания, теги)
- Фотографии через Google Places API

## 🚀 Как импортировать

### 1. Бэкап базы (обязательно!)

```sql
-- В phpMyAdmin: База → Экспорт → Быстрый → SQL
```

### 2. Проверьте, нужно ли сдвинуть ID

**Проверка:**
```sql
SELECT MAX(id) FROM restaurants;
```

Если результат **≥ 475**, откройте файл `01_restaurants_shymkent_with_photos.sql` 
и измените `START_RESTAURANT_ID` на другое значение (например, 500).

### 3. Импортируйте файл

**Через phpMyAdmin:**
1. Откройте базу данных
2. SQL → Обзор → Выберите `01_restaurants_shymkent_with_photos.sql`
3. Выполнить

**Через командную строку:**
```bash
mysql -u username -p database_name < 01_restaurants_shymkent_with_photos.sql
```

### 4. Проверка

```sql
-- Проверка количества
SELECT COUNT(*) FROM restaurants WHERE id >= 475;
-- Должно быть: 335

-- Проверка ресторанов с фотографиями
SELECT COUNT(*) FROM restaurants 
WHERE id >= 475 AND image_url IS NOT NULL;
-- Должно быть: ~270 (80.6%)

-- Примеры ресторанов
SELECT id, name, address, image_url 
FROM restaurants 
WHERE id >= 475 
LIMIT 5;
```

## 📋 Структура таблицы

Файл ожидает следующую структуру таблицы `restaurants`:

```sql
CREATE TABLE `restaurants` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `address` text,
  `latitude` decimal(10,8) DEFAULT NULL,
  `longitude` decimal(11,8) DEFAULT NULL,
  `phone` varchar(50) DEFAULT NULL,
  `rating` decimal(3,2) DEFAULT NULL,
  `rating_count` int DEFAULT NULL,
  `description` text,
  `image_url` text,
  `price_range` int DEFAULT NULL,
  `delivery_time` varchar(50) DEFAULT NULL,
  `source` varchar(50) DEFAULT NULL,
  `wolt_slug` varchar(255) DEFAULT NULL,
  `two_gis_id` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`)
);
```

## 🖼️ Фото ресторанов

- **Источник:** Google Places API
- **Формат:** URL ссылки на Google CDN
- **Размер:** 800px ширина
- **Покрытие:** 270 из 335 (80.6%)
- **Срок действия:** Постоянные ссылки (не истекают)

### Примеры URL фотографий:
```
https://maps.googleapis.com/maps/api/place/photo?maxwidth=800&photo_reference=...&key=...
```

## ⚠️ Важные замечания

1. **Конфликт ID**: Если у вас уже есть рестораны, измените `START_RESTAURANT_ID`
2. **Структура БД**: Убедитесь, что структура таблицы совпадает
3. **image_url**: Поле должно поддерживать длинные URL (TEXT тип)
4. **Encoding**: Импортируйте с кодировкой UTF-8

## 📈 Статистика

- Всего ресторанов: **335**
- С фотографиями: **270 (80.6%)**
- Без фото: **65 (19.4%)**
- Средний рейтинг: **~8.0/10**
- С координатами: **100%**

## 🆘 Помощь

**Ошибка "Duplicate entry"**:
- Измените START_RESTAURANT_ID в SQL файле

**Ошибка "Unknown column 'image_url'"**:
- Добавьте поле в таблицу: `ALTER TABLE restaurants ADD COLUMN image_url TEXT;`

**Ошибка timeout**:
- Импортируйте через командную строку (быстрее)

---

✅ **Готово!** После импорта у вас будет полная база ресторанов Шымкента с фотографиями.
