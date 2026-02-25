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

$listId = isset($_GET['id']) ? (int)$_GET['id'] : null;

// 🔹 ОДИН СПИСОК
if ($listId) {
    $stmt = $pdo->prepare("
        SELECT * FROM lists
        WHERE id = ? AND (owner_id = ? OR is_shared = 1)
    ");
    $stmt->execute([$listId, $user['id']]);
    $list = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$list) {
        http_response_code(404);
        echo json_encode(['error' => 'List not found']);
        exit;
    }

    $rStmt = $pdo->prepare("
        SELECT r.*
        FROM list_restaurants lr
        JOIN restaurants r ON r.id = lr.restaurant_id
        WHERE lr.list_id = ?
    ");
    $rStmt->execute([$listId]);

    $list['restaurants'] = $rStmt->fetchAll(PDO::FETCH_ASSOC);

    echo json_encode(['success' => true, 'list' => $list]);
    exit;
}

// 🔹 ВСЕ СПИСКИ ПОЛЬЗОВАТЕЛЯ
$stmt = $pdo->prepare("
    SELECT * FROM lists
    WHERE owner_id = ?
    ORDER BY created_at DESC
");
$stmt->execute([$user['id']]);

echo json_encode([
    'success' => true,
    'lists' => $stmt->fetchAll(PDO::FETCH_ASSOC)
]);
