-- ✅ ПРОВЕРКА БАЗЫ ДАННЫХ route_data

-- 1. Проверить структуру таблицы
DESCRIBE route_data;

-- 2. Общая статистика
SELECT 
    COUNT(*) as total_points,
    COUNT(DISTINCT route_id) as total_routes,
    COUNT(DISTINCT CONCAT(route_id, '_', direction_index)) as total_directions,
    MIN(route_id) as min_route,
    MAX(route_id) as max_route
FROM route_data;

-- 3. Статистика по маршрутам
SELECT 
    route_id,
    direction_index,
    COUNT(*) as points_count,
    MIN(point_order) as min_order,
    MAX(point_order) as max_order
FROM route_data
GROUP BY route_id, direction_index
ORDER BY route_id, direction_index
LIMIT 20;

-- 4. Проверить координаты (нет NULL)
SELECT COUNT(*) as invalid_coordinates
FROM route_data
WHERE latitude IS NULL OR longitude IS NULL;

-- 5. Проверить диапазон координат Алматы
-- Алматы примерно: 43.2° - 43.4° широта, 76.8° - 77.1° долгота
SELECT 
    COUNT(*) as points_in_almaty,
    COUNT(*) - SUM(
        CASE 
            WHEN latitude BETWEEN 43.1 AND 43.5 
            AND longitude BETWEEN 76.7 AND 77.2 
            THEN 1 ELSE 0 
        END
    ) as points_outside_almaty
FROM route_data;

-- 6. Примеры точек для тестирования
SELECT * FROM route_data 
WHERE route_id = 72396 AND direction_index = 0 
ORDER BY point_order 
LIMIT 10;

-- 7. Найти маршруты рядом с центром Алматы (43.238, 76.890)
SELECT 
    route_id,
    direction_index,
    point_order,
    latitude,
    longitude,
    ROUND(
        6371 * acos(
            cos(radians(43.238)) * cos(radians(latitude)) * 
            cos(radians(longitude) - radians(76.890)) + 
            sin(radians(43.238)) * sin(radians(latitude))
        ), 2
    ) as distance_km
FROM route_data
WHERE (
    6371 * acos(
        cos(radians(43.238)) * cos(radians(latitude)) * 
        cos(radians(longitude) - radians(76.890)) + 
        sin(radians(43.238)) * sin(radians(latitude))
    )
) < 1
ORDER BY distance_km
LIMIT 20;

-- 8. Проверить что индексы существуют
SHOW INDEXES FROM route_data;

-- ✅ Результат:
-- Если все запросы выполняются успешно - база данных готова к работе!
