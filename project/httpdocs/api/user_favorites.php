<?php
// user_favorites.php - получить полный список избранных ресторанов пользователя

header('Content-Type: application/json; charset=utf-8');

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit;
}

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

function getUserIdFromSessionOrBearer(PDO $pdo): ?int {
    if (session_status() === PHP_SESSION_NONE) {
        session_start();
    }

    $sid = $_SESSION['user_id'] ?? null;
    if (is_numeric($sid) && (int)$sid > 0) {
        return (int)$sid;
    }

    $user = getUserFromBearer($pdo);
    if ($user && isset($user['id']) && (int)$user['id'] > 0) {
        return (int)$user['id'];
    }
    return null;
}

try {
    $input = json_decode(file_get_contents('php://input'), true);
    $authUserId = getUserIdFromSessionOrBearer($pdo);

    if (!$authUserId) {
        http_response_code(401);
        echo json_encode(['success' => false, 'error' => 'Unauthorized'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Backward-compat: if client sends user_id, it must match the authenticated user.
    if (isset($input['user_id']) && (int)$input['user_id'] > 0 && (int)$input['user_id'] !== $authUserId) {
        http_response_code(403);
        echo json_encode(['success' => false, 'error' => 'Forbidden'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Получаем избранные рестораны с полной информацией
    $sql = "SELECT r.id, r.name, r.address, r.latitude, r.longitude, r.rating, r.cuisines
            FROM user_favorites uf
            JOIN restaurants r ON uf.restaurant_id = r.id
            WHERE uf.user_id = ?
            ORDER BY uf.created_at DESC";

    $stmt = $pdo->prepare($sql);
    $stmt->execute([$authUserId]);
    $favorites = $stmt->fetchAll(PDO::FETCH_ASSOC);

    echo json_encode([
        'success' => true,
        'favorites' => $favorites
    ], JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Server error',
        'details' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}