<?php
// API для обновления статуса заказа (бизнес)
header('Content-Type: application/json; charset=utf-8');

require_once 'config.php';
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
    echo json_encode(['success' => false, 'error' => 'Method Not Allowed']);
    exit;
}

try {
    // Авторизация
    if (session_status() === PHP_SESSION_NONE) {
        session_start();
    }

    $authUserId = null;
    if (isset($_SESSION['user_id']) && is_numeric($_SESSION['user_id']) && (int)$_SESSION['user_id'] > 0) {
        $authUserId = (int)$_SESSION['user_id'];
    } else {
        $u = getUserFromBearer($pdo);
        if ($u && isset($u['id']) && (int)$u['id'] > 0) {
            $authUserId = (int)$u['id'];
        }
    }

    if (!$authUserId) {
        http_response_code(401);
        echo json_encode(['success' => false, 'error' => 'Unauthorized']);
        exit;
    }

    // Получаем данные
    $input = json_decode(file_get_contents('php://input'), true);
    $orderId = isset($input['order_id']) ? (int)$input['order_id'] : 0;
    $status = trim($input['status'] ?? '');

    if ($orderId <= 0 || empty($status)) {
        http_response_code(400);
        echo json_encode(['success' => false, 'error' => 'order_id и status обязательны']);
        exit;
    }

    // Проверяем допустимые статусы
    $allowedStatuses = ['new', 'accepted', 'cooking', 'ready', 'completed', 'cancelled'];
    if (!in_array($status, $allowedStatuses)) {
        http_response_code(400);
        echo json_encode(['success' => false, 'error' => 'Недопустимый статус']);
        exit;
    }

    // Проверяем, что пользователь - владелец ресторана
    $stmt = $pdo->prepare("
        SELECT u.restaurant_id
        FROM users u
        WHERE u.id = ? AND u.type = 'business'
    ");
    $stmt->execute([$authUserId]);
    $user = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$user || !$user['restaurant_id']) {
        http_response_code(403);
        echo json_encode(['success' => false, 'error' => 'Доступ запрещён']);
        exit;
    }

    $restaurantId = $user['restaurant_id'];

    // Проверяем, что заказ принадлежит ресторану
    $stmt = $pdo->prepare("
        SELECT id FROM orders
        WHERE id = ? AND restaurant_id = ?
    ");
    $stmt->execute([$orderId, $restaurantId]);

    if (!$stmt->fetch()) {
        http_response_code(404);
        echo json_encode(['success' => false, 'error' => 'Заказ не найден']);
        exit;
    }

    // Обновляем статус
    $stmt = $pdo->prepare("
        UPDATE orders
        SET status = ?, updated_at = NOW()
        WHERE id = ?
    ");
    $stmt->execute([$status, $orderId]);

    // TODO: Отправить push-уведомление клиенту
    // TODO: Обновить статистику ресторана

    echo json_encode([
        'success' => true,
        'message' => 'Статус обновлён',
        'order_id' => $orderId,
        'status' => $status
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных: ' . $e->getMessage()
    ]);
}

