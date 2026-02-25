-- =========================================
-- ДОБАВЛЕНИЕ НЕДОСТАЮЩИХ ПОЛЕЙ В ТАБЛИЦУ RESTAURANTS
-- =========================================

-- Добавить поле bin (БИН заведения)
ALTER TABLE `restaurants` 
ADD COLUMN `bin` VARCHAR(12) DEFAULT NULL AFTER `phone`;

-- Добавить поле cuisines (кухни)
ALTER TABLE `restaurants` 
ADD COLUMN `cuisines` TEXT DEFAULT NULL AFTER `type`;

-- Добавить поле owner_name (владелец)
ALTER TABLE `restaurants` 
ADD COLUMN `owner_name` VARCHAR(255) DEFAULT NULL AFTER `name`;

-- Добавить индексы для поиска
CREATE INDEX `idx_restaurants_bin` ON `restaurants`(`bin`);
CREATE INDEX `idx_restaurants_type` ON `restaurants`(`type`);

-- =========================================
-- ГОТОВО! ✅
-- =========================================
-- Теперь таблица restaurants содержит:
-- - id: уникальный идентификатор
-- - name: название ресторана
-- - owner_name: владелец/доверенное лицо
-- - address: адрес
-- - phone: телефон
-- - bin: БИН заведения (12 символов)
-- - type: тип заведения (restaurant, cafe, etc)
-- - cuisines: кухни (через запятую или JSON)
-- - rating: рейтинг
-- - created_at: дата создания
-- - updated_at: дата обновления
