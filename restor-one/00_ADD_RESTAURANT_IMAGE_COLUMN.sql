-- Добавление колонки restaurant_image_url для фото ресторанов
-- Запустить ПЕРЕД импортом данных Шымкента

ALTER TABLE restaurants 
ADD COLUMN restaurant_image_url TEXT 
AFTER two_gis_id
COMMENT 'URL фото ресторана из Google Places API';

-- Проверка
SHOW COLUMNS FROM restaurants LIKE 'restaurant_image_url';
