<?php
header('Content-Type: application/json; charset=utf-8');
require __DIR__ . '/config.php';

/**
 * Авторизация по Bearer userId
 */
$headers = getallheaders();
if (!preg_match('/Bearer\s(\d+)/', $headers['Authorization'] ?? '', $m)) {
    http_response_code(401);
    echo json_encode(['error' => 'Unauthorized']);
    exit;
}

$userId = (int)$m[1];
$data = json_decode(file_get_contents('php://input'), true);
$bookingId = (int)($data['booking_id'] ?? 0);

if ($bookingId <= 0) {
    http_response_code(400);
    echo json_encode(['error' => 'booking_id required']);
    exit;
}

/**
 * Проверяем, что бронь принадлежит пользователю
 */
$stmt = $pdo->prepare("
    SELECT id, status 
    FROM bookings 
    WHERE id = ? AND user_id = ?
");
$stmt->execute([$bookingId, $userId]);
$booking = $stmt->fetch();

if (!$booking) {
    http_response_code(404);
    echo json_encode(['error' => 'Booking not found']);
    exit;
}

if ($booking['status'] === 'cancelled') {
    echo json_encode(['success' => true, 'status' => 'already_cancelled']);
    exit;
}

/**
 * Отмена
 */
$update = $pdo->prepare("
    UPDATE bookings 
    SET status = 'cancelled' 
    WHERE id = ?
");
$update->execute([$bookingId]);

echo json_encode([
    'success' => true,
    'booking_id' => $bookingId,
    'status' => 'cancelled'
]);
