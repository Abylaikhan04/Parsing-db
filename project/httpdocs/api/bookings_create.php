<?php
ini_set('display_errors', 1);
error_reporting(E_ALL);

header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/config.php';

/**
 * Получаем пользователя из Authorization: Bearer <user_id>
 */
function getUserFromBearer(PDO $pdo) {
    $headers = getallheaders();
    if (empty($headers['Authorization'])) return null;

    if (!preg_match('/Bearer\s(\d+)/', $headers['Authorization'], $m)) {
        return null;
    }

    $userId = (int)$m[1];
    if ($userId <= 0) return null;

    $stmt = $pdo->prepare("SELECT * FROM users WHERE id = ?");
    $stmt->execute([$userId]);
    return $stmt->fetch(PDO::FETCH_ASSOC);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'Method not allowed']);
    exit;
}

try {
    $user = getUserFromBearer($pdo);
    if (!$user) {
        http_response_code(401);
        echo json_encode(['error' => 'Unauthorized']);
        exit;
    }

    $data = json_decode(file_get_contents('php://input'), true);
    if (!$data) {
        http_response_code(400);
        echo json_encode(['error' => 'Invalid JSON']);
        exit;
    }

    $restaurantId = (int)($data['restaurant_id'] ?? 0);
    $date         = trim($data['date'] ?? '');
    $time         = trim($data['time'] ?? '');
    $guests       = (int)($data['guests'] ?? 0);
    $comment      = trim($data['comment'] ?? '');

    if (!$restaurantId || !$date || !$time || $guests <= 0) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing required fields']);
        exit;
    }

    // статус по умолчанию
    $status = 'pending';

    $stmt = $pdo->prepare("
        INSERT INTO bookings 
        (user_id, restaurant_id, date, time, guests, comment, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, NOW())
    ");

    $stmt->execute([
        $user['id'],
        $restaurantId,
        $date,
        $time,
        $guests,
        $comment,
        $status
    ]);

    $bookingId = (int)$pdo->lastInsertId();

    echo json_encode([
        'success' => true,
        'booking' => [
            'id' => $bookingId,
            'restaurant_id' => $restaurantId,
            'date' => $date,
            'time' => $time,
            'guests' => $guests,
            'status' => $status
        ]
    ], JSON_UNESCAPED_UNICODE);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'Server error',
        'details' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
