-- SQL patch: add image/coords fields and reviews/images tables
-- Run this in phpMyAdmin SQL tab or via mysql CLI. Backup first (you already did).

START TRANSACTION;

-- Add columns to restaurants if they don't exist
ALTER TABLE `restaurants`
  ADD COLUMN IF NOT EXISTS `image_url` VARCHAR(255) DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS `latitude` DOUBLE DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS `longitude` DOUBLE DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS `avg_price` DECIMAL(10,2) DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS `opening_hours` JSON DEFAULT NULL;

-- Create reviews table
-- Create reviews table (restaurant_id uses same SIGNED type as restaurants.id)
CREATE TABLE IF NOT EXISTS `reviews` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `restaurant_id` INT NOT NULL,
  `user_id` INT UNSIGNED DEFAULT NULL,
  `rating` TINYINT UNSIGNED NOT NULL DEFAULT 5,
  `comment` TEXT DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME DEFAULT NULL,
  INDEX (`restaurant_id`),
  CONSTRAINT `fk_reviews_restaurant` FOREIGN KEY (`restaurant_id`) REFERENCES `restaurants`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Create restaurant_images table
CREATE TABLE IF NOT EXISTS `restaurant_images` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `restaurant_id` INT UNSIGNED NOT NULL,
  `url` VARCHAR(255) NOT NULL,
  `alt` VARCHAR(255) DEFAULT NULL,
  `is_primary` TINYINT(1) NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX (`restaurant_id`),
  CONSTRAINT `fk_images_restaurant` FOREIGN KEY (`restaurant_id`) REFERENCES `restaurants`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

COMMIT;

-- Notes:
-- 1) If your MySQL version is < 8 and does not support ADD COLUMN IF NOT EXISTS,
--    remove the IF NOT EXISTS or run individual ALTER TABLE ... ADD COLUMN
--    only for missing columns.
-- 2) Apply this patch in a maintenance window if the table is large.
-- 3) After applying, you can populate `image_url` or use `restaurant_images` for multiple images.
