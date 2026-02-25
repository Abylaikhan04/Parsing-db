<?php
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';

try {
    $stmt = $pdo->query("
        SELECT 
            id,
            name,
            latitude,
            longitude,
            rating
        FROM restaurants
        WHERE latitude IS NOT NULL 
          AND longitude IS NOT NULL
    ");

    $data = $stmt->fetchAll(PDO::FETCH_ASSOC);

    echo json_encode($data, JSON_UNESCAPED_UNICODE);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'Server error',
        'message' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
