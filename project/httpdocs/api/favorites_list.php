<?php
// favorites_list.php — вернуть список ID избранных ресторанов текущего пользователя

header('Content-Type: application/json; charset=utf-8');

// CORS: echo origin and allow credentials so cookies are sent with fetch({credentials:'include'})
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

try {
    session_start();

    // Если пользователь не авторизован — вернём пустой список (гость)
    if (!isset($_SESSION['user_id'])) {
        echo json_encode(['restaurant_ids' => []], JSON_UNESCAPED_UNICODE);
        exit;
    }

    require __DIR__ . '/config.php';

    if (!isset($pdo) || !($pdo instanceof PDO)) {
        http_response_code(200);
        echo json_encode([
            'restaurant_ids' => [],
            'warning' => 'DB unavailable',
            'details' => isset($DB_CONNECT_ERROR) ? $DB_CONNECT_ERROR : null,
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $userId = (int)$_SESSION['user_id'];

$sql = "SELECT restaurant_id FROM user_favorites WHERE user_id = :uid";

try {
    $stmt = $pdo->prepare($sql);
    $stmt->execute([':uid' => $userId]);
    $rows = $stmt->fetchAll(PDO::FETCH_COLUMN);
    
    echo json_encode([
        'restaurant_ids' => array_map('intval', $rows),
    ], JSON_UNESCAPED_UNICODE);
    } catch (PDOException $e) {
        http_response_code(500);
        echo json_encode([
            'error'   => 'DB query failed',
            'details' => $e->getMessage(),
        ], JSON_UNESCAPED_UNICODE);
    }
} catch (Exception $e) {
    // Debug info for troubleshooting — remove or simplify in production
    http_response_code(500);
    echo json_encode([
        'error' => 'Server error',
        'details' => $e->getMessage(),
        'file' => $e->getFile(),
        'line' => $e->getLine(),
        'trace' => $e->getTraceAsString(),
    ], JSON_UNESCAPED_UNICODE);
}
