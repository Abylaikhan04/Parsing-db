-- ====================================================================
-- СКРИПТ ПОДГОТОВКИ БАЗЫ ДАННЫХ ДЛЯ ИМПОРТА АЛМАТЫ (v2)
-- ====================================================================
-- Этот скрипт выполняет следующие операции:
-- 1. Удаляет все рестораны Алматы (с блюдами и связями)
-- 2. Сбрасывает ID ресторанов Шымкента на начало с 1
-- 3. Сбрасывает ID блюд Шымкента на начало с 1
-- 4. Удаляет связи restaurant_dishes для Шымкента (будут пересозданы)
-- 5. Готовит базу к новому импорту данных Алматы
-- ====================================================================

-- ВАЖНО: Сделайте BACKUP базы данных перед выполнением!

START TRANSACTION;

-- ====================================================================
-- ШАГ 1: УДАЛЕНИЕ ВСЕХ ДАННЫХ АЛМАТЫ
-- ====================================================================

-- Отключаем проверку внешних ключей
SET FOREIGN_KEY_CHECKS = 0;

-- Удаляем связи restaurant_dishes для Алматы
DELETE FROM restaurant_dishes WHERE city = 'Almaty';

-- Удаляем блюда для Алматы
DELETE FROM dishes WHERE city = 'Almaty';

-- Удаляем рестораны Алматы
DELETE FROM restaurants WHERE city = 'Almaty';

-- ====================================================================
-- ШАГ 2: СБРОС ID РЕСТОРАНОВ ШЫМКЕНТА (с 475 на 1)
-- ====================================================================

-- Создаем временную таблицу для ресторанов Шымкента
CREATE TEMPORARY TABLE temp_shymkent_restaurants AS 
SELECT * FROM restaurants WHERE city = 'Shymkent' ORDER BY id;

-- Удаляем оригинальные записи Шымкента
DELETE FROM restaurants WHERE city = 'Shymkent';

-- Сбрасываем автоинкремент restaurants
ALTER TABLE restaurants AUTO_INCREMENT = 1;

-- Вставляем рестораны Шымкента обратно с новыми ID (начиная с 1)
INSERT INTO restaurants (
    name, address, city, phone, type, cuisines, rating, 
    avg_price_auto, avg_price_manual, avg_price_source, 
    latitude, longitude, created_at, img_url, status, 
    business_status, rejection_reason, verified_at, verified_by, 
    bin, owner_name, is_open, two_gis_id, avg_menu_price
)
SELECT 
    name, address, city, phone, type, cuisines, rating, 
    avg_price_auto, avg_price_manual, avg_price_source, 
    latitude, longitude, created_at, img_url, status, 
    business_status, rejection_reason, verified_at, verified_by, 
    bin, owner_name, is_open, two_gis_id, avg_menu_price
FROM temp_shymkent_restaurants
ORDER BY id;

-- ====================================================================
-- ШАГ 3: СБРОС ID БЛЮД ШЫМКЕНТА
-- ====================================================================

-- Создаем временную таблицу для блюд Шымкента
CREATE TEMPORARY TABLE temp_shymkent_dishes AS 
SELECT * FROM dishes WHERE city = 'Shymkent' ORDER BY id;

-- Удаляем оригинальные блюда Шымкента
DELETE FROM dishes WHERE city = 'Shymkent';

-- Сбрасываем автоинкремент dishes
ALTER TABLE dishes AUTO_INCREMENT = 1;

-- Вставляем блюда Шымкента обратно с новыми ID (начиная с 1)
-- ВАЖНО: Здесь restaurant_id обнуляем, так как связи изменились
INSERT INTO dishes (
    restaurant_id, city, name, category, cuisines, price, 
    ingredients, description, image_url, created_at
)
SELECT 
    NULL, city, name, category, cuisines, price, 
    ingredients, description, image_url, created_at
FROM temp_shymkent_dishes
ORDER BY id;

-- ====================================================================
-- ШАГ 4: УДАЛЕНИЕ СВЯЗЕЙ restaurant_dishes ДЛЯ ШЫМКЕНТА
-- ====================================================================

-- ВАЖНО: После пересоздания ресторанов и блюд с новыми ID,
-- старые связи в restaurant_dishes содержат недействительные ID.
-- Поэтому мы удаляем все связи Шымкента.
-- Связи нужно будет пересоздать при импорте данных Шымкента.

-- Удаляем все связи Шымкента (они будут пересозданы при реимпорте)
DELETE FROM restaurant_dishes WHERE city = 'Shymkent';

-- Сбрасываем автоинкремент restaurant_dishes
ALTER TABLE restaurant_dishes AUTO_INCREMENT = 1;

-- ====================================================================
-- ШАГ 5: ОЧИСТКА ВРЕМЕННЫХ ТАБЛИЦ
-- ====================================================================

DROP TEMPORARY TABLE IF EXISTS temp_shymkent_restaurants;
DROP TEMPORARY TABLE IF EXISTS temp_shymkent_dishes;

-- Включаем обратно проверку внешних ключей
SET FOREIGN_KEY_CHECKS = 1;

-- ====================================================================
-- ПРОВЕРКА РЕЗУЛЬТАТОВ
-- ====================================================================

-- Проверяем количество ресторанов (должны остаться только Шымкент)
SELECT 
    'RESTAURANTS' as table_name,
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM restaurants 
GROUP BY city;

-- Проверяем количество блюд (должны остаться только Шымкент)
SELECT 
    'DISHES' as table_name,
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM dishes 
GROUP BY city;

-- Проверяем количество связей restaurant_dishes (должно быть 0)
SELECT 
    'RESTAURANT_DISHES' as table_name,
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM restaurant_dishes 
GROUP BY city;

-- Проверяем автоинкремент
SELECT 
    TABLE_NAME, 
    AUTO_INCREMENT 
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = DATABASE() 
AND TABLE_NAME IN ('restaurants', 'dishes', 'restaurant_dishes');

COMMIT;

-- ====================================================================
-- ГОТОВО! БАЗА ПОДГОТОВЛЕНА ДЛЯ ИМПОРТА АЛМАТЫ
-- ====================================================================
-- Теперь можно импортировать новые данные Алматы.
-- 
-- СОСТОЯНИЕ БАЗЫ:
-- ✅ Рестораны Шымкента: ID начинаются с 1
-- ✅ Блюда Шымкента: ID начинаются с 1
-- ⚠️  Связи restaurant_dishes: УДАЛЕНЫ для Шымкента
-- 
-- СЛЕДУЮЩИЕ ШАГИ:
-- 1. Импортировать рестораны Алматы (начнут с ID 334+)
-- 2. Импортировать блюда Алматы (начнут с ID 19+)
-- 3. РЕИМПОРТИРОВАТЬ связи для Шымкента (обязательно!)
-- 4. Импортировать связи для Алматы
-- 5. Обновить фотографии
-- ====================================================================
