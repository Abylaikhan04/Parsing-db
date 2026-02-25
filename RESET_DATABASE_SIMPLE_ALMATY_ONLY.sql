-- ====================================================================
-- ПРОСТОЙ СБРОС: УДАЛЕНИЕ ALMATY БЕЗ ИЗМЕНЕНИЯ SHYMKENT
-- ====================================================================
-- Этот скрипт:
-- 1. Удаляет все данные Almaty (рестораны, блюда, связи)
-- 2. НЕ ТРОГАЕТ Shymkent вообще
-- 3. Готовит базу к импорту Almaty
--
-- РЕЗУЛЬТАТ:
-- - Shymkent: ID 475-807 (не меняется)
-- - Almaty после импорта: ID 808-2438
-- - Связи Shymkent: РАБОТАЮТ ✅
-- ====================================================================

-- ВАЖНО: Сделайте BACKUP базы данных перед выполнением!

START TRANSACTION;

-- Отключаем проверку внешних ключей
SET FOREIGN_KEY_CHECKS = 0;

-- ====================================================================
-- УДАЛЕНИЕ ВСЕХ ДАННЫХ ALMATY
-- ====================================================================

-- Удаляем связи restaurant_dishes для Almaty
DELETE FROM restaurant_dishes WHERE city = 'Almaty';

-- Удаляем блюда для Almaty
DELETE FROM dishes WHERE city = 'Almaty';

-- Удаляем рестораны Almaty
DELETE FROM restaurants WHERE city = 'Almaty';

-- Включаем обратно проверку внешних ключей
SET FOREIGN_KEY_CHECKS = 1;

-- ====================================================================
-- ПРОВЕРКА РЕЗУЛЬТАТОВ
-- ====================================================================

-- Проверяем что осталось только Shymkent
SELECT 
    'RESTAURANTS' as table_name,
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM restaurants 
GROUP BY city;

-- Проверяем блюда
SELECT 
    'DISHES' as table_name,
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM dishes 
GROUP BY city;

-- Проверяем связи
SELECT 
    'RESTAURANT_DISHES' as table_name,
    city, 
    COUNT(*) as count, 
    MIN(id) as min_id, 
    MAX(id) as max_id 
FROM restaurant_dishes 
GROUP BY city;

-- Проверяем AUTO_INCREMENT
SELECT 
    TABLE_NAME, 
    AUTO_INCREMENT 
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = DATABASE() 
AND TABLE_NAME IN ('restaurants', 'dishes', 'restaurant_dishes');

COMMIT;

-- ====================================================================
-- ГОТОВО! БАЗА ПОДГОТОВЛЕНА ДЛЯ ИМПОРТА ALMATY
-- ====================================================================
-- 
-- ОЖИДАЕМЫЙ РЕЗУЛЬТАТ:
-- 
-- restaurants:
--   Shymkent: 333 записи (ID 475-807)
--   AUTO_INCREMENT: 808
-- 
-- dishes:
--   Shymkent: ~18 записей (ID ~14643-14661)
--   AUTO_INCREMENT: ~14662
-- 
-- restaurant_dishes:
--   Shymkent: ~20 записей
--   AUTO_INCREMENT: продолжит с последнего
--
-- СЛЕДУЮЩИЙ ШАГ:
-- Импортируйте рестораны Almaty - они получат ID начиная с 808
-- ====================================================================
