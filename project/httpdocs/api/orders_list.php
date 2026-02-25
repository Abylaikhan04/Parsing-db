1️⃣ API получения заказов ресторана

orders_list.php

Назначение

Получить список заказов конкретного ресторана

Используется в экране «Заказы»

Работает по бизнес-токену / сессии

Поддерживает фильтр по статусу

🔹 Статусы заказов (единый стандарт)
new        — новый
accepted   — принят
cooking    — готовится
ready      — готов
completed  — завершён
cancelled  — отменён

📄 orders_list.php
<?php
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit;
}

/**
 * 1️⃣ Аутентификация бизнес-пользователя
 */
$user = getUserFromBearer($pdo);

if (!$user || $user['type'] !== 'business') {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized'], JSON_UNESCAPED_UNICODE);
    exit;
}

$restaurantId = (int)$user['restaurant_id'];
if (!$restaurantId) {
    echo json_encode(['error' => 'Restaurant not linked'], JSON_UNESCAPED_UNICODE);
    exit;
}

/**
 * 2️⃣ Фильтр по статусу
 */
$status = $_GET['status'] ?? null;

$sql = "
SELECT
    o.id,
    o.order_number,
    o.status,
    o.total_price,
    o.delivery_price,
    o.payment_method,
    o.created_at,

    u.name AS customer_name,
    u.phone AS customer_phone
FROM orders o
JOIN users u ON u.id = o.user_id
WHERE o.restaurant_id = ?
";

$params = [$restaurantId];

if ($status) {
    $sql .= " AND o.status = ?";
    $params[] = $status;
}

$sql .= " ORDER BY o.created_at DESC LIMIT 50";

$stmt = $pdo->prepare($sql);
$stmt->execute($params);
$orders = $stmt->fetchAll(PDO::FETCH_ASSOC);

/**
 * 3️⃣ Получаем позиции заказа
 */
foreach ($orders as &$order) {
    $stmt = $pdo->prepare("
        SELECT
            oi.quantity,
            oi.price,
            d.name AS dish_name,
            d.image_url
        FROM order_items oi
        JOIN dishes d ON d.id = oi.dish_id
        WHERE oi.order_id = ?
    ");
    $stmt->execute([$order['id']]);
    $order['items'] = $stmt->fetchAll(PDO::FETCH_ASSOC);
}

echo json_encode([
    'success' => true,
    'orders' => $orders
], JSON_UNESCAPED_UNICODE);


{
  "success": true,
  "orders": [
    {
      "id": 2044,
      "order_number": "#2044",
      "status": "new",
      "total_price": 4850,
      "customer_name": "Александр К.",
      "items": [
        {
          "dish_name": "Пепперони XXL",
          "quantity": 1,
          "price": 3200
        }
      ]
    }
  ]
}

2️⃣ API изменения статуса заказа

order_update_status.php

Назначение

Кнопки:

Принять

Начать готовить

Готов

Завершить

Отменить

📄 order_update_status.php
<?php
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit;
}

$user = getUserFromBearer($pdo);

if (!$user || $user['type'] !== 'business') {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized'], JSON_UNESCAPED_UNICODE);
    exit;
}

$input = json_decode(file_get_contents('php://input'), true);

$orderId = (int)($input['order_id'] ?? 0);
$newStatus = $input['status'] ?? '';

$allowedStatuses = [
    'accepted',
    'cooking',
    'ready',
    'completed',
    'cancelled'
];

if (!$orderId || !in_array($newStatus, $allowedStatuses)) {
    echo json_encode(['error' => 'Invalid data'], JSON_UNESCAPED_UNICODE);
    exit;
}

/**
 * Проверяем принадлежность заказа ресторану
 */
$stmt = $pdo->prepare("
    SELECT id FROM orders
    WHERE id = ? AND restaurant_id = ?
");
$stmt->execute([$orderId, $user['restaurant_id']]);

if (!$stmt->fetch()) {
    echo json_encode(['error' => 'Order not found'], JSON_UNESCAPED_UNICODE);
    exit;
}

/**
 * Обновляем статус
 */
$stmt = $pdo->prepare("
    UPDATE orders
    SET status = ?, updated_at = NOW()
    WHERE id = ?
");
$stmt->execute([$newStatus, $orderId]);

echo json_encode([
    'success' => true,
    'message' => 'Статус обновлён',
    'order_id' => $orderId,
    'status' => $newStatus
], JSON_UNESCAPED_UNICODE);

3️⃣ Как это используется во Flutter (коротко)
📥 Загрузка заказов
GET /api/orders_list.php?status=new
Authorization: Bearer TOKEN

🔄 Смена статуса
POST /api/order_update_status.php
{
  "order_id": 2044,
  "status": "cooking"
}