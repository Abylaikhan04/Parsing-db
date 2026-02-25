<?php
/**
 * API для обновления статуса приёма заказов ресторана
 * Endpoint: POST /api/business_update_status.php
 */
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode([
        'success' => false,
        'error' => 'Method Not Allowed'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // 1️⃣ Аутентификация
    $user = getUserFromBearer($pdo);

    if (!$user || $user['type'] !== 'business') {
        http_response_code(401);
        echo json_encode([
            'success' => false,
            'error' => 'Unauthorized'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $restaurantId = (int)$user['restaurant_id'];
    if (!$restaurantId) {
        echo json_encode([
            'success' => false,
            'error' => 'Restaurant not linked'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // 2️⃣ Получаем данные
    $input = json_decode(file_get_contents('php://input'), true);
    $isOpen = isset($input['is_open']) ? (int)$input['is_open'] : null;

    if ($isOpen === null) {
        echo json_encode([
            'success' => false,
            'error' => 'Invalid data: is_open required'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Валидация: 0 или 1
    $isOpen = $isOpen ? 1 : 0;

    // 3️⃣ Обновляем статус
    $stmt = $pdo->prepare("
        UPDATE restaurants
        SET is_open = ?,
            updated_at = NOW()
        WHERE id = ?
    ");

    $result = $stmt->execute([$isOpen, $restaurantId]);

    if ($result) {
        error_log("✅ Restaurant $restaurantId status updated to: " . ($isOpen ? 'OPEN' : 'CLOSED'));

        echo json_encode([
            'success' => true,
            'is_open' => (bool)$isOpen,
            'message' => $isOpen ? 'Приём заказов включен' : 'Приём заказов отключен'
        ], JSON_UNESCAPED_UNICODE);
    } else {
        echo json_encode([
            'success' => false,
            'error' => 'Update failed'
        ], JSON_UNESCAPED_UNICODE);
    }

} catch (PDOException $e) {
    http_response_code(500);
    error_log("❌ business_update_status.php PDO Error: " . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Database error'
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    http_response_code(500);
    error_log("❌ business_update_status.php Error: " . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Server error'
    ], JSON_UNESCAPED_UNICODE);
}

