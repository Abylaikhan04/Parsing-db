-- Создание таблицы для хранения данных автобусных маршрутов Алматы

CREATE TABLE IF NOT EXISTS `route_data` (
  `id` INT(11) NOT NULL AUTO_INCREMENT,
  `route_id` VARCHAR(50) NOT NULL COMMENT 'Номер маршрута (например, 5, 65, 100)',
  `direction_index` INT(11) NOT NULL DEFAULT 0 COMMENT 'Направление маршрута (0 или 1)',
  `stop_index` INT(11) NOT NULL COMMENT 'Порядковый номер остановки',
  `stop_name` VARCHAR(255) DEFAULT NULL COMMENT 'Название остановки',
  `latitude` DECIMAL(10,8) DEFAULT NULL COMMENT 'Широта',
  `longitude` DECIMAL(11,8) DEFAULT NULL COMMENT 'Долгота',
  PRIMARY KEY (`id`),
  INDEX `idx_route` (`route_id`, `direction_index`),
  INDEX `idx_coords` (`latitude`, `longitude`),
  INDEX `idx_stop_index` (`stop_index`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Данные автобусных маршрутов города Алматы';

-- Пример данных (замените на реальные данные)
-- INSERT INTO route_data (route_id, direction_index, stop_index, stop_name, latitude, longitude) VALUES
-- ('5', 0, 0, 'Площадь Республики', 43.238949, 76.889709),
-- ('5', 0, 1, 'Парк имени 28 панфиловцев', 43.240123, 76.891234),
-- ('5', 0, 2, 'Зенков', 43.242456, 76.893567);

-- Проверка создания
SELECT 'Таблица route_data успешно создана!' as status;
SELECT COUNT(*) as total_records FROM route_data;
