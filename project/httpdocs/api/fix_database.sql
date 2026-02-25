-- =========================================
-- ИСПРАВЛЕНИЕ БАЗЫ ДАННЫХ
-- Добавление AUTO_INCREMENT для всех таблиц
-- =========================================

-- ШАГИ:
-- 1. Добавляем AUTO_INCREMENT
-- 2. Исправляем неправильные ID (например, 1000001 → 47)
-- 3. Обновляем связи в других таблицах
-- 4. Устанавливаем правильное начальное значение

-- ========================================
-- ШАГ 1: Добавляем AUTO_INCREMENT
-- ========================================

ALTER TABLE `dishes` 
  MODIFY `id` INT(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `restaurant_dishes` 
  MODIFY `id` INT(11) NOT NULL AUTO_INCREMENT;

ALTER TABLE `restaurants` 
  MODIFY `id` INT(11) NOT NULL AUTO_INCREMENT;

-- ========================================
-- ШАГ 2: Исправляем ID ресторана 1000001 → 47
-- ========================================

-- Сначала обновляем связи в restaurant_dishes
UPDATE `restaurant_dishes` 
SET `restaurant_id` = 47 
WHERE `restaurant_id` = 1000001;

-- Теперь обновляем сам ресторан
UPDATE `restaurants` 
SET `id` = 47 
WHERE `id` = 1000001;

-- ========================================
-- ШАГ 3: Удаляем записи с id = 0
-- ========================================

DELETE FROM dishes WHERE id = 0;
DELETE FROM restaurant_dishes WHERE id = 0;
DELETE FROM restaurants WHERE id = 0;

-- ========================================
-- ШАГ 4: Устанавливаем AUTO_INCREMENT
-- ========================================

-- Для dishes
SET @max_dish_id = (SELECT IFNULL(MAX(id), 0) + 1 FROM dishes);
SET @sql1 = CONCAT('ALTER TABLE dishes AUTO_INCREMENT = ', @max_dish_id);
PREPARE stmt1 FROM @sql1;
EXECUTE stmt1;
DEALLOCATE PREPARE stmt1;

-- Для restaurant_dishes
SET @max_rd_id = (SELECT IFNULL(MAX(id), 0) + 1 FROM restaurant_dishes);
SET @sql2 = CONCAT('ALTER TABLE restaurant_dishes AUTO_INCREMENT = ', @max_rd_id);
PREPARE stmt2 FROM @sql2;
EXECUTE stmt2;
DEALLOCATE PREPARE stmt2;

-- Для restaurants (следующий будет 48)
ALTER TABLE restaurants AUTO_INCREMENT = 48;

-- ========================================
-- ГОТОВО! ✅
-- ========================================
-- Теперь:
-- - Все ID в правильной последовательности (1, 2, 3, ... 46, 47)
-- - AUTO_INCREMENT настроен
-- - Следующий ресторан будет с id = 48
-- - Ресторан "Abo Beshbarmak" теперь имеет id = 47
