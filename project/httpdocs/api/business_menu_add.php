<?php
/**
 * ➕ API для добавления блюда (бизнес-кабинет)
 * POST /api/business_menu_add.php
 *
 * Body: {
 *   "name": "Название блюда",
 *   "price": 1500,
 *   "category": "Пицца",
 *   "weight": 350,
 *   "image_url": "https://..."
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

    $name = trim($input['name'] ?? '');
    $price = isset($input['price']) ? (float)$input['price'] : 0;
    $category = trim($input['category'] ?? 'Другое');
    $weight = isset($input['weight']) ? (float)$input['weight'] : null;
    $imageUrl = trim($input['image_url'] ?? '');

    // 3️⃣ Валидация
    if (empty($name)) {
        http_response_code(400);
        echo json_encode(['success' => false, 'error' => 'Название обязательно'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    if ($price <= 0) {
        http_response_code(400);
        echo json_encode(['success' => false, 'error' => 'Цена должна быть больше 0'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // 4️⃣ Добавляем блюдо
    $stmt = $pdo->prepare("
        INSERT INTO restaurant_dishes (restaurant_id, name, price, category, weight, image_url, is_available, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 1, NOW())
    ");
    $stmt->execute([
        $restaurantId,
        $name,
        $price,
        $category,
        $weight,
        $imageUrl ?: null
    ]);

    $dishId = $pdo->lastInsertId();

    // 5️⃣ Получаем добавленное блюдо
    $stmt = $pdo->prepare("
        SELECT id, name, price, weight, category, image_url, is_available, created_at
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
        'message' => 'Блюдо добавлено',
        'dish' => $dish
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database error: ' . $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
