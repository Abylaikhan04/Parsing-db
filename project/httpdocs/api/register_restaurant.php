<?php
// register_restaurant.php — сохраняет новое заведение в таблицу restaurants при регистрации
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Methods: POST');

session_start();
if (!isset($_SESSION['user_id'])) {
    http_response_code(401);
    echo json_encode([
        'success' => false,
        'message' => 'Unauthorized'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

require __DIR__ . '/config.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode([
        'success' => false,
        'message' => 'Method not allowed. Use POST.',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// Читаем JSON из тела запроса
$raw = file_get_contents('php://input');
$data = json_decode($raw, true);

if (!is_array($data)) {
    http_response_code(400);
    echo json_encode([
        'success' => false,
        'message' => 'Invalid JSON payload',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// Поля, которые фронт присылает (для себя, в БД часть из них пока не пишем)
$restaurantName = trim($data['restaurant_name'] ?? '');
$restaurantType = trim($data['restaurant_type'] ?? '');
$address        = trim($data['address'] ?? '');
$phone          = trim($data['phone'] ?? '');
$ownerName      = trim($data['owner_name'] ?? '');
$bin            = trim($data['bin'] ?? '');
$email          = trim($data['email'] ?? '');

// Простая валидация
if ($restaurantName === '') {
    http_response_code(400);
    echo json_encode([
        'success' => false,
        'message' => 'Не указано название заведения',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // Геокодирование адреса если он указан
    $latitude = null;
    $longitude = null;
    
    if ($address !== '') {
        try {
            // Получаем Google API ключ
            $GOOGLE_API_KEY = getenv('GOOGLE_MAPS_API_KEY') ?: 'AIzaSyDitUr6hnZ3rQNmArkIk2zwUWrtd9l2Dyg';
            
            if (!empty($GOOGLE_API_KEY)) {
                // Добавляем город если не указан
                $geocodeAddress = $address;
                if (stripos($geocodeAddress, 'алматы') === false && 
                    stripos($geocodeAddress, 'almaty') === false) {
                    $geocodeAddress .= ', Алматы, Казахстан';
                }
                
                // Запрос к Google Geocoding API
                $url = 'https://maps.googleapis.com/maps/api/geocode/json?' . http_build_query([
                    'address' => $geocodeAddress,
                    'key' => $GOOGLE_API_KEY,
                    'language' => 'ru',
                    'region' => 'kz'
                ]);
                
                $context = stream_context_create([
                    'http' => ['timeout' => 5]
                ]);
                
                $response = @file_get_contents($url, false, $context);
                
                if ($response !== false) {
                    $geocodeData = json_decode($response, true);
                    
                    if ($geocodeData['status'] === 'OK' && 
                        !empty($geocodeData['results'][0]['geometry']['location'])) {
                        $location = $geocodeData['results'][0]['geometry']['location'];
                        $latitude = $location['lat'];
                        $longitude = $location['lng'];
                    }
                }
            }
        } catch (Exception $e) {
            // Геокодирование не критично - продолжаем без координат
            error_log('Geocoding failed: ' . $e->getMessage());
        }
    }
    
    // Вставляем поля в таблицу `restaurants`
    // Поля: id, name, owner_name, address, phone, bin, type, cuisines, rating, 
    //       avg_price_auto, avg_price_manual, avg_price_source, latitude, longitude, created_at
    $stmt = $pdo->prepare(
        'INSERT INTO restaurants (name, owner_name, address, phone, bin, type, latitude, longitude)
         VALUES (:name, :owner_name, :address, :phone, :bin, :type, :latitude, :longitude)'
    );

    $stmt->execute([
        ':name'       => $restaurantName,
        ':owner_name' => $ownerName !== '' ? $ownerName : null,
        ':address'    => $address !== '' ? $address : null,
        ':phone'      => $phone !== '' ? $phone : null,
        ':bin'        => $bin !== '' ? $bin : null,
        ':type'       => $restaurantType !== '' ? $restaurantType : null,
        ':latitude'   => $latitude,
        ':longitude'  => $longitude,
    ]);

    $restaurantId = (int)$pdo->lastInsertId();

    echo json_encode([
        'success'        => true,
        'restaurant_id'  => $restaurantId,
        'message'        => 'Restaurant saved successfully',
        'restaurant_data' => [
            'name'       => $restaurantName,
            'owner_name' => $ownerName,
            'address'    => $address,
            'phone'      => $phone,
            'bin'        => $bin,
            'type'       => $restaurantType,
            'latitude'   => $latitude,
            'longitude'  => $longitude,
        ],
        'user_id'        => (int)$_SESSION['user_id'],
        'geocoded'       => ($latitude !== null && $longitude !== null),
        'geocode_status' => ($latitude !== null && $longitude !== null) 
            ? 'Координаты успешно получены' 
            : 'Координаты не удалось получить (сохранено без координат)'
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'message' => 'DB query failed',
        'error'   => $e->getMessage(), // если что — увидим в Response вкладке
    ], JSON_UNESCAPED_UNICODE);
}
