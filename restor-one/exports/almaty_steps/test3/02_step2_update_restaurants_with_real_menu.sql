-- STEP 2/3: Алматы — рестораны с РЕАЛЬНЫМ меню (UPDATE restaurants)
-- Source: Google Places + restaurant websites
-- UTC generated_at: 2025-12-29 05:43:30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
UPDATE `restaurants` SET `img_url`='https://honey-honey.kz/wp-content/themes/honey/assets/img/logo-mobile.png', `phone`=COALESCE(`phone`, '+7 778 555 5591'), `type`=COALESCE(NULLIF(`type`, ''), 'Ресторан') WHERE `id`=1;
COMMIT;
