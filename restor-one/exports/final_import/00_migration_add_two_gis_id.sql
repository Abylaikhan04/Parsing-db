-- Миграция: подготовка базы данных для импорта данных из 2GIS и Яндекс.Еда

-- 1. Добавляем поле two_gis_id в таблицу restaurants
ALTER TABLE `restaurants` 
ADD COLUMN `two_gis_id` VARCHAR(100) NULL DEFAULT NULL COMMENT '2GIS ID ресторана' AFTER `is_open`;

-- Создаем индекс для быстрого поиска
CREATE INDEX `idx_two_gis_id` ON `restaurants` (`two_gis_id`);

-- 2. Добавляем поле restaurant_id в таблицу dishes (если его нет)
ALTER TABLE `dishes` 
ADD COLUMN `restaurant_id` INT(11) NULL DEFAULT NULL COMMENT 'ID ресторана' AFTER `id`;

-- Добавляем поле description в таблицу dishes (если его нет)
ALTER TABLE `dishes` 
ADD COLUMN `description` TEXT NULL DEFAULT NULL COMMENT 'Описание блюда' AFTER `ingredients`;

-- Создаем индекс для связи с ресторанами
CREATE INDEX `idx_restaurant_id` ON `dishes` (`restaurant_id`);

-- Добавляем внешний ключ (опционально, можно закомментировать если есть проблемы)
-- ALTER TABLE `dishes` 
-- ADD CONSTRAINT `fk_dishes_restaurant` 
-- FOREIGN KEY (`restaurant_id`) REFERENCES `restaurants` (`id`) 
-- ON DELETE CASCADE ON UPDATE CASCADE;

-- Проверка
SELECT 'Migration completed: database ready for import' AS status;
