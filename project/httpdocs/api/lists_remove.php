<?php
require __DIR__ . '/config.php';
require __DIR__ . '/auth_helper.php';

header('Content-Type: application/json; charset=utf-8');

$user = getUserFromBearer($pdo);
if (!$user) {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

$data = json_decode(file_get_contents('php://input'), true);

$listId = (int)($data['list_id'] ?? 0);
$restaurantId = (int)($data['restaurant_id'] ?? 0);

$stmt = $pdo->prepare("
    DELETE FROM list_restaurants
    WHERE list_id = ? AND restaurant_id = ?
");
$stmt->execute([$listId, $restaurantId]);

echo json_encode(['success' => true]);
