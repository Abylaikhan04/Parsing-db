<?php
// /api/bus_route_calculation.php
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

error_reporting(E_ALL);
ini_set('display_errors', 0);
ini_set('log_errors', 1);

// Ensure we always return JSON (even on fatal errors before try/catch).
ob_start();
set_error_handler(function ($severity, $message, $file, $line) {
    // Respect error_reporting; ignore suppressed errors.
    if (!(error_reporting() & $severity)) {
        return false;
    }
    throw new ErrorException($message, 0, $severity, $file, $line);
});

register_shutdown_function(function () {
    $err = error_get_last();
    if (!$err) return;

    $fatalTypes = [E_ERROR, E_PARSE, E_CORE_ERROR, E_COMPILE_ERROR, E_USER_ERROR];
    if (!in_array($err['type'], $fatalTypes, true)) return;

    while (ob_get_level() > 0) {
        ob_end_clean();
    }
    if (!headers_sent()) {
        http_response_code(500);
        header('Content-Type: application/json; charset=utf-8');
    }
    echo json_encode([
        'error' => 'fatal_error',
        'message' => $err['message'] ?? 'Fatal error',
        'file' => isset($err['file']) ? basename((string)$err['file']) : null,
        'line' => $err['line'] ?? null,
    ], JSON_UNESCAPED_UNICODE);
});

require __DIR__ . '/config.php';
require_once __DIR__ . '/_lang.php';
require_once __DIR__ . '/_texts.php';

// ✅ Определяем язык запроса
$lang = getLang();

