<?php
require __DIR__ . '/config.php';
header('Content-Type: application/json');

function userFromBearer(PDO $pdo) {
  $h = getallheaders();
  if (!isset($h['Authorization'])) return null;
  if (!preg_match('/Bearer\s(\d+)/', $h['Authorization'], $m)) return null;

  $stmt = $pdo->prepare("SELECT * FROM users WHERE id=?");
  $stmt->execute([(int)$m[1]]);
  return $stmt->fetch();
}

$user = userFromBearer($pdo);
if (!$user) {
  http_response_code(401);
  echo json_encode(['error'=>'Unauthorized']);
  exit;
}

$data = json_decode(file_get_contents('php://input'), true);

$stmt = $pdo->prepare("
  UPDATE users SET
    notify_push = ?,
    notify_email = ?,
    notify_sms = ?,
    notify_promo = ?,
    notify_nearby = ?
  WHERE id = ?
");

$stmt->execute([
  (int)$data['push'],
  (int)$data['email'],
  (int)$data['sms'],
  (int)$data['promo'],
  (int)$data['nearby'],
  $user['id']
]);

echo json_encode(['success'=>true]);
