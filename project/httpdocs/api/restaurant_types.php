<?php
// api/restaurant_types.php
header('Content-Type: application/json');

require_once __DIR__ . '/config.php';

if (!isset($pdo)) {
    http_response_code(500);
    echo json_encode(['error' => 'Database connection not available']);
    exit;
}


try {
    // $pdo is already available from config.php
    $stmt = $pdo->query("SELECT DISTINCT type FROM restaurants WHERE type IS NOT NULL AND type != '' ORDER BY type");

    // Возвращаем массив объектов, чтобы на фронтенде было поле type
    $types = $stmt->fetchAll(PDO::FETCH_COLUMN, 0);
    $typesWithKeys = array_map(function($t) {
        return ['type' => $t];
    }, $types);

    echo json_encode($typesWithKeys, JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['error' => 'Database error: ' . $e->getMessage()]);
}
?>
