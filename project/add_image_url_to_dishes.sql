-- =========================================
-- ДОБАВЛЕНИЕ ПОЛЯ image_url В ТАБЛИЦУ dishes
-- =========================================

-- Проверяем текущую структуру таблицы
DESCRIBE dishes;

-- Добавляем поле image_url, если его ещё нет
ALTER TABLE `dishes`
ADD COLUMN `image_url` VARCHAR(500) DEFAULT NULL AFTER `description`
COMMENT 'URL изображения блюда';

-- Создаём индекс для быстрого поиска блюд без изображений
CREATE INDEX `idx_dishes_image_url` ON `dishes`(`image_url`);

-- Проверяем результат
DESCRIBE dishes;

-- Показываем количество блюд без изображений
SELECT 
    COUNT(*) as total_dishes,
    SUM(CASE WHEN image_url IS NULL OR image_url = '' THEN 1 ELSE 0 END) as without_images,
    SUM(CASE WHEN image_url IS NOT NULL AND image_url != '' THEN 1 ELSE 0 END) as with_images
FROM dishes;

-- =========================================
-- ГОТОВО! ✅
-- =========================================
-- Теперь можно запускать fill_all_images.php
