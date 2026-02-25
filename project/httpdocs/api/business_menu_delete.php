<?php
// API для удаления блюда из меню ресторана
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
$origin = $_SERVER['HTTP_ORIGIN'] ?? '*';
header("Access-Control-Allow-Origin: $origin");
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method Not Allowed'], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    /**
     * 1️⃣ Аутентификация
     */
    $user = getUserFromBearer($pdo);

    if (!$user || $user['type'] !== 'business') {
        http_response_code(401);
        echo json_encode(['success' => false, 'error' => 'Unauthorized'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $restaurantId = (int)$user['restaurant_id'];
    if (!$restaurantId) {
        echo json_encode(['success' => false, 'error' => 'Restaurant not linked'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    /**
     * 2️⃣ Получаем ID блюда
     */
    $input = json_decode(file_get_contents('php://input'), true);
    $dishId = (int)($input['dish_id'] ?? 0);

    if ($dishId <= 0) {
        echo json_encode(['success' => false, 'error' => 'ID блюда обязателен'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    /**
     * 3️⃣ Проверяем принадлежность блюда ресторану
     */
    $stmt = $pdo->prepare("
        SELECT id FROM dishes
        WHERE id = ? AND restaurant_id = ?
    ");
    $stmt->execute([$dishId, $restaurantId]);

    if (!$stmt->fetch()) {
        echo json_encode(['success' => false, 'error' => 'Блюдо не найдено'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    /**
     * 4️⃣ Удаляем блюдо
     */
    $stmt = $pdo->prepare("
        DELETE FROM dishes
        WHERE id = ? AND restaurant_id = ?
    ");
    $stmt->execute([$dishId, $restaurantId]);

    /**
     * 5️⃣ Ответ
     */
    echo json_encode([
        'success' => true,
        'message' => 'Блюдо удалено'
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database error: ' . $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}

