<?php
header('Content-Type: application/json; charset=utf-8');
require __DIR__ . '/config.php';
require __DIR__ . '/auth_helpers.php';

$user = getUserFromBearer($pdo);
if (!$user) {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

$data = json_decode(file_get_contents('php://input'), true);
$listId = (int)($data['list_id'] ?? 0);
$restaurantId = (int)($data['restaurant_id'] ?? 0);

if ($listId <= 0 || $restaurantId <= 0) {
    http_response_code(400);
    echo json_encode(['error' => 'list_id и restaurant_id обязательны']);
    exit;
}

// проверяем, что список принадлежит пользователю
$check = $pdo->prepare(
    "SELECT id FROM user_lists WHERE id = ? AND user_id = ?"
);
$check->execute([$listId, $user['id']]);

if (!$check->fetch()) {
    http_response_code(403);
    echo json_encode(['error' => 'Нет доступа к списку']);
    exit;
}

$stmt = $pdo->prepare(
    "INSERT IGNORE INTO user_list_items (list_id, restaurant_id)
     VALUES (?, ?)"
);
$stmt->execute([$listId, $restaurantId]);

echo json_encode(['success' => true]);
