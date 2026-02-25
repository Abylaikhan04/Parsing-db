# 🎉 ГОТОВО К ИМПОРТУ!

## ✅ Файлы подготовлены

Скрипт автоматически создал 2 SQL файла с правильными ID:

### 📁 Файл 1: Рестораны
**Путь:** `restor-one\exports\ready_to_import\01_insert_restaurants.sql`
- **148 ресторанов** из Яндекс.Еды
- **ID диапазон:** 132 - 279
- **Поля:** name, type, status, business_status, is_open

### 📁 Файл 2: Блюда и связи
**Путь:** `restor-one\exports\ready_to_import\02_insert_menus.sql`
- **9,296 блюд**
- **Связи** блюд с ресторанами (restaurant_dishes)
- **UPDATE** статуса has_menu = TRUE

---

## 📊 Что будет в базе ПОСЛЕ импорта

### До импорта (сейчас):
- Ресторанов: 131 (ID 1-131)
- Блюд: существующие

### После импорта (будет):
- Ресторанов: **279** (131 старых + 148 новых)
- Блюд: **+9,296 новых**
- ID 132-279: рестораны из Яндекс.Еды с меню

---

## 🚀 КАК ИМПОРТИРОВАТЬ

### Вариант 1: Через командную строку MySQL

```bash
# 1. Импорт ресторанов (займет ~1 секунду)
mysql -u username -p database_name < "C:\Users\777\OneDrive\Desktop\Качка ресторанов\restor-one\exports\ready_to_import\01_insert_restaurants.sql"

# 2. Импорт меню (займет ~30-60 секунд)
mysql -u username -p database_name < "C:\Users\777\OneDrive\Desktop\Качка ресторанов\restor-one\exports\ready_to_import\02_insert_menus.sql"
```

### Вариант 2: Через phpMyAdmin

1. Откройте phpMyAdmin
2. Выберите базу данных `p-353140_restor_one_db`
3. Перейдите во вкладку **SQL**
4. Нажмите **Выберите файл**
5. Загрузите сначала `01_insert_restaurants.sql`
6. Нажмите **Вперёд**
7. Повторите для `02_insert_menus.sql`

### Вариант 3: Через Workbench/HeidiSQL/другие клиенты

1. Откройте SQL клиент
2. Подключитесь к базе
3. Выполните File → Run SQL Script
4. Выберите сначала `01_insert_restaurants.sql`
5. Затем `02_insert_menus.sql`

---

## ✅ Проверка после импорта

Выполните эти SQL запросы для проверки:

```sql
-- 1. Проверить количество ресторанов
SELECT COUNT(*) as total_restaurants FROM restaurants;
-- Должно быть: 279

-- 2. Проверить новые рестораны
SELECT COUNT(*) as new_restaurants 
FROM restaurants 
WHERE id BETWEEN 132 AND 279;
-- Должно быть: 148

-- 3. Проверить рестораны с меню
SELECT COUNT(*) as restaurants_with_menu 
FROM restaurants 
WHERE has_menu = TRUE;
-- Должно быть: 148

-- 4. Проверить блюда
SELECT COUNT(*) as total_dishes FROM dishes;
-- Должно увеличиться на ~9,296

-- 5. Посмотреть топ-10 ресторанов по количеству блюд
SELECT 
    r.id,
    r.name,
    COUNT(rd.dish_id) as dishes_count
FROM restaurants r
LEFT JOIN restaurant_dishes rd ON r.id = rd.restaurant_id
WHERE r.id BETWEEN 132 AND 279
GROUP BY r.id
ORDER BY dishes_count DESC
LIMIT 10;

-- 6. Проверить конкретный ресторан
SELECT 
    r.name,
    d.name as dish_name,
    d.category,
    d.price
FROM restaurants r
JOIN restaurant_dishes rd ON r.id = rd.restaurant_id
JOIN dishes d ON d.id = rd.dish_id
WHERE r.id = 132  -- Doner na satpayeva
LIMIT 10;
```

---

## 🎯 Ожидаемые результаты проверки

После успешного импорта вы должны увидеть:

✅ **279 ресторанов** всего (131 + 148)
✅ **148 ресторанов** с `has_menu = TRUE`
✅ **~9,296 новых блюд** в таблице dishes
✅ **Связи** между ресторанами 132-279 и блюдами
✅ **ID 132** = "Doner na satpayeva" с ~51 блюдом
✅ **ID 134** = "KFC Masato" с ~120 блюдами
✅ **ID 135** = "Burger King" с ~66 блюдами

---

## ⚠️ Если что-то пошло не так

### Ошибка "Duplicate entry"
Значит рестораны уже импортировались ранее. Решение:
```sql
-- Откатить импорт
DELETE FROM restaurants WHERE id BETWEEN 132 AND 279;
DELETE FROM restaurant_dishes WHERE restaurant_id BETWEEN 132 AND 279;
```

### Ошибка "Unknown column"
Проверьте структуру таблиц - возможно не хватает колонок.

### Импорт зависает
Файл большой (3.5MB). Подождите 1-2 минуты или увеличьте `max_allowed_packet`:
```sql
SET GLOBAL max_allowed_packet=64*1024*1024;
```

---

## 📞 Готово!

После импорта у вас будет:
- ✅ 148 новых ресторанов из Яндекс.Еды
- ✅ 9,296 блюд с ценами, категориями, описаниями
- ✅ Полные связи ресторан-блюда
- ✅ Все работает и готово к использованию!

**Вопросы?** Напишите мне!
