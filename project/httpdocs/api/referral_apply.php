<?php
header('Content-Type: application/json; charset=utf-8');
require __DIR__ . '/config.php';

$data = json_decode(file_get_contents('php://input'), true);
$promo = trim($data['promo_code'] ?? '');
$userId = (int)($data['user_id'] ?? 0);

if (!$promo || !$userId) {
    http_response_code(400);
    echo json_encode(['error' => 'Invalid data']);
    exit;
}

// ожидаем формат FOOD{id}
if (!preg_match('/FOOD(\d+)/', $promo, $m)) {
    http_response_code(400);
    echo json_encode(['error' => 'Invalid promo code']);
    exit;
}

$inviterId = (int)$m[1];
if ($inviterId === $userId) {
    http_response_code(400);
    echo json_encode(['error' => 'Cannot invite yourself']);
    exit;
}

// проверка: не был ли уже приглашён
$check = $pdo->prepare("SELECT id FROM referrals WHERE invited_id = ?");
$check->execute([$userId]);
if ($check->fetch()) {
    echo json_encode(['success' => true, 'message' => 'Already applied']);
    exit;
}

// сохраняем
$stmt = $pdo->prepare("
    INSERT INTO referrals (inviter_id, invited_id)
    VALUES (?, ?)
");
$stmt->execute([$inviterId, $userId]);

echo json_encode(['success' => true]);
