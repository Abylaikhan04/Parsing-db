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
$bookingId = (int)($data['booking_id'] ?? 0);
$rating = (int)($data['rating'] ?? 0);
$comment = trim($data['comment'] ?? '');

if ($bookingId <= 0 || $rating < 1 || $rating > 5) {
  http_response_code(400);
  echo json_encode(['error' => 'Invalid data']);
  exit;
}

// Проверка: бронь завершена и без отзыва
$stmt = $pdo->prepare("
  SELECT id FROM bookings
  WHERE id = ? AND user_id = ? AND status = 'completed' AND review_id IS NULL
");
$stmt->execute([$bookingId, $userId]);

if (!$stmt->fetch()) {
  http_response_code(403);
  echo json_encode(['error' => 'Review not allowed']);
  exit;
}

$pdo->beginTransaction();

$pdo->prepare("
  INSERT INTO reviews (user_id, booking_id, rating, comment)
  VALUES (?, ?, ?, ?)
")->execute([$userId, $bookingId, $rating, $comment]);

$reviewId = (int)$pdo->lastInsertId();

$pdo->prepare("
  UPDATE bookings SET review_id = ? WHERE id = ?
")->execute([$reviewId, $bookingId]);

$pdo->commit();

echo json_encode(['success' => true, 'review_id' => $reviewId]);
