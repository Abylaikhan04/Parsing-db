# 🚀 ИМПОРТ ВСЕХ РЕСТОРАНОВ ШЫМКЕНТА

## Дата: 7 января 2026, 14:44

## 📦 Что будет импортировано:

- ✅ **335 ресторанов** Шымкента (ID 51-385)
- ✅ **10,541 уникальных блюд** (ID 1-10541)
- ✅ **23,029 связей** ресторан-блюдо
- ✅ Все данные с **city='Shymkent'**

---

## 📂 Расположение файлов:

**Директория:** `restor-one/exports/shymkent_full_import_v2_20260107_144405/`

| Файл | Размер | Описание |
|------|--------|----------|
| `01_restaurants_shymkent.sql` | 82 KB | 335 ресторанов |
| `02_dishes_shymkent.sql` | 3.2 MB | 10,541 блюдо |
| `03_restaurant_dishes_shymkent.sql` | 2.3 MB | 23,029 связей |

**Общий размер:** ~5.6 MB

---

## 🔄 ПОРЯДОК ДЕЙСТВИЙ:

### ❌ Шаг 1: Удалить старые данные (если есть)

Импортируйте файл: `restor-one/exports/00_DELETE_OLD_SHYMKENT.sql`

Это удалит:
- Рестораны ID 475-479 (старые, без city)
- Блюда ID 14643+ (старые, без city)
- Все связи для этих ресторанов

**Проверка после удаления:**
```sql
SELECT COUNT(*) FROM restaurants WHERE id BETWEEN 475 AND 479;
-- Должно быть: 0

SELECT COUNT(*) FROM dishes WHERE id >= 14643;
-- Должно быть: 0
```

---

### ✅ Шаг 2: Импортировать новые данные

#### 📥 Импорт в phpMyAdmin:

1. **Откройте базу** `p-353140_restor_one_db`

2. **Импортируйте файлы СТРОГО ПО ПОРЯДКУ:**

   **2.1. Рестораны** (82 KB)
   ```
   📁 01_restaurants_shymkent.sql
   ⏱️ ~3-5 секунд
   ```

   **2.2. Блюда** (3.2 MB)
   ```
   📁 02_dishes_shymkent.sql
   ⏱️ ~30-60 секунд
   ```
   
   **2.3. Связи** (2.3 MB)
   ```
   📁 03_restaurant_dishes_shymkent.sql
   ⏱️ ~20-40 секунд
   ```

---

### 🔍 Шаг 3: Проверка результата

```sql
-- 1. Проверить количество ресторанов Шымкента
SELECT COUNT(*) as shymkent_restaurants 
FROM restaurants 
WHERE city = 'Shymkent';
-- Ожидается: 335

-- 2. Проверить количество блюд Шымкента
SELECT COUNT(*) as shymkent_dishes 
FROM dishes 
WHERE city = 'Shymkent';
-- Ожидается: 10541

-- 3. Проверить количество связей Шымкента
SELECT COUNT(*) as shymkent_links 
FROM restaurant_dishes 
WHERE city = 'Shymkent';
-- Ожидается: 23029

-- 4. Проверить рестораны с меню
SELECT 
    r.id,
    r.name,
    r.city,
    COUNT(rd.dish_id) as dishes_count,
    r.rating,
    r.address
FROM restaurants r
LEFT JOIN restaurant_dishes rd ON r.id = rd.restaurant_id
WHERE r.city = 'Shymkent'
GROUP BY r.id
HAVING dishes_count > 0
ORDER BY dishes_count DESC
LIMIT 10;

-- 5. Проверить общую статистику по городам
SELECT 
    city,
    COUNT(DISTINCT r.id) as restaurants,
    COUNT(DISTINCT d.id) as dishes,
    COUNT(DISTINCT rd.id) as links
FROM restaurants r
LEFT JOIN restaurant_dishes rd ON r.id = rd.restaurant_id
LEFT JOIN dishes d ON rd.dish_id = d.id
GROUP BY city;
```

---

## 📊 Ожидаемый результат:

### После импорта:

| Город | Рестораны | Блюда | Связи |
|-------|-----------|-------|-------|
| Almaty | 41 | ~400 | ~1,000 |
| **Shymkent** | **335** | **10,541** | **23,029** |
| **ВСЕГО** | **376** | **~11,000** | **~24,000** |

---

## ⚠️ Важные замечания:

1. **ID диапазоны:**
   - Рестораны Шымкента: **ID 51-385** (не конфликтуют с Алматы 1-41)
   - Блюда: **ID 1-10541** (независимая нумерация)
   - Связи: **ID 1-23029** (независимая нумерация)

2. **Столбец city:**
   - Все рестораны: `city='Shymkent'`
   - Все блюда: `city='Shymkent'`
   - Все связи: `city='Shymkent'`

3. **Координаты:**
   - Все 335 ресторанов имеют latitude/longitude
   - Центр Шымкента: ~42.3°N, ~69.6°E

4. **Цены:**
   - Все блюда имеют цену
   - Диапазон: 100-15,000 тенге

5. **Изображения:**
   - Все блюда имеют image_url из Wolt CDN

---

## 🎯 После успешного импорта:

1. ✅ В базе будет **376 ресторанов** (41 Алматы + 335 Шымкент)
2. ✅ Можно фильтровать рестораны по городу: `WHERE city = 'Shymkent'`
3. ✅ Frontend может показывать разные города
4. ✅ Готовность к добавлению Астаны и других городов

---

## 📞 В случае проблем:

### Ошибка: "Duplicate entry"
```sql
-- Проверить конфликты ID
SELECT id FROM restaurants WHERE id BETWEEN 51 AND 385;
-- Если есть записи - удалите их перед импортом
```

### Ошибка: "Unknown column 'city'"
```
⚠️ База данных не обновлена!
→ Используйте новый дамп: p-353140_restor_one_db (19).sql
→ Или добавьте столбец city вручную
```

### Слишком долгий импорт
```
→ Увеличьте max_execution_time в php.ini
→ Или импортируйте через SSH/консоль MySQL
```

---

**Готово к импорту!** 🚀

**Время импорта:** ~2-3 минуты  
**Статус:** Все файлы готовы с city='Shymkent'
