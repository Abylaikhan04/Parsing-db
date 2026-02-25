<?php
// /api/bus_route_points.php
header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/config.php';

$routeId   = isset($_GET['route_id']) ? (int)$_GET['route_id'] : 0;
$direction = isset($_GET['direction']) ? (int)$_GET['direction'] : 0;

if ($routeId <= 0) {
    http_response_code(400);
    echo json_encode(['error' => 'missing_route_id'], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    $sql = "
        SELECT 
            latitude, 
            longitude,
            REPLACE(source_file, '.json', '') AS bus_number
        FROM route_data
        WHERE route_id = :route_id
          AND direction_index = :direction
        ORDER BY point_order ASC
    ";
    $stmt = $pdo->prepare($sql);
    $stmt->execute([
        ':route_id' => $routeId,
        ':direction' => $direction,
    ]);
    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);

    if (!$rows) {
        echo json_encode(['error' => 'no_points'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Извлекаем номер автобуса из первой записи
    $busNumber = $rows[0]['bus_number'] ?? $routeId;

    // Преобразуем в формат для Google Maps: [{lat, lng}, ...]
    $points = [];
    foreach ($rows as $r) {
        $points[] = [
            'lat' => (float)$r['latitude'],
            'lng' => (float)$r['longitude'],
        ];
    }

    echo json_encode([
        'route_id'       => $routeId,
        'bus_number'     => $busNumber,
        'direction'      => $direction,
        'points'         => $points,
        'points_count'   => count($points),
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'db_error',
        'message' => $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE);
}