if (!$pdo) {
    http_response_code(500);
    echo json_encode([
        'error' => 'db_connection_failed',
        'message' => $DB_CONNECT_ERROR ?? 'Database connection failed',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// Получаем параметры
$userLat = floatval($_GET['user_lat'] ?? 0);
$userLng = floatval($_GET['user_lng'] ?? 0);
$destLat = floatval($_GET['dest_lat'] ?? 0);
$destLng = floatval($_GET['dest_lng'] ?? 0);

if (!$userLat || !$userLng || !$destLat || !$destLng) {
    http_response_code(400);
    echo json_encode([
        'error' => 'missing_coordinates',
        'message' => 'Необходимо указать координаты начала и конца маршрута'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

function detectRouteDataSchema(PDO $pdo): array {
    $cols = [];
    $stmt = $pdo->query("SHOW COLUMNS FROM `route_data`");
    while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
        if (!empty($row['Field'])) {
            $cols[$row['Field']] = true;
        }
    }

    $orderCol = isset($cols['point_order']) ? 'point_order' : (isset($cols['stop_index']) ? 'stop_index' : null);
    $hasStopName = isset($cols['stop_name']);
    $hasSourceFile = isset($cols['source_file']);

    return [
        'orderCol' => $orderCol,
        'hasStopName' => $hasStopName,
        'hasSourceFile' => $hasSourceFile,
    ];
}

function fallbackStopName(int $order, string $lang): string {
    if ($lang === 'en') return 'Stop ' . $order;
    if ($lang === 'kk') return 'Аялдама ' . $order;
    return 'Остановка ' . $order;
}

try {
    // Проверяем существование таблицы route_data
    $checkTable = $pdo->query("SHOW TABLES LIKE 'route_data'");
    if ($checkTable->rowCount() === 0) {
        echo json_encode([
            'error' => 'table_not_found',
            'message' => 'Таблица route_data не существует. Пожалуйста, создайте таблицу и загрузите данные автобусных маршрутов.',
            'direct_routes' => [],
            'routes_with_transfers' => []
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Проверяем есть ли данные в таблице
    $checkData = $pdo->query("SELECT COUNT(*) as count FROM route_data");
    $dataCount = $checkData->fetch(PDO::FETCH_ASSOC);
    if ($dataCount['count'] == 0) {
        echo json_encode([
            'error' => 'no_data',
            'message' => 'Таблица route_data пуста. Пожалуйста, загрузите данные автобусных маршрутов Алматы.',
            'direct_routes' => [],
            'routes_with_transfers' => []
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Функция для вычисления расстояния между двумя точками (в км)
    function distance($lat1, $lng1, $lat2, $lng2) {
        $earthRadius = 6371;
        $dLat = deg2rad($lat2 - $lat1);
        $dLng = deg2rad($lng2 - $lng1);
        $a = sin($dLat/2) * sin($dLat/2) +
             cos(deg2rad($lat1)) * cos(deg2rad($lat2)) *
             sin($dLng/2) * sin($dLng/2);
        $c = 2 * atan2(sqrt($a), sqrt(1-$a));
        return $earthRadius * $c;
    }

    // Функция для нахождения ближайшей точки на маршруте
    function findNearestPoint($lat, $lng, $points) {
        $minDist = PHP_FLOAT_MAX;
        $nearest = null;
        $nearestIndex = -1;

        foreach ($points as $index => $point) {
            $dist = distance($lat, $lng, $point['lat'], $point['lng']);
            if ($dist < $minDist) {
                $minDist = $dist;
                $nearest = $point;
                $nearestIndex = $index;
            }
        }

        return ['point' => $nearest, 'index' => $nearestIndex, 'distance' => $minDist];
    }

    $schema = detectRouteDataSchema($pdo);
    if (!$schema['orderCol']) {
        http_response_code(500);
        echo json_encode([
            'error' => 'schema_error',
            'message' => 'route_data schema missing point_order/stop_index',
            'direct_routes' => [],
            'routes_with_transfers' => [],
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Получаем все маршруты и их точки
    $orderCol = $schema['orderCol'];
    $stopNameSelect = $schema['hasStopName'] ? 'stop_name' : 'NULL AS stop_name';
    $busNumberSelect = $schema['hasSourceFile']
        ? "REPLACE(source_file, '.json', '') as bus_number"
        : "route_id as bus_number";

    $sql = "
        SELECT 
            route_id,
            direction_index,
            `{$orderCol}` AS point_order,
            latitude,
            longitude,
            {$stopNameSelect},
            {$busNumberSelect}
        FROM route_data
        WHERE latitude IS NOT NULL 
        AND longitude IS NOT NULL
        ORDER BY route_id, direction_index, `{$orderCol}`
    ";
    
    $stmt = $pdo->query($sql);
    $allPoints = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Группируем точки по маршрутам и направлениям
    $routes = [];
    foreach ($allPoints as $point) {
        $routeKey = $point['route_id'] . '_' . $point['direction_index'];
        if (!isset($routes[$routeKey])) {
            $routes[$routeKey] = [
                'route_id' => $point['route_id'],
				'bus_number' => $point['bus_number'], // Номер из source_file (1, 29P, 118 и т.д.)
                'direction' => $point['direction_index'],
                'points' => []
            ];
        }

        $order = intval($point['point_order'] ?? 0);
        $stopName = $point['stop_name'] ?? null;
        if (!$stopName || trim((string)$stopName) === '') {
            $stopName = fallbackStopName($order, $lang);
        }
        $routes[$routeKey]['points'][] = [
            'lat' => floatval($point['latitude']),
            'lng' => floatval($point['longitude']),
            'stop_name' => $stopName,
            'index' => $order
        ];
    }

    // Ищем маршруты, которые проходят рядом с начальной и конечной точками
	$MAX_WALK_DISTANCE = 0.75; // максимальное расстояние пешком до остановки (км) - увеличено до 750м
    $possibleRoutes = [];

    foreach ($routes as $routeKey => $route) {
        $nearStart = findNearestPoint($userLat, $userLng, $route['points']);
        $nearEnd = findNearestPoint($destLat, $destLng, $route['points']);

        // Проверяем, что обе точки достижимы пешком
        if ($nearStart['distance'] <= $MAX_WALK_DISTANCE && 
            $nearEnd['distance'] <= $MAX_WALK_DISTANCE &&
            $nearStart['index'] < $nearEnd['index']) { // убеждаемся что едем в правильном направлении
            
            $possibleRoutes[] = [
                'route_id' => $route['route_id'],
				'bus_number' => $route['bus_number'], // Номер автобуса (1, 29P, 118)
                'direction' => $route['direction'],
                'start_stop' => $nearStart['point'],
                'end_stop' => $nearEnd['point'],
                'walk_to_start' => $nearStart['distance'],
                'walk_from_end' => $nearEnd['distance'],
                'start_index' => $nearStart['index'],
                'end_index' => $nearEnd['index'],
                'stops_count' => $nearEnd['index'] - $nearStart['index'] + 1,
                'route_points' => array_slice($route['points'], $nearStart['index'], $nearEnd['index'] - $nearStart['index'] + 1)
            ];
        }
    }

    // Если прямой маршрут не найден, ищем маршруты с пересадками
    $routesWithTransfers = [];
    
    if (count($possibleRoutes) === 0) {
        // Ищем маршруты с одной пересадкой
        foreach ($routes as $routeKey1 => $route1) {
            $nearStart = findNearestPoint($userLat, $userLng, $route1['points']);
            
            if ($nearStart['distance'] > $MAX_WALK_DISTANCE) continue;

            foreach ($routes as $routeKey2 => $route2) {
                if ($routeKey1 === $routeKey2) continue;
                
                $nearEnd = findNearestPoint($destLat, $destLng, $route2['points']);
                
                if ($nearEnd['distance'] > $MAX_WALK_DISTANCE) continue;

                // Ищем точку пересечения маршрутов
                foreach ($route1['points'] as $idx1 => $point1) {
                    if ($idx1 < $nearStart['index']) continue;
                    
                    foreach ($route2['points'] as $idx2 => $point2) {
                        if ($idx2 >= $nearEnd['index']) continue;
                        
                        $transferDist = distance($point1['lat'], $point1['lng'], $point2['lat'], $point2['lng']);
                        
                        if ($transferDist <= 0.3) { // 300 метров между остановками для пересадки
                            $routesWithTransfers[] = [
                                'type' => 'transfer',
                                'segments' => [
                                    [
                                        'route_id' => $route1['route_id'],
										'bus_number' => $route1['bus_number'], // Номер первого автобуса
                                        'direction' => $route1['direction'],
                                        'start_stop' => $nearStart['point'],
                                        'end_stop' => $point1,
                                        'walk_to_start' => $nearStart['distance'],
                                        'start_index' => $nearStart['index'],
                                        'end_index' => $idx1,
                                        'route_points' => array_slice($route1['points'], $nearStart['index'], $idx1 - $nearStart['index'] + 1)
                                    ],
                                    [
                                        'route_id' => $route2['route_id'],
										'bus_number' => $route2['bus_number'], // Номер второго автобуса
                                        'direction' => $route2['direction'],
                                        'start_stop' => $point2,
                                        'end_stop' => $nearEnd['point'],
                                        'walk_from_end' => $nearEnd['distance'],
                                        'start_index' => $idx2,
                                        'end_index' => $nearEnd['index'],
                                        'route_points' => array_slice($route2['points'], $idx2, $nearEnd['index'] - $idx2 + 1)
                                    ]
                                ],
                                'transfer_distance' => $transferDist,
                                'total_stops' => ($idx1 - $nearStart['index']) + ($nearEnd['index'] - $idx2) + 2
                            ];
                        }
                    }
                }
            }
        }
    }

    // Сортируем результаты
    usort($possibleRoutes, function($a, $b) {
        return $a['stops_count'] - $b['stops_count'];
    });

    usort($routesWithTransfers, function($a, $b) {
        return $a['total_stops'] - $b['total_stops'];
    });

    $result = [
        'direct_routes' => array_slice($possibleRoutes, 0, 5), // топ-5 прямых маршрутов (увеличено)
        'routes_with_transfers' => array_slice($routesWithTransfers, 0, 5), // топ-5 с пересадками (увеличено)
        'user_location' => ['lat' => $userLat, 'lng' => $userLng],
        'destination' => ['lat' => $destLat, 'lng' => $destLng],
        'max_walk_distance' => $MAX_WALK_DISTANCE
    ];

    echo json_encode($result, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);

} catch (PDOException $e) {
    http_response_code(500);
    error_log('[bus_route_calculation.php] DB error: ' . $e->getMessage());
    echo json_encode([
        'error' => 'db_error',
        'message' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
} catch (Throwable $e) {
    http_response_code(500);
    error_log('[bus_route_calculation.php] Fatal error: ' . $e->getMessage());
    echo json_encode([
        'error' => 'server_error',
        'message' => 'Internal server error',
    ], JSON_UNESCAPED_UNICODE);
}
