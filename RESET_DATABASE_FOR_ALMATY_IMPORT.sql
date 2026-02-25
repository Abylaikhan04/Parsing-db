-- ====================================================================
-- СКРИПТ ПОДГОТОВКИ БАЗЫ ДАННЫХ ДЛЯ ИМПОРТА АЛМАТЫ
-- ====================================================================
-- Этот скрипт выполняет следующие операции:
-- 1. Удаляет все рестораны Алматы (с блюдами и интеграциями через CASCADE)
-- 2. Сбрасывает ID ресторанов Шымкента на начало с 1
-- 3. Сбрасывает ID блюд Шымкента на начало с 1
-- 4. Сбрасывает ID интеграций на начало с 1
-- 5. Готовит базу к новому импорту данных Алматы
-- ====================================================================

-- ВАЖНО: Сделайте BACKUP базы данных перед выполнением!

START TRANSACTION;

-- ====================================================================
-- ШАГ 1: УДАЛЕНИЕ ВСЕХ ДАННЫХ АЛМАТЫ
-- ====================================================================

-- Удаляем интеграции для ресторанов Алматы (если таблица существует)
-- Сначала нужно отключить проверку внешних ключей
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
-- ВАЖНО: Здесь restaurant_id нужно обнулить, так как связи изменились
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
-- ШАГ 4: СБРОС СВЯЗЕЙ restaurant_dishes ДЛЯ ШЫМКЕНТА
-- ====================================================================

-- Создаем временную таблицу для связей Шымкента с новыми ID ресторанов
CREATE TEMPORARY TABLE temp_shymkent_rd AS 
SELECT rd.*, r_new.id as new_restaurant_id, d_new.id as new_dish_id
FROM restaurant_dishes rd
LEFT JOIN temp_shymkent_restaurants r_old ON rd.restaurant_id = r_old.id
LEFT JOIN (SELECT @row_num := 0) r
LEFT JOIN (SELECT id as new_id, @row_num := @row_num + 1 as row_num FROM restaurants WHERE city = 'Shymkent' ORDER BY id) r_new ON r_new.row_num = (
    SELECT COUNT(*) FROM temp_shymkent_restaurants WHERE id <= r_old.id
)
LEFT JOIN temp_shymkent_dishes d_old ON rd.dish_id = d_old.id
LEFT JOIN (SELECT @dish_row := 0) d
LEFT JOIN (SELECT id as new_id, @dish_row := @dish_row + 1 as dish_row FROM dishes WHERE city = 'Shymkent' ORDER BY id) d_new ON d_new.dish_row = (
    SELECT COUNT(*) FROM temp_shymkent_dishes WHERE id <= d_old.id
)
WHERE rd.city = 'Shymkent';

DROP TEMPORARY TABLE IF EXISTS temp_shymkent_rd
DELETE FROM restaurant_dishes WHERE city = 'Shymkent';

-- Сбрасываем автоинкремент restaurant_dishes
ALTER TABLE restaurant_dishes AUTO_INCREMENT = 1;

-- Вставляем связи Шымкента обратно с новыми ID
INSERT INTO restaurant_dishes (restaurant_id, city, dish_id)
SELECT new_restaurant_id, 'Shymkent', new_dish_id
FROM temp_shymkent_rd
WHERE new_restaurant_id IS NOT NULL AND new_dish_id IS NOT NULL
ORDER BY id;

-- ====================================================================
-- ШАГ 5: ОЧИСТКА ВРЕМЕННЫХ ТАБЛИЦ
-- ====================================================================

DROP TEMPORARY TABLE IF EXISTS temp_shymkent_restaurants;
DROP TEMPORARY TABLE IF EXISTS temp_shymkent_dishes;
-- DROP TEMPORARY TABLE IF EXISTS temp_shymkent_integrations;

-- Включаем обратно проверку внешних ключей
SET FOREIGN_KEY_CHECKS = 1;

-- ====================================================================
-- ПРОВЕРКА РЕЗУЛЬТАТОВ
-- ====================================================================

-- Проверяем количество ресторанов (должны остаться только Шымкент)
SELECT 
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM restaurants 
GROUP BY city;

-- Проверяем количество блюд (должны остаться только Шымкент)
SELECT 
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM dishes 
GROUP BY city;

-- Проверяем количество связей restaurant_dishes (должны остаться только Шымкент)
SELECT 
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
-- Рестораны Шымкента начинаются с ID = 1
-- Блюда Шымкента начинаются с ID = 1
-- 
-- ⚠️ ВАЖНО: Связи restaurant_dishes для Шымкента УДАЛЕНЫ!
-- Их нужно будет пересоздать после импорта всех данных.
-- Используйте скрипт импорта который создаст новые связи.
-- ====================================================================
