<?php
require 'config.php';

$headers = getallheaders();
if (!preg_match('/Bearer\s(\d+)/', $headers['Authorization'] ?? '', $m)) {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

$userId = (int)$m[1];

$stmt = $pdo->prepare("
    SELECT b.*, r.name AS restaurant_name, r.type AS cuisine
    FROM bookings b
    JOIN restaurants r ON r.id = b.restaurant_id
    WHERE b.user_id = ?
    ORDER BY b.date DESC
");
$stmt->execute([$userId]);

echo json_encode([
    'bookings' => $stmt->fetchAll()
], JSON_UNESCAPED_UNICODE);
