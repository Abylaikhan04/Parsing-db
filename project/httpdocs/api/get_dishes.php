<?php
/**
 * API: Получение списка блюд по выбранной категории (кухне)
 * 
 * Возвращает все блюда из таблицы dishes по указанной категории
 * 
 * Метод: GET
 * Параметры:
 *   - category (обязательный) - название категории/кухни
 * 
 * URL: /api/get_dishes.php?category=Итальянская
 * 
 * Ответ (JSON):
 * {
 *   "success": true,
 *   "category": "Итальянская",
 *   "dishes": [
 *     {
 *       "id": 1,
 *       "name": "Пицца Маргарита",
 *       "description": "Классическая пицца...",
 *       "category": "Итальянская",
 *       "image_url": "/images/pizza.jpg"
 *     },
 *     ...
 *   ]
 * }
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

require_once 'db.php';

// Проверяем наличие обязательного параметра category
if (!isset($_GET['category']) || empty(trim($_GET['category']))) {
    http_response_code(200);  // HTTP 200 вместо 400 для корректной обработки на фронтенде
    echo json_encode([
        'success' => false,
        'error' => 'Параметр category обязателен'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$category = trim($_GET['category']);

try {
    // Получаем блюда по категории с использованием prepared statement
    $stmt = $pdo->prepare("
        SELECT 
            id,
            name,
            description,
            category,
            image_url
        FROM dishes 
        WHERE category = :category
        ORDER BY name ASC
    ");
    
    $stmt->execute(['category' => $category]);
    $dishes = $stmt->fetchAll();
    
    // Возвращаем успешный ответ
    echo json_encode([
        'success' => true,
        'category' => $category,
        'dishes' => $dishes,
        'count' => count($dishes)
    ], JSON_UNESCAPED_UNICODE);
    
} catch (PDOException $e) {
    // Логируем детальную ошибку
    error_log('get_dishes.php Error: ' . $e->getMessage());
    
    // Возвращаем безопасное сообщение с HTTP 200
    http_response_code(200);
    echo json_encode([
        'success' => false,
        'error' => 'Не удалось загрузить список блюд. Попробуйте позже.'
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    error_log('get_dishes.php Unexpected Error: ' . $e->getMessage());
    
    http_response_code(200);
    echo json_encode([
        'success' => false,
        'error' => 'Произошла непредвиденная ошибка'
    ], JSON_UNESCAPED_UNICODE);
}
