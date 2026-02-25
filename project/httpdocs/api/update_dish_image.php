<?php
/**
 * update_dish_image.php
 * API для обновления изображения конкретного блюда
 * 
 * POST /api/update_dish_image.php
 * Body: {
 *   "dish_id": 123,
 *   "image_url": "https://example.com/image.jpg"
 * }
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

// Preflight
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

require __DIR__ . '/config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed'], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    $input = json_decode(file_get_contents('php://input'), true);
    
    $dishId = isset($input['dish_id']) ? (int)$input['dish_id'] : 0;
    $imageUrl = isset($input['image_url']) ? trim($input['image_url']) : '';
    
    if ($dishId <= 0) {
        throw new Exception('Не указан ID блюда');
    }
    
    if (empty($imageUrl)) {
        throw new Exception('Не указан URL изображения');
    }
    
    // Валидация URL
    if (!filter_var($imageUrl, FILTER_VALIDATE_URL)) {
        throw new Exception('Некорректный URL изображения');
    }
    
    // Проверяем существование блюда
    $checkStmt = $pdo->prepare("SELECT id, name FROM dishes WHERE id = :id");
    $checkStmt->execute([':id' => $dishId]);
    $dish = $checkStmt->fetch(PDO::FETCH_ASSOC);
    
    if (!$dish) {
        throw new Exception('Блюдо с ID ' . $dishId . ' не найдено');
    }
    
    // Обновляем изображение
    $updateStmt = $pdo->prepare("UPDATE dishes SET image_url = :image_url WHERE id = :id");
    $updateStmt->execute([
        ':image_url' => $imageUrl,
        ':id' => $dishId
    ]);
    
    echo json_encode([
        'success' => true,
        'message' => 'Изображение обновлено',
        'dish' => [
            'id' => $dish['id'],
            'name' => $dish['name'],
            'image_url' => $imageUrl
        ]
    ], JSON_UNESCAPED_UNICODE);
    
} catch (Exception $e) {
    http_response_code(400);
    echo json_encode([
        'success' => false,
        'error' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
