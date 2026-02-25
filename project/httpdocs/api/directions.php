<?php
// /api/directions.php
header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/../config.php'; // тут должен быть GOOGLE_DIRECTIONS_KEY

$from = isset($_GET['from']) ? trim($_GET['from']) : null; // "lat,lng"
$to   = isset($_GET['to'])   ? trim($_GET['to'])   : null;
$mode = isset($_GET['mode']) ? trim($_GET['mode']) : 'driving'; // driving | transit

if (!$from || !$to) {
    http_response_code(400);
    echo json_encode(['error' => 'missing_from_or_to'], JSON_UNESCAPED_UNICODE);
    exit;
}

if (!in_array($mode, ['driving', 'transit'], true)) {
    $mode = 'driving';
}

$baseUrl = 'https://maps.googleapis.com/maps/api/directions/json';

$params = [
    'origin'      => $from,
    'destination' => $to,
    'mode'        => $mode,
    'language'    => 'ru',
    'region'      => 'kz',
    'key'         => GOOGLE_DIRECTIONS_KEY,
];

// для автобуса просим именно общественный транспорт
if ($mode === 'transit') {
    $params['transit_mode'] = 'bus';
}

$url = $baseUrl . '?' . http_build_query($params);

$json = file_get_contents($url);
if ($json === false) {
    http_response_code(502);
    echo json_encode(['error' => 'google_request_failed'], JSON_UNESCAPED_UNICODE);
    exit;
}

$data = json_decode($json, true);

$status = $data['status'] ?? 'UNKNOWN';
if ($status !== 'OK') {
    echo json_encode([
        'error'  => 'google_status_' . $status,
        'status' => $status,
        'message'=> $data['error_message'] ?? null,
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$route = $data['routes'][0];
$leg   = $route['legs'][0];

$result = [
    'mode'          => $mode,
    'distance_text' => $leg['distance']['text'] ?? null,
    'duration_text' => $leg['duration']['text'] ?? null,
];

// если режим "машина" — просто отдаём общую инфу
if ($mode === 'driving') {
    $result['summary'] = $route['summary'] ?? '';
    echo json_encode($result, JSON_UNESCAPED_UNICODE);
    exit;
}

// ниже — логика для автобуса (transit)
$steps   = $leg['steps'] ?? [];
$segments = [];
$totalStops = 0;

foreach ($steps as $step) {
    if (($step['travel_mode'] ?? '') !== 'TRANSIT') {
        continue;
    }

    $td = $step['transit_details'] ?? null;
    if (!$td) continue;

    $line  = $td['line'] ?? [];
    $vehicle = $line['vehicle'] ?? [];

    $numStops = $td['num_stops'] ?? 0;
    $totalStops += $numStops;

    $segments[] = [
        'vehicle_type'   => $vehicle['type'] ?? 'BUS',
        'line_short'     => $line['short_name'] ?? null,
        'line_name'      => $line['name'] ?? null,
        'num_stops'      => $numStops,
        'departure_stop' => $td['departure_stop']['name'] ?? null,
        'arrival_stop'   => $td['arrival_stop']['name'] ?? null,
    ];
}

$result['segments']     = $segments;
$result['transfers']    = max(count($segments) - 1, 0);
$result['total_stops']  = $totalStops;

echo json_encode($result, JSON_UNESCAPED_UNICODE);
