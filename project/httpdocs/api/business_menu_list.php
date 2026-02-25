<?php
/**
 * 📋 API для получения списка блюд ресторана (бизнес-кабинет)
 * GET /api/business_menu_list.php
 */
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
$origin = $_SERVER['HTTP_ORIGIN'] ?? '*';
header("Access-Control-Allow-Origin: $origin");
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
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

    // 2️⃣ Получаем блюда ресторана
    $stmt = $pdo->prepare("
        SELECT
            id,
            name,
            price,
            weight,
            category,
            image_url,
            is_available,
            created_at
        FROM restaurant_dishes
        WHERE restaurant_id = ?
        ORDER BY category, name
    ");
    $stmt->execute([$restaurantId]);
    $dishes = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Преобразуем типы данных
    foreach ($dishes as &$dish) {
        $dish['id'] = (int)$dish['id'];
        $dish['price'] = (float)$dish['price'];
        $dish['weight'] = $dish['weight'] ? (float)$dish['weight'] : null;
        $dish['is_available'] = (bool)$dish['is_available'];
    }

    // 3️⃣ Группируем по категориям
    $groupedDishes = [];
    foreach ($dishes as $dish) {
        $category = $dish['category'] ?? 'Без категории';
        if (!isset($groupedDishes[$category])) {
            $groupedDishes[$category] = [];
        }
        $groupedDishes[$category][] = $dish;
    }

    // 4️⃣ Ответ
    echo json_encode([
        'success' => true,
        'dishes' => $dishes,
        'grouped' => $groupedDishes,
        'total_count' => count($dishes)
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database error: ' . $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
