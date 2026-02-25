<?php
// api/config.php — единое подключение к БД
// Важно: этот файл часто подключается через require из разных API.
// Поэтому он НЕ должен сам завершать выполнение (exit) при ошибке,
// иначе nginx может вернуть пустое тело ответа на 500.

// Экспортируем в вызывающий скрипт:
// - $pdo: PDO|null
// - $DB_CONNECT_ERROR: string|null
$pdo = $pdo ?? null;
$DB_CONNECT_ERROR = $DB_CONNECT_ERROR ?? null;

// 1) Проверка PDO
if (!class_exists('PDO')) {
    $pdo = null;
    $DB_CONNECT_ERROR = 'PDO extension not loaded';
    error_log('[api/config.php] ' . $DB_CONNECT_ERROR);
    return;
}

// 2. Конфигурация БД (Plesk / хостинг)
$host = 'localhost';
$db   = 'p-353140_restor_one_db';
$user = 'p-353140_restor_one_user';
$pass = '23june1970';
$charset = 'utf8mb4';

// 3. DSN
$dsn = "mysql:host=$host;dbname=$db;charset=$charset";

// 4. Опции PDO
$options = [
    PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION, // 🔥 ВАЖНО
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    PDO::ATTR_EMULATE_PREPARES   => false,
];

// 5) Подключение
try {
    $pdo = new PDO($dsn, $user, $pass, $options);
    $DB_CONNECT_ERROR = null;
} catch (PDOException $e) {
    $pdo = null;
    $DB_CONNECT_ERROR = 'DB connection failed: ' . $e->getMessage();
    error_log('[api/config.php] ' . $DB_CONNECT_ERROR);
    return;
}
