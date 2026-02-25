-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Хост: localhost:3306
-- Время создания: Янв 29 2026 г., 09:44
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
-- Структура таблицы `restaurant_dishes`
--

CREATE TABLE `restaurant_dishes` (
  `id` int(11) NOT NULL,
  `restaurant_id` int(11) NOT NULL,
  `city` varchar(50) DEFAULT 'Almaty',
  `dish_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп данных таблицы `restaurant_dishes`
--

INSERT INTO `restaurant_dishes` (`id`, `restaurant_id`, `city`, `dish_id`) VALUES
(1, 525, 'Shymkent', 14643);

--
-- Индексы сохранённых таблиц
--

--
-- Индексы таблицы `restaurant_dishes`
--
ALTER TABLE `restaurant_dishes`
  ADD KEY `idx_restaurant` (`restaurant_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
