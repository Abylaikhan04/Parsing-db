-- STEP 2/3: Алматы — блюда (INSERT restaurant_menu)
-- Source: Google Places + restaurant websites
-- UTC generated_at: 2025-12-29 05:39:50

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
INSERT INTO `restaurant_menu` (`id`,`restaurant_id`,`name`,`category`,`price`,`image_url`,`is_available`,`created_at`) VALUES
-- no menu items
COMMIT;
