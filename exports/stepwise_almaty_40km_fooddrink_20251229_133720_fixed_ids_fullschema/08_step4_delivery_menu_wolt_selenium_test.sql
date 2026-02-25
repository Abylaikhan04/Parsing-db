-- STEP X: delivery menus (INSERT dishes)
-- Source: delivery platforms (public pages / provided URLs)
-- UTC generated_at: 2026-01-03 10:37:45

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
INSERT INTO `dishes` (`id`,`name`,`category`,`cuisines`,`price`,`ingredients`,`image_url`,`created_at`) VALUES
-- no dishes
COMMIT;


-- STEP X: delivery menus (INSERT restaurant_dishes)
-- Source: delivery platforms (public pages / provided URLs)
-- UTC generated_at: 2026-01-03 10:37:45

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
INSERT INTO `restaurant_dishes` (`id`,`restaurant_id`,`dish_id`) VALUES
-- no links
COMMIT;
