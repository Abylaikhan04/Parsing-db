-- ✅ ПРОВЕРКА НОМЕРОВ АВТОБУСОВ В БАЗЕ ДАННЫХ

-- 1. Проверить структуру таблицы (должен быть столбец source_file)
DESCRIBE route_data;

-- 2. Примеры данных с номерами автобусов
SELECT 
    route_id, 
    source_file, 
    REPLACE(source_file, '.json', '') AS bus_number,
    direction_index,
    COUNT(*) as points_count
FROM route_data 
GROUP BY route_id, direction_index
ORDER BY bus_number
LIMIT 20;

-- 3. Все уникальные номера автобусов
SELECT DISTINCT
    REPLACE(source_file, '.json', '') AS bus_number
FROM route_data
ORDER BY bus_number;

-- 4. Проверить номер конкретного автобуса (например, 29P)
SELECT 
    route_id,
    REPLACE(source_file, '.json', '') AS bus_number,
    direction_index,
    point_order,
    latitude,
    longitude
FROM route_data
WHERE source_file = '29P.json'
ORDER BY direction_index, point_order
LIMIT 10;

-- 5. Статистика по типам автобусов
SELECT 
    CASE 
        WHEN source_file LIKE 'T%.json' THEN 'Троллейбус'
        WHEN source_file = 'A.json' THEN 'Метро'
        WHEN source_file LIKE '%P.json' THEN 'Экспресс'
        ELSE 'Автобус'
    END AS transport_type,
    REPLACE(source_file, '.json', '') AS bus_number,
    COUNT(DISTINCT route_id) as routes_count
FROM route_data
GROUP BY source_file
ORDER BY transport_type, bus_number;

-- 6. Найти автобусы с буквами в номере
SELECT DISTINCT
    REPLACE(source_file, '.json', '') AS bus_number
FROM route_data
WHERE source_file REGEXP '[A-Za-z]'
ORDER BY bus_number;

-- 7. Проверить есть ли записи без source_file
SELECT COUNT(*) as records_without_source
FROM route_data
WHERE source_file IS NULL OR source_file = '';

-- 8. Группировка по номерам (сколько точек у каждого автобуса)
SELECT 
    REPLACE(source_file, '.json', '') AS bus_number,
    COUNT(*) as total_points,
    COUNT(DISTINCT direction_index) as directions
FROM route_data
GROUP BY bus_number
ORDER BY CAST(REPLACE(REPLACE(bus_number, 'T', ''), 'P', '') AS UNSIGNED), bus_number;

-- ✅ Результат:
-- Если все запросы выполняются успешно - номера автобусов корректны!
