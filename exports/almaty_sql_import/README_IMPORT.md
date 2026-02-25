# 🚀 Готовые SQL файлы для импорта Алматы

## ✅ Что готово:

В папке `exports/almaty_sql_import/` созданы 3 SQL файла:

| Файл | Содержание | Размер | Записей |
|------|------------|--------|---------|
| **01_restaurants_almaty.sql** | Рестораны Алматы | 0.54 MB | 1,631 |
| **02_dishes_almaty.sql** | Блюда Алматы | 1.45 MB | 3,455 |
| **03_restaurant_dishes_almaty.sql** | Связи (интеграция) | 0.37 MB | 3,455 |

---

## 📥 ПОРЯДОК ИМПОРТА

### ⚠️ ШАГ 0: Очистка базы

**ОБЯЗАТЕЛЬНО** выполните сначала:
```sql
-- Выполните в phpMyAdmin скрипт:
RESET_FOR_ALMATY_FIRST.sql
```

Это очистит все таблицы и сбросит AUTO_INCREMENT на 1.

---

### 📥 ШАГ 1: Импорт ресторанов

```
phpMyAdmin → p-353140_restor_one_db → Импорт
→ Выбрать файл: 01_restaurants_almaty.sql
→ Вперёд
```

✅ **Результат:** 1,631 ресторанов с ID от 1 до 1631

**Проверка:**
```sql
SELECT COUNT(*) FROM restaurants WHERE city='Almaty';
-- Ожидаем: 1631

SELECT id, name FROM restaurants LIMIT 5;
-- Ожидаем ID: 1, 2, 3, 4, 5
```

---

### 📥 ШАГ 2: Импорт блюд

```
phpMyAdmin → Импорт
→ Выбрать файл: 02_dishes_almaty.sql
→ Вперёд
```

✅ **Результат:** 3,455 блюд с правильными restaurant_id

**Проверка:**
```sql
SELECT COUNT(*) FROM dishes WHERE city='Almaty';
-- Ожидаем: 3455

SELECT d.id, d.name, d.restaurant_id, r.name as restaurant_name 
FROM dishes d 
JOIN restaurants r ON d.restaurant_id = r.id 
LIMIT 5;
-- Проверяем, что restaurant_id корректны
```

---

### 📥 ШАГ 3: Импорт интеграции

```
phpMyAdmin → Импорт
→ Выбрать файл: 03_restaurant_dishes_almaty.sql
→ Вперёд
```

✅ **Результат:** 3,455 связей между ресторанами и блюдами

**Проверка:**
```sql
SELECT COUNT(*) FROM restaurant_dishes WHERE city='Almaty';
-- Ожидаем: 3455

SELECT 
    r.name as restaurant, 
    d.name as dish
FROM restaurant_dishes rd
JOIN restaurants r ON rd.restaurant_id = r.id
JOIN dishes d ON rd.dish_id = d.id
LIMIT 10;
-- Проверяем связи
```

---

## ✅ Финальная проверка

```sql
-- Проверка по городам
SELECT 
    'restaurants' as table_name, 
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM restaurants 
GROUP BY city

UNION ALL

SELECT 
    'dishes', 
    city, 
    COUNT(*), 
    MIN(id), 
    MAX(id) 
FROM dishes 
GROUP BY city

UNION ALL

SELECT 
    'restaurant_dishes', 
    city, 
    COUNT(*), 
    MIN(id), 
    MAX(id) 
FROM restaurant_dishes 
GROUP BY city;
```

**Ожидаемый результат для Almaty:**
```
restaurants        | Almaty | 1631 | 1    | 1631
dishes             | Almaty | 3455 | 1    | 3455
restaurant_dishes  | Almaty | 3455 | 1    | 3455
```

---

## 📸 Фото ресторанов

В базе поле `img_url` = **пусто** (пустая строка).

**Когда загрузите фото на хостинг**, обновите так:
```sql
UPDATE restaurants 
SET img_url = 'https://ваш-хостинг.com/photos/restaurant_1.jpg' 
WHERE id = 1;
```

Или используйте скрипт `update_photos_almaty_local.sql` как шаблон.

---

## 🔄 Если что-то пошло не так

### Откатить изменения:
```sql
-- Удалить всё по городу Almaty
DELETE FROM restaurant_dishes WHERE city = 'Almaty';
DELETE FROM dishes WHERE city = 'Almaty';
DELETE FROM restaurants WHERE city = 'Almaty';

-- Сбросить AUTO_INCREMENT
ALTER TABLE restaurants AUTO_INCREMENT = 1;
ALTER TABLE dishes AUTO_INCREMENT = 1;
ALTER TABLE restaurant_dishes AUTO_INCREMENT = 1;
```

Затем повторите импорт.

---

## 📊 Что дальше?

### Следующий шаг: Импорт Шымкента

После успешного импорта Алматы:

1. Шымкент нужно импортировать с **явными ID** начиная с 810
2. Используйте модифицированные файлы Шымкента
3. Структура будет:
   - Алмата: ID 1-1631
   - Шымкент: ID 810-1142

**Или** можете импортировать Шымкент с автоинкрементом после Алматы:
   - Алмата: ID 1-1631
   - Шымкент: ID 1632-1964

---

## 🎉 Готово!

База готова к работе. Все связи корректны, можно:
- Загружать фото
- Тестировать приложение
- Добавлять новые рестораны

**Удачи! 🚀**
