-- STEP 0/3 (optional): create restaurant_menu_images table
-- Source: Google Places + restaurant websites
-- UTC generated_at: 2026-01-06 11:24:27

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
-- Stores Places photo references (img_url = photo resource name).
-- OCR is local (no 3rd-party OCR API).

CREATE TABLE IF NOT EXISTS `restaurant_menu_images` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `restaurant_id` int(11) NOT NULL,
  `img_url` varchar(2048) NOT NULL,
  `source` varchar(32) DEFAULT 'google_places',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `ocr_text` longtext DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_restaurant_menu_images_restaurant_id` (`restaurant_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
COMMIT;
