<?php
require __DIR__ . '/config.php';
header('Content-Type: application/json');

$headers = getallheaders();
if (!preg_match('/Bearer\s(\d+)/', $headers['Authorization'] ?? '', $m)) {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

$userId = (int)$m[1];
$data = json_decode(file_get_contents('php://input'), true);
$token = $data['fcm_token'] ?? '';

$stmt = $pdo->prepare("UPDATE users SET fcm_token = ? WHERE id = ?");
$stmt->execute([$token, $userId]);

echo json_encode(['success' => true]);
