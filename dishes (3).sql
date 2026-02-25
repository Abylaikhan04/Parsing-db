-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Хост: localhost:3306
-- Время создания: Янв 29 2026 г., 09:45
-- Версия сервера: 10.6.24-MariaDB-cll-lve
-- Версия PHP: 8.4.14

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- База данных: `p-353140_restor_one_db`
--

-- --------------------------------------------------------

--
-- Структура таблицы `dishes`
--

CREATE TABLE `dishes` (
  `id` int(11) NOT NULL,
  `restaurant_id` int(11) DEFAULT NULL COMMENT 'ID ресторана',
  `city` varchar(50) NOT NULL DEFAULT 'Almaty' COMMENT 'Город блюда (дублируется из restaurants для производительности)',
  `name` varchar(255) NOT NULL,
  `category` varchar(100) DEFAULT NULL,
  `cuisines` varchar(255) DEFAULT NULL,
  `price` decimal(10,2) DEFAULT NULL,
  `ingredients` text DEFAULT NULL,
  `description` text DEFAULT NULL COMMENT 'Описание блюда',
  `image_url` varchar(500) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп данных таблицы `dishes`
--

INSERT INTO `dishes` (`id`, `restaurant_id`, `city`, `name`, `category`, `cuisines`, `price`, `ingredients`, `description`, `image_url`, `created_at`) VALUES
(14643, NULL, 'Shymkent', 'Курица по-тайски', NULL, NULL, 2960.00, NULL, 'Куриное филе, рис, кунжут, сладкий соус чили, зеленый лук', 'https://imageproxy.wolt.com/assets/68232d0d1e90175e69bee57c', '2026-01-07 10:25:32');

--
-- Триггеры `dishes`
--
DELIMITER $$
CREATE TRIGGER `dishes_set_city_on_insert` BEFORE INSERT ON `dishes` FOR EACH ROW BEGIN
    
    IF NEW.city IS NULL OR NEW.city = '' THEN
        IF NEW.restaurant_id IS NOT NULL THEN
            SET NEW.city = (SELECT city FROM restaurants WHERE id = NEW.restaurant_id LIMIT 1);
        ELSE
            SET NEW.city = 'Almaty';
        END IF;
    END IF;
END
$$
DELIMITER ;
DELIMITER $$
CREATE TRIGGER `dishes_set_city_on_update` BEFORE UPDATE ON `dishes` FOR EACH ROW BEGIN
    IF NEW.restaurant_id IS NOT NULL AND NEW.restaurant_id != OLD.restaurant_id THEN
        SET NEW.city = (SELECT city FROM restaurants WHERE id = NEW.restaurant_id LIMIT 1);
    END IF;
END
$$
DELIMITER ;

--
-- Индексы сохранённых таблиц
--

--
-- Индексы таблицы `dishes`
--
ALTER TABLE `dishes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_restaurant_id` (`restaurant_id`),
  ADD KEY `idx_city` (`city`);

--
-- AUTO_INCREMENT для сохранённых таблиц
--

--
-- AUTO_INCREMENT для таблицы `dishes`
--
ALTER TABLE `dishes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=152950;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
