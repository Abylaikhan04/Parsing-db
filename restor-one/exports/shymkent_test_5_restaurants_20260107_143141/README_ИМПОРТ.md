# ✅ Готово к импорту: 5 тестовых ресторанов Шымкента

## 📅 Дата генерации: 7 января 2026, 14:31

---

## 📊 Статистика

- **Ресторанов**: 5 (ID 475-479)
- **Блюд**: 654 (ID 14643-15296)
- **Позиций меню**: 723
- **Город**: Shymkent (новый столбец `city`)

---

## 🏪 Список ресторанов

| ID  | Название                 | Блюд | Координаты           |
|-----|--------------------------|------|----------------------|
| 475 | Coffee BOOM Желтоксан    | 254  | 42.324754, 69.596866 |
| 476 | КофеМолка Иляева         | 178  | 42.320821, 69.599822 |
| 477 | Salt                     | 44   | 42.338384, 69.600734 |
| 478 | Shinaki Sushi Иляева     | 159  | 42.323042, 69.588849 |
| 479 | Qurt&Qurtka              | 88   | 42.314497, 69.600094 |

---

## 🗂️ Файлы для импорта

### Расположение
```
restor-one/exports/shymkent_test_5_restaurants_20260107_143141/
```

### Список файлов
1. **01_restaurants_test.sql** (1.4 KB)
   - 5 ресторанов с `city='Shymkent'`
   
2. **02_dishes_test.sql** (204.1 KB)
   - 654 уникальных блюда с `city='Shymkent'`
   
3. **03_restaurant_dishes_test.sql** (73.5 KB)
   - 723 связи с `city='Shymkent'`

---

## 🔧 Порядок импорта в phpMyAdmin

### Шаг 1: Открыть phpMyAdmin
```
https://ваш-домен.kz/phpmyadmin
База: p-353140_restor_one_db
```

### Шаг 2: Импортировать рестораны
1. Вкладка **SQL**
2. Скопировать содержимое `01_restaurants_test.sql`
3. Нажать **Выполнить**
4. ✅ Должно быть: "5 строк вставлено"

### Шаг 3: Импортировать блюда
1. Вкладка **SQL**
2. Скопировать содержимое `02_dishes_test.sql`
3. Нажать **Выполнить**
4. ✅ Должно быть: "654 строк вставлено"

### Шаг 4: Импортировать связи
1. Вкладка **SQL**
2. Скопировать содержимое `03_restaurant_dishes_test.sql`
3. Нажать **Выполнить**
4. ✅ Должно быть: "723 строк вставлено"

---

## ✔️ Валидация после импорта

### 1. Проверить рестораны
```sql
SELECT id, name, city, rating, latitude, longitude 
FROM restaurants 
WHERE city = 'Shymkent' 
ORDER BY id;
```
**Ожидается**: 5 строк (ID 475-479)

---

### 2. Проверить блюда
```sql
SELECT id, name, city, price 
FROM dishes 
WHERE city = 'Shymkent' 
ORDER BY id 
LIMIT 10;
```
**Ожидается**: 10 первых блюд (ID 14643-14652)

---

### 3. Проверить связи
```sql
SELECT city, COUNT(*) as count 
FROM restaurant_dishes 
GROUP BY city;
```
**Ожидается**: 
- Almaty: ~1200+ связей (старые данные)
- Shymkent: 723 связи (новые)

---

### 4. Проверить меню каждого ресторана
```sql
SELECT 
    r.id,
    r.name,
    r.city,
    COUNT(rd.dish_id) as dishes_count
FROM restaurants r
LEFT JOIN restaurant_dishes rd ON r.id = rd.restaurant_id
WHERE r.city = 'Shymkent'
GROUP BY r.id
ORDER BY r.id;
```

**Ожидается**:
```
475 | Coffee BOOM Желтоксан  | Shymkent | 254
476 | КофеМолка Иляева       | Shymkent | 178
477 | Salt                   | Shymkent | 44
478 | Shinaki Sushi Иляева   | Shymkent | 159
479 | Qurt&Qurtka            | Shymkent | 88
```

---

### 5. Проверить данные одного ресторана
```sql
SELECT 
    r.name as restaurant,
    d.name as dish,
    d.price,
    d.description
FROM restaurants r
JOIN restaurant_dishes rd ON r.id = rd.restaurant_id
JOIN dishes d ON d.id = rd.dish_id
WHERE r.id = 475
LIMIT 10;
```

---

## 🎯 Что проверяем

### ✅ Столбец `city` добавлен везде
- `restaurants.city = 'Shymkent'`
- `dishes.city = 'Shymkent'`
- `restaurant_dishes.city = 'Shymkent'`

### ✅ ID не конфликтуют с Алматы
- Рестораны: 475-479 (после Алматы 1-41)
- Блюда: 14643+ (после Алматы 1-400+)

### ✅ Координаты корректны
- Широта: 42.xx (Шымкент)
- Долгота: 69.xx (Шымкент)

### ✅ Цены присутствуют
- Все блюда имеют поле `price`
- Цены в тенге (например, 2960 = 2960 тг)

### ✅ Изображения есть
- Все блюда имеют `image_url` из Wolt CDN

---

## 🚨 Возможные ошибки

### Ошибка 1: "Duplicate entry 'XXX' for key 'PRIMARY'"
**Причина**: ID уже существует в базе  
**Решение**: Проверить последние ID в таблицах, обновить START_RESTAURANT_ID и START_DISH_ID

---

### Ошибка 2: "Unknown column 'city'"
**Причина**: База данных еще старой версии без столбца city  
**Решение**: Обновить структуру БД из p-353140_restor_one_db (19).sql

---

### Ошибка 3: "Data too long for column 'description'"
**Причина**: Описание блюда слишком длинное  
**Решение**: Тип поля должен быть TEXT, не VARCHAR(255)

---

## 📱 Следующий шаг

### Если тест успешен ✅
1. Запустить полный импорт:
   ```bash
   python3 generate_shymkent_full_sql_v2.py
   ```
2. Импортировать все 335 ресторанов Шымкента

### Если есть ошибки ❌
1. Проверить структуру БД (p-353140_restor_one_db (19).sql)
2. Проверить последние ID в таблицах
3. Исправить скрипты генерации SQL
4. Пересоздать тестовые файлы

---

## 📞 Контрольные суммы

### Файлы
- 01_restaurants_test.sql: 1.4 KB, 5 строк INSERT
- 02_dishes_test.sql: 204.1 KB, 654 строк INSERT
- 03_restaurant_dishes_test.sql: 73.5 KB, 723 строк INSERT

### Итого
- **Всего INSERT**: 1,382 запроса
- **Новых записей**: 1,382 строки в БД
- **Время импорта**: ~5-10 секунд

---

**Дата**: 7 января 2026  
**Статус**: ✅ Готово к импорту  
**Версия БД**: 19 (с поддержкой мультигород)
