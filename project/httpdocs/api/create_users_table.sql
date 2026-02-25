-- =========================================
-- СОЗДАНИЕ ТАБЛИЦЫ ПОЛЬЗОВАТЕЛЕЙ
-- =========================================

CREATE TABLE IF NOT EXISTS `users` (
  `id` INT(11) NOT NULL AUTO_INCREMENT,
  `email` VARCHAR(255) NOT NULL UNIQUE,
  `password` VARCHAR(255) NOT NULL,
  `name` VARCHAR(255) NOT NULL,
  `phone` VARCHAR(100) DEFAULT NULL,
  `type` ENUM('business', 'regular') NOT NULL DEFAULT 'regular',
  `restaurant_id` INT(11) DEFAULT NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_email` (`email`),
  KEY `idx_restaurant_id` (`restaurant_id`),
  CONSTRAINT `fk_users_restaurant` FOREIGN KEY (`restaurant_id`) REFERENCES `restaurants` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- =========================================
-- ГОТОВО! ✅
-- =========================================
-- Таблица users создана со следующими полями:
-- - id: уникальный идентификатор
-- - email: email пользователя (уникальный)
-- - password: хешированный пароль
-- - name: имя пользователя
-- - phone: телефон (опционально)
-- - type: тип пользователя (business или regular)
-- - restaurant_id: связь с рестораном (для business)
-- - created_at: дата создания
-- - updated_at: дата обновления
