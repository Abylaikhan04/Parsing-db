<?php
header('Content-Type: application/json; charset=utf-8');
require __DIR__ . '/config.php';

function getUserIdFromBearer() {
    $headers = getallheaders();
    if (empty($headers['Authorization'])) return null;
    if (!preg_match('/Bearer\s(\d+)/', $headers['Authorization'], $m)) return null;
    return (int)$m[1];
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed']);
    exit;
}

$data = json_decode(file_get_contents('php://input'), true);

$restaurantId = (int)($data['restaurant_id'] ?? 0);
$reason = trim($data['reason'] ?? '');
$comment = trim($data['comment'] ?? '');

if ($restaurantId <= 0 || $reason === '') {
    http_response_code(400);
    echo json_encode(['error' => 'restaurant_id и reason обязательны']);
    exit;
}

$userId = getUserIdFromBearer(); // может быть null (гость)

$stmt = $pdo->prepare("
    INSERT INTO restaurant_reports (restaurant_id, user_id, reason, comment)
    VALUES (?, ?, ?, ?)
");

$stmt->execute([
    $restaurantId,
    $userId,
    $reason,
    $comment
]);

echo json_encode(['success' => true]);
