<?php
header('Content-Type: application/json; charset=utf-8');
require __DIR__ . '/config.php';

// ⚠️ TODO: проверить admin-доступ

$data = json_decode(file_get_contents('php://input'), true);

$reportId = (int)($data['report_id'] ?? 0);
$status   = $data['status'] ?? '';
$comment  = trim($data['admin_comment'] ?? '');

$allowed = ['reviewed', 'fixed', 'rejected'];
if (!$reportId || !in_array($status, $allowed)) {
    http_response_code(400);
    echo json_encode(['error' => 'Invalid data']);
    exit;
}

$stmt = $pdo->prepare("
    UPDATE restaurant_reports
    SET status = ?, admin_comment = ?, reviewed_at = NOW()
    WHERE id = ?
");
$stmt->execute([$status, $comment, $reportId]);

echo json_encode(['success' => true]);
