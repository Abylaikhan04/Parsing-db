<?php
// favorites_toggle.php — добавить / убрать ресторан из избранного (toggle)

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

    if (!isset($_SESSION['user_id'])) {
        http_response_code(401);
        echo json_encode(['error' => 'Unauthorized'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    require __DIR__ . '/config.php';

    $input = json_decode(file_get_contents('php://input'), true);
    $restaurantId = isset($input['restaurant_id']) ? (int)$input['restaurant_id'] : 0;

    if ($restaurantId <= 0) {
        http_response_code(400);
        echo json_encode(['error' => 'Invalid restaurant_id'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $userId = (int)$_SESSION['user_id'];

    try {
        // Есть ли уже в избранном?
        $check = $pdo->prepare("
            SELECT id FROM user_favorites
            WHERE user_id = :uid AND restaurant_id = :rid
            LIMIT 1
        ");
        $check->execute([
            ':uid' => $userId,
            ':rid' => $restaurantId,
        ]);
        $exists = $check->fetchColumn();

        if ($exists) {
            // Удаляем из избранного
            $del = $pdo->prepare("
                DELETE FROM user_favorites
                WHERE user_id = :uid AND restaurant_id = :rid
            ");
            $del->execute([
                ':uid' => $userId,
                ':rid' => $restaurantId,
            ]);

            echo json_encode([
                'status'         => 'removed',
                'restaurant_id'  => $restaurantId,
            ], JSON_UNESCAPED_UNICODE);
        } else {
            // Добавляем
            $ins = $pdo->prepare("
                INSERT INTO user_favorites (user_id, restaurant_id)
                VALUES (:uid, :rid)
            ");
            $ins->execute([
                ':uid' => $userId,
                ':rid' => $restaurantId,
            ]);

            echo json_encode([
                'status'         => 'added',
                'restaurant_id'  => $restaurantId,
            ], JSON_UNESCAPED_UNICODE);
        }

    } catch (PDOException $e) {
        http_response_code(500);
        echo json_encode([
            'error'   => 'DB error',
            'details' => $e->getMessage(),
        ], JSON_UNESCAPED_UNICODE);
    }

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'Server error',
        'details' => $e->getMessage(),
        'file' => $e->getFile(),
        'line' => $e->getLine(),
        'trace' => $e->getTraceAsString(),
    ], JSON_UNESCAPED_UNICODE);
}
