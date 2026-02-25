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

$listId = (int)($_GET['list_id'] ?? 0);
if ($listId <= 0) {
    http_response_code(400);
    echo json_encode(['error' => 'list_id обязателен']);
    exit;
}

// проверяем доступ
$stmt = $pdo->prepare("SELECT * FROM user_lists WHERE id=? AND user_id=?");
$stmt->execute([$listId, $user['id']]);
$list = $stmt->fetch(PDO::FETCH_ASSOC);

if (!$list) {
    http_response_code(404);
    echo json_encode(['error' => 'Список не найден']);
    exit;
}

// рестораны в списке
$stmt = $pdo->prepare("
    SELECT r.*
    FROM user_list_items li
    JOIN restaurants r ON r.id = li.restaurant_id
    WHERE li.list_id = ?
");
$stmt->execute([$listId]);
$restaurants = $stmt->fetchAll(PDO::FETCH_ASSOC);

echo json_encode([
    'success' => true,
    'list' => [
        'id' => $list['id'],
        'title' => $list['title'],
        'restaurants' => $restaurants
    ]
]);
