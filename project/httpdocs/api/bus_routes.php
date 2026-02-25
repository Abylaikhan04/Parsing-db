<?php
// /api/bus_routes.php
header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/config.php'; // БД route_data

try {
    // DISTINCT route_id + bus_number из source_file + сколько направлений
    $sql = "
        SELECT 
            route_id, 
            REPLACE(MIN(source_file), '.json', '') AS bus_number,
            COUNT(DISTINCT direction_index) AS directions
        FROM route_data
        GROUP BY route_id
        ORDER BY route_id
    ";
    $stmt = $pdo->query($sql);
    $routes = $stmt->fetchAll(PDO::FETCH_ASSOC);

    echo json_encode($routes, JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'db_error',
        'message' => $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE);
}
