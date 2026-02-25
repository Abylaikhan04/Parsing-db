-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Хост: localhost:3306
-- Время создания: Янв 29 2026 г., 09:43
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
-- Структура таблицы `restaurants`
--

CREATE TABLE `restaurants` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `address` text DEFAULT NULL,
  `city` varchar(50) NOT NULL DEFAULT 'Almaty' COMMENT 'Город ресторана: Almaty, Shymkent, Astana',
  `phone` varchar(100) DEFAULT NULL,
  `type` varchar(100) DEFAULT NULL,
  `cuisines` text DEFAULT NULL,
  `rating` decimal(2,1) DEFAULT NULL,
  `avg_price_auto` decimal(10,2) DEFAULT NULL,
  `avg_price_manual` decimal(10,2) DEFAULT NULL,
  `avg_price_source` enum('auto','manual') NOT NULL DEFAULT 'auto',
  `latitude` decimal(10,8) DEFAULT NULL,
  `longitude` decimal(11,8) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `img_url` varchar(500) DEFAULT NULL,
  `status` varchar(20) DEFAULT 'pending' COMMENT 'pending, active, rejected',
  `business_status` enum('pending','active','rejected') DEFAULT 'pending',
  `rejection_reason` text DEFAULT NULL,
  `verified_at` datetime DEFAULT NULL,
  `verified_by` int(11) DEFAULT NULL,
  `bin` varchar(50) DEFAULT NULL COMMENT 'БИН/ИИН владельца',
  `owner_name` varchar(255) DEFAULT NULL COMMENT 'ФИО владельца',
  `is_open` tinyint(1) DEFAULT 1 COMMENT 'Статус приёма заказов: 1 = открыт, 0 = закрыт',
  `two_gis_id` varchar(100) DEFAULT NULL COMMENT '2GIS ID ресторана',
  `avg_menu_price` int(11) DEFAULT NULL,
  `lat` double DEFAULT NULL COMMENT 'Широта для quadkey',
  `lon` double DEFAULT NULL COMMENT 'Долгота для quadkey',
  `quadkey` bigint(20) DEFAULT NULL COMMENT 'QuadKey для быстрой кластеризации'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп данных таблицы `restaurants`
--

INSERT INTO `restaurants` (`id`, `name`, `address`, `city`, `phone`, `type`, `cuisines`, `rating`, `avg_price_auto`, `avg_price_manual`, `avg_price_source`, `latitude`, `longitude`, `created_at`, `img_url`, `status`, `business_status`, `rejection_reason`, `verified_at`, `verified_by`, `bin`, `owner_name`, `is_open`, `two_gis_id`, `avg_menu_price`, `lat`, `lon`, `quadkey`) VALUES
(475, 'Burger King Hyper House', 'ул. ​Дулати, 202', 'Shymkent', NULL, NULL, NULL, 8.0, NULL, NULL, 'auto', 42.34594627, 69.61372331, '2026-01-07 10:25:24', '/images/restaurants/burger_king_hyper_house_1.jpg', 'pending', 'pending', NULL, NULL, NULL, NULL, NULL, 1, NULL, NULL, 42.34594627, 69.61372331, NULL);

--
-- Индексы сохранённых таблиц
--

--
-- Индексы таблицы `restaurants`
--
ALTER TABLE `restaurants`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_restaurants_type` (`type`),
  ADD KEY `idx_status` (`status`),
  ADD KEY `idx_owner_name` (`owner_name`),
  ADD KEY `idx_business_status` (`business_status`),
  ADD KEY `idx_two_gis_id` (`two_gis_id`),
  ADD KEY `idx_city` (`city`),
  ADD KEY `idx_city_rating` (`city`,`rating`),
  ADD KEY `idx_restaurants_city` (`city`),
  ADD KEY `idx_quadkey` (`quadkey`),
  ADD KEY `idx_lat_lon` (`lat`,`lon`);

--
-- AUTO_INCREMENT для сохранённых таблиц
--

--
-- AUTO_INCREMENT для таблицы `restaurants`
--
ALTER TABLE `restaurants`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2445;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
