<?php
require __DIR__ . '/config.php';

try {

    $headers = getallheaders();
    if (!isset($headers['Authorization'])) {
        http_response_code(401);
        echo json_encode(['error' => 'No Authorization header']);
        exit;
    }

    if (!preg_match('/Bearer\s(\d+)/', $headers['Authorization'], $m)) {
        http_response_code(401);
        echo json_encode(['error' => 'Invalid Bearer token']);
        exit;
    }

    $userId = (int)$m[1];

    $data = json_decode(file_get_contents('php://input'), true);
    if (!$data || empty($data['title'])) {
        http_response_code(400);
        echo json_encode(['error' => 'List title required']);
        exit;
    }

    $stmt = $pdo->prepare("INSERT INTO lists (title, created_at) VALUES (?, NOW())");
    $stmt->execute([$data['title']]);

    $listId = $pdo->lastInsertId();

    $stmt = $pdo->prepare("INSERT INTO user_lists (user_id, list_id) VALUES (?, ?)");
    $stmt->execute([$userId, $listId]);

    echo json_encode([
        'success' => true,
        'list_id' => $listId
    ]);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => $e->getMessage()
    ]);
}
