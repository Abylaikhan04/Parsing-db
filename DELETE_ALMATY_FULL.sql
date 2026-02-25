-- =====================================================
-- ОЧИСТКА РЕСТОРАНОВ АЛМАТЫ
-- Удаляем только рестораны (блюда и интеграции оставляем)
-- =====================================================

-- Шаг 1: Удаляем интеграции Алматы (чтобы не было orphaned записей)
-- DELETE FROM `restaurant_dishes` WHERE `city` = 'Almaty';

-- Шаг 2: Удаляем блюда Алматы (чтобы не было orphaned записей)
-- DELETE FROM `dishes` WHERE `city` = 'Almaty';

-- Шаг 3: Удаляем рестораны Алматы
DELETE FROM `restaurants` WHERE `city` = 'Almaty';

-- Проверка результата
SELECT 
    'restaurants' as table_name,
    `city`,
    COUNT(*) as count
FROM `restaurants`
GROUP BY `city`

UNION ALL

SELECT 
    'dishes' as table_name,
    `city`,
    COUNT(*) as count
FROM `dishes`
GROUP BY `city`

UNION ALL

SELECT 
    'restaurant_dishes' as table_name,
    `city`,
    COUNT(*) as count
FROM `restaurant_dishes`
GROUP BY `city`;

-- Должны остаться только данные Shymkent
