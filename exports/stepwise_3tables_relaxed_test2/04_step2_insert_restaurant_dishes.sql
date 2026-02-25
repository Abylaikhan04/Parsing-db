-- STEP 2/3: Almaty — restaurant↔dish links (INSERT restaurant_dishes)
-- Source: Google Places + restaurant websites
-- UTC generated_at: 2025-12-29 06:27:37

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
INSERT INTO `restaurant_dishes` (`id`,`restaurant_id`,`dish_id`) VALUES
(1, 8, 1),
(2, 8, 2),
(3, 8, 3),
(4, 8, 4),
(5, 8, 5),
(6, 8, 6),
(7, 8, 7),
(8, 8, 8),
(9, 8, 9),
(10, 8, 10),
(11, 8, 11),
(12, 8, 12);
COMMIT;
