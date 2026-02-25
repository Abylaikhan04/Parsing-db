-- STEP 2/3: Almaty — dishes (INSERT dishes)
-- Source: Google Places + restaurant websites
-- UTC generated_at: 2025-12-29 06:27:37

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
INSERT INTO `dishes` (`id`,`name`,`price`,`image_url`,`category`) VALUES
(1, 'ул. Манаса,', 50.0, NULL, NULL),
(2, 'ул. ​Толе би,', 128.0, NULL, NULL),
(3, 'ул. Муканова,', 130.0, NULL, NULL),
(4, 'ул. Байтурсынова,', 44.0, NULL, NULL),
(5, 'пр. Аль-Фараби,', 216.0, NULL, NULL),
(6, 'ул. Желтоксан,', 23.0, NULL, NULL),
(7, 'мкр. Достык, ул. Яссауи,', 164.0, NULL, NULL),
(8, 'ул. Тимирязева 42, корпус', 10.0, NULL, NULL),
(9, 'ул. Архат,', 19.0, NULL, NULL),
(10, 'ул. Толе би,', 182.0, NULL, NULL),
(11, 'ул. Желтоксан,', 167.0, NULL, NULL),
(12, 'ул. Жамбыла,', 154.0, NULL, NULL);
COMMIT;
