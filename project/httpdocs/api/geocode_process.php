<?php
/**
 * Обработка геокодирования одного ресторана
 */
header('Content-Type: application/json; charset=utf-8');
session_start();
// Simple per-session rate limit: max 10 geocode requests per 5 minutes
$_SESSION['geocode_counts'] = $_SESSION['geocode_counts'] ?? [];
$now = time();
// purge old timestamps
$_SESSION['geocode_counts'] = array_filter($_SESSION['geocode_counts'], function($ts) use ($now){ return ($now - $ts) < 300; });
if (count($_SESSION['geocode_counts']) >= 10) {
    http_response_code(429);
    echo json_encode(['success' => false, 'error' => 'Rate limit exceeded']);
    exit;
}
$_SESSION['geocode_counts'][] = $now;
require __DIR__ . '/config.php';

$GOOGLE_API_KEY = getenv('GOOGLE_MAPS_API_KEY') ?: '';

// Простейшая защита: только авторизованные пользователи
if (!isset($_SESSION['user_id']) || !is_numeric($_SESSION['user_id'])) {
    http_response_code(401);
    echo json_encode(['success' => false, 'error' => 'Unauthorized']);
    exit;
}

if (!isset($pdo) || !($pdo instanceof PDO)) {
    echo json_encode(['success' => false, 'error' => 'DB connection not configured']);
    exit;
}

// Получаем JSON из тела запроса
$input = json_decode(file_get_contents('php://input'), true);

if (!isset($input['restaurant'])) {
    echo json_encode(['success' => false, 'error' => 'No restaurant data']);
    exit;
}

$restaurant = $input['restaurant'];

try {
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    
    // Добавляем ", Алматы" если не указан город
    $address = $restaurant['address'];
    if (stripos($address, 'алматы') === false && stripos($address, 'almaty') === false) {
        $address .= ', Алматы, Казахстан';
    }
    
    // Запрос к Google Geocoding API
    if ($GOOGLE_API_KEY === '') {
        echo json_encode(['success' => false, 'error' => 'Missing GOOGLE_MAPS_API_KEY']);
        exit;
    }

    $url = 'https://maps.googleapis.com/maps/api/geocode/json?' . http_build_query([
        'address' => $address,
        'key' => $GOOGLE_API_KEY,
        'language' => 'ru'
    ]);
    
    $response = @file_get_contents($url);
    
    if ($response === false) {
        echo json_encode(['success' => false, 'error' => 'API request failed']);
        exit;
    }
    
    $data = json_decode($response, true);
    
    if ($data['status'] === 'OK' && !empty($data['results'][0]['geometry']['location'])) {
        $location = $data['results'][0]['geometry']['location'];
        $lat = $location['lat'];
        $lng = $location['lng'];
        
        // Обновляем координаты в базе
        $updateStmt = $pdo->prepare("
            UPDATE restaurants 
            SET latitude = :lat, longitude = :lng 
            WHERE id = :id
        ");
        
        $updateStmt->execute([
            ':lat' => $lat,
            ':lng' => $lng,
            ':id' => $restaurant['id']
        ]);
        
        echo json_encode([
            'success' => true,
            'lat' => $lat,
            'lng' => $lng
        ], JSON_UNESCAPED_UNICODE);
    } else {
        echo json_encode([
            'success' => false,
            'error' => 'Geocoding failed: ' . $data['status']
        ], JSON_UNESCAPED_UNICODE);
    }
    
} catch (PDOException $e) {
    echo json_encode([
        'success' => false,
        'error' => 'Database error: ' . $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
