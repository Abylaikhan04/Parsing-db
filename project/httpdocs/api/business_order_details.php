<?php
// API для получения деталей заказа для бизнес-аккаунта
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
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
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

    // Получаем order_id
    $orderId = isset($_GET['order_id']) ? (int)$_GET['order_id'] : 0;

    if ($orderId <= 0) {
        http_response_code(400);
        echo json_encode(['success' => false, 'error' => 'order_id обязателен']);
        exit;
    }

    // Проверяем, что пользователь - владелец ресторана, к которому относится заказ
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

    // Получаем детали заказа
    $stmt = $pdo->prepare("
        SELECT
            o.id,
            o.user_id,
            o.total_price as total,
            o.status,
            o.created_at,
            o.delivery_price,
            o.payment_method,
            o.card_last4,
            u.name as customer_name,
            u.phone as customer_phone,
            u.avatar_url as customer_avatar
        FROM orders o
        LEFT JOIN users u ON u.id = o.user_id
        WHERE o.id = ? AND o.restaurant_id = ?
    ");
    $stmt->execute([$orderId, $restaurantId]);
    $order = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$order) {
        http_response_code(404);
        echo json_encode(['success' => false, 'error' => 'Заказ не найден']);
        exit;
    }

    // Получаем позиции заказа
    $stmt = $pdo->prepare("
        SELECT
            oi.id,
            oi.dish_id,
            oi.quantity,
            oi.price,
            oi.note,
            d.name,
            d.image_url as image
        FROM order_items oi
        LEFT JOIN restaurant_dishes d ON d.id = oi.dish_id
        WHERE oi.order_id = ?
        ORDER BY oi.id
    ");
    $stmt->execute([$orderId]);
    $items = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Формируем ответ
    $orderData = [
        'id' => (int)$order['id'],
        'customer' => [
            'name' => $order['customer_name'] ?? 'Клиент',
            'phone' => $order['customer_phone'],
            'avatar' => $order['customer_avatar']
        ],
        'items' => array_map(function($item) {
            return [
                'id' => (int)$item['id'],
                'dish_id' => (int)$item['dish_id'],
                'name' => $item['name'],
                'quantity' => (int)$item['quantity'],
                'price' => (int)$item['price'],
                'note' => $item['note'],
                'image' => $item['image']
            ];
        }, $items),
        'delivery_price' => (int)($order['delivery_price'] ?? 0),
        'total' => (int)$order['total'],
        'payment_method' => $order['payment_method'] ?? 'cash',
        'card_last4' => $order['card_last4'],
        'status' => $order['status'],
        'created_at' => $order['created_at']
    ];

    echo json_encode([
        'success' => true,
        'order' => $orderData
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных: ' . $e->getMessage()
    ]);
}

