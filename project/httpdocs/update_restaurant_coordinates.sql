-- Миграция: Добавление тестовых координат для ресторанов в Алматы
-- Если координаты уже есть, этот скрипт можно пропустить

-- Обновление координат для Sushi Master (центр Алматы)
UPDATE restaurants 
SET latitude = 43.238293, longitude = 76.945465
WHERE name = 'Sushi Master' AND (latitude IS NULL OR latitude = 0);

-- Обновление координат для La Casa (район Достык)
UPDATE restaurants 
SET latitude = 43.232912, longitude = 76.942574
WHERE name = 'La Casa' AND (latitude IS NULL OR latitude = 0);

-- Если есть другие рестораны без координат, добавьте их здесь
-- Формат: UPDATE restaurants SET latitude = XX.XXXXXX, longitude = YY.YYYYYY WHERE name = 'Название' AND (latitude IS NULL OR latitude = 0);

-- Проверка: показать рестораны без координат
SELECT id, name, address, latitude, longitude 
FROM restaurants 
WHERE latitude IS NULL OR longitude IS NULL OR latitude = 0 OR longitude = 0;
