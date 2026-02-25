<?php
/**
 * ✏️ API для обновления блюда (бизнес-кабинет)
 * POST /api/business_menu_update.php
 *
 * Body: {
 *   "dish_id": 123,
 *   "name": "Название",
 *   "price": 1500,
 *   "category": "Пицца",
 *   "weight": 350,
 *   "is_available": true
 * }
 */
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
    // 1️⃣ Аутентификация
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

    // 2️⃣ Получаем данные
    $input = json_decode(file_get_contents('php://input'), true);

    $dishId = isset($input['dish_id']) ? (int)$input['dish_id'] : 0;

    if ($dishId <= 0) {
        http_response_code(400);
        echo json_encode(['success' => false, 'error' => 'dish_id обязателен'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // 3️⃣ Проверяем, что блюдо принадлежит ресторану
    $stmt = $pdo->prepare("SELECT id FROM restaurant_dishes WHERE id = ? AND restaurant_id = ?");
    $stmt->execute([$dishId, $restaurantId]);

    if (!$stmt->fetch()) {
        http_response_code(404);
        echo json_encode(['success' => false, 'error' => 'Блюдо не найдено'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // 4️⃣ Формируем SQL для обновления
    $updates = [];
    $params = [];

    if (isset($input['name'])) {
        $updates[] = "name = ?";
        $params[] = trim($input['name']);
    }

    if (isset($input['price'])) {
        $updates[] = "price = ?";
        $params[] = (float)$input['price'];
    }

    if (isset($input['category'])) {
        $updates[] = "category = ?";
        $params[] = trim($input['category']);
    }

    if (isset($input['weight'])) {
        $updates[] = "weight = ?";
        $params[] = (float)$input['weight'];
    }

    if (isset($input['is_available'])) {
        $updates[] = "is_available = ?";
        $params[] = $input['is_available'] ? 1 : 0;
    }

    if (isset($input['image_url'])) {
        $updates[] = "image_url = ?";
        $params[] = trim($input['image_url']);
    }

    if (empty($updates)) {
        echo json_encode(['success' => false, 'error' => 'Нечего обновлять'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Добавляем dish_id в параметры
    $params[] = $dishId;

    // 5️⃣ Выполняем обновление
    $sql = "UPDATE restaurant_dishes SET " . implode(", ", $updates) . " WHERE id = ?";
    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);

    // 6️⃣ Получаем обновлённое блюдо
    $stmt = $pdo->prepare("
        SELECT id, name, price, weight, category, image_url, is_available
        FROM restaurant_dishes
        WHERE id = ?
    ");
    $stmt->execute([$dishId]);
    $dish = $stmt->fetch(PDO::FETCH_ASSOC);

    // Преобразуем типы
    $dish['id'] = (int)$dish['id'];
    $dish['price'] = (float)$dish['price'];
    $dish['weight'] = $dish['weight'] ? (float)$dish['weight'] : null;
    $dish['is_available'] = (bool)$dish['is_available'];

    echo json_encode([
        'success' => true,
        'message' => 'Блюдо обновлено',
        'dish' => $dish
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database error: ' . $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
