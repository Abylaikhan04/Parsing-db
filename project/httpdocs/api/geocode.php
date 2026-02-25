<?php
/**
 * Geocode API Endpoint
 * 
 * Принимает адрес и возвращает координаты (latitude, longitude)
 * Использует Google Geocoding API
 * 
 * GET параметры:
 *   - address: адрес для геокодирования (обязательный)
 * 
 * Возвращает JSON:
 *   { "success": true, "lat": 43.238949, "lng": 76.889709, "formatted_address": "..." }
 *   { "success": false, "error": "описание ошибки" }
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST');
header('Access-Control-Allow-Headers: Content-Type');

// Обработка preflight запросов
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Подключаем конфигурацию
require __DIR__ . '/config.php';

// Получаем Google Maps API ключ
$GOOGLE_API_KEY = getenv('GOOGLE_MAPS_API_KEY') ?: 'AIzaSyDitUr6hnZ3rQNmArkIk2zwUWrtd9l2Dyg';

if (empty($GOOGLE_API_KEY)) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Google Maps API key not configured'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// Получаем адрес из параметров
$address = '';

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    $address = trim($_GET['address'] ?? '');
} elseif ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $input = json_decode(file_get_contents('php://input'), true);
    $address = trim($input['address'] ?? '');
}

// Валидация адреса
if (empty($address)) {
    http_response_code(400);
    echo json_encode([
        'success' => false,
        'error' => 'Address parameter is required'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// Добавляем ", Алматы, Казахстан" если не указан город
if (stripos($address, 'алматы') === false && 
    stripos($address, 'almaty') === false &&
    stripos($address, 'казахстан') === false &&
    stripos($address, 'kazakhstan') === false) {
    $address .= ', Алматы, Казахстан';
}

try {
    // Формируем URL для Google Geocoding API
    $url = 'https://maps.googleapis.com/maps/api/geocode/json?' . http_build_query([
        'address' => $address,
        'key' => $GOOGLE_API_KEY,
        'language' => 'ru',
        'region' => 'kz'
    ]);
    
    // Выполняем запрос к API
    $context = stream_context_create([
        'http' => [
            'timeout' => 10,
            'ignore_errors' => true
        ]
    ]);
    
    $response = @file_get_contents($url, false, $context);
    
    if ($response === false) {
        throw new Exception('Failed to connect to Google Geocoding API');
    }
    
    $data = json_decode($response, true);
    
    if (!isset($data['status'])) {
        throw new Exception('Invalid API response format');
    }
    
    // Обработка результата
    switch ($data['status']) {
        case 'OK':
            if (!empty($data['results'][0]['geometry']['location'])) {
                $location = $data['results'][0]['geometry']['location'];
                $formatted_address = $data['results'][0]['formatted_address'] ?? $address;
                
                echo json_encode([
                    'success' => true,
                    'lat' => $location['lat'],
                    'lng' => $location['lng'],
                    'formatted_address' => $formatted_address,
                    'place_id' => $data['results'][0]['place_id'] ?? null
                ], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
            } else {
                throw new Exception('No location data in API response');
            }
            break;
            
        case 'ZERO_RESULTS':
            http_response_code(404);
            echo json_encode([
                'success' => false,
                'error' => 'Адрес не найден. Проверьте правильность написания.'
            ], JSON_UNESCAPED_UNICODE);
            break;
            
        case 'OVER_QUERY_LIMIT':
            http_response_code(429);
            echo json_encode([
                'success' => false,
                'error' => 'Превышен лимит запросов к API. Попробуйте позже.'
            ], JSON_UNESCAPED_UNICODE);
            break;
            
        case 'REQUEST_DENIED':
            http_response_code(403);
            echo json_encode([
                'success' => false,
                'error' => 'API key invalid or API not enabled'
            ], JSON_UNESCAPED_UNICODE);
            break;
            
        case 'INVALID_REQUEST':
            http_response_code(400);
            echo json_encode([
                'success' => false,
                'error' => 'Некорректный адрес'
            ], JSON_UNESCAPED_UNICODE);
            break;
            
        default:
            throw new Exception('Geocoding failed: ' . $data['status']);
    }
    
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
