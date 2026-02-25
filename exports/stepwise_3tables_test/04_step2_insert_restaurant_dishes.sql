-- STEP 2/3: Almaty — restaurant↔dish links (INSERT restaurant_dishes)
-- Source: Google Places + restaurant websites
-- UTC generated_at: 2025-12-29 05:58:28

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
INSERT INTO `restaurant_dishes` (`id`,`restaurant_id`,`dish_id`) VALUES
-- no links
COMMIT;
