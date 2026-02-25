<?php
header('Content-Type: application/json; charset=utf-8');
require __DIR__ . '/config.php';

function getUserId() {
    $headers = getallheaders();
    if (empty($headers['Authorization'])) return null;
    if (!preg_match('/Bearer\s(\d+)/', $headers['Authorization'], $m)) return null;
    return (int)$m[1];
}

$userId = getUserId();
if (!$userId) {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

// промокод = FOOD + user_id
$promoCode = 'FOOD' . $userId;

// статистика
$stmt = $pdo->prepare("
    SELECT 
        COUNT(*) as invited_count,
        SUM(CASE WHEN is_rewarded = 1 THEN bonus ELSE 0 END) as bonus_earned
    FROM referrals
    WHERE inviter_id = ?
");
$stmt->execute([$userId]);
$stats = $stmt->fetch();

echo json_encode([
    'success' => true,
    'promo_code' => $promoCode,
    'invited_count' => (int)$stats['invited_count'],
    'bonus_earned' => (int)($stats['bonus_earned'] ?? 0),
]);
