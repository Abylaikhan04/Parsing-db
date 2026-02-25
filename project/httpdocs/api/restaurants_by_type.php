<?php
// api/restaurants_by_type.php
header('Content-Type: application/json');

require_once __DIR__ . '/config.php';

if (!isset($pdo)) {
    http_response_code(500);
    echo json_encode(['error' => 'Database connection not available']);
    exit;
}


if (!isset($_GET['type'])) {
    http_response_code(400);
    echo json_encode(['error' => 'Type parameter is required']);
    exit;
}

$type = $_GET['type'];

try {
    // $pdo is already available from config.php
    $stmt = $pdo->prepare("SELECT id, name, address, cuisines, img_url, type, latitude, longitude, rating FROM restaurants WHERE type = ? ORDER BY name");
    $stmt->execute([$type]);
    
    $restaurants = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    // Добавляем алиас image_url для совместимости с фронтендом
    foreach ($restaurants as &$restaurant) {
        if (isset($restaurant['img_url'])) {
            $restaurant['image_url'] = $restaurant['img_url'];
        }
    }
    unset($restaurant);
    
    echo json_encode($restaurants);
    
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['error' => 'Database error: ' . $e->getMessage()]);
}
?>
