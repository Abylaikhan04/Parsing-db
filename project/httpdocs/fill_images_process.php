<?php
/**
 * fill_images_process.php
 * Backend для веб-интерфейса заполнения изображений
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

require __DIR__ . '/api/config.php';

try {
    // Проверка подключения к БД
    if (!isset($pdo) || !($pdo instanceof PDO)) {
        throw new Exception('Ошибка подключения к базе данных');
    }
    
    // Проверяем наличие поля image_url
    $checkColumn = $pdo->query("SHOW COLUMNS FROM dishes LIKE 'image_url'");
    if ($checkColumn->rowCount() === 0) {
        throw new Exception('Поле image_url отсутствует в таблице dishes. Выполните SQL из файла add_image_url_to_dishes.sql');
    }
    
    // Получаем блюда без изображений
    $sql = "SELECT id, name, description, category 
            FROM dishes 
            WHERE image_url IS NULL OR image_url = '' 
            ORDER BY id ASC 
            LIMIT 50";
    
    $stmt = $pdo->query($sql);
    $dishes = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    echo json_encode([
        'success' => true,
        'dishes' => $dishes,
        'total' => count($dishes)
    ], JSON_UNESCAPED_UNICODE);
    
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
