<?php
/**
 * Подключение к базе данных MySQL через PDO
 * 
 * ВАЖНО: Заполните реальные данные подключения к вашей БД
 */

// Параметры подключения к БД (заполнены из комментариев)
$host = 'localhost'; // Используем IP вместо localhost для стабильности
$db = 'p-353140_restor_one_db';  // Название базы данных
$user = 'p-353140_restor_one_user';  // Пользователь БД
$pass = '23june1970';  // Пароль БД
$charset = 'utf8mb4';

// DSN строка для PDO
$dsn = "mysql:host=$host;dbname=$db;charset=$charset";

// Опции PDO для безопасности и производительности
$options = [
    PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    PDO::ATTR_EMULATE_PREPARES   => false,
];

try {
    // Создаём подключение к БД
    $pdo = new PDO($dsn, $user, $pass, $options);
} catch (PDOException $e) {
    // Логируем детальную ошибку в error_log (не показываем пользователю)
    error_log('DB Connection Error: ' . $e->getMessage());
    
    // Возвращаем безопасное сообщение с HTTP 200 (чтобы фронт мог обработать)
    header('Content-Type: application/json; charset=utf-8');
    http_response_code(200);  // HTTP 200 вместо 500!
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка подключения к базе данных. Попробуйте позже.'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}
