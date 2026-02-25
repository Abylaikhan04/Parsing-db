<?php
/**
 * Скрипт для геокодирования адресов ресторанов
 * Получает координаты (latitude, longitude) из адресов через Google Maps Geocoding API
 */

session_start();
// Simple rate limit for batch geocoding: max 3 runs per hour per session
$_SESSION['geocode_batch_runs'] = $_SESSION['geocode_batch_runs'] ?? [];
$now = time();
$_SESSION['geocode_batch_runs'] = array_filter($_SESSION['geocode_batch_runs'], function($ts) use ($now){ return ($now - $ts) < 3600; });
if (count($_SESSION['geocode_batch_runs']) >= 3) {
    http_response_code(429);
    echo "Rate limit exceeded\n";
    exit;
}
$_SESSION['geocode_batch_runs'][] = $now;
require __DIR__ . '/config.php';

// Google Maps API ключ из окружения
$GOOGLE_API_KEY = getenv('GOOGLE_MAPS_API_KEY') ?: '';

// Разрешать запуск только авторизованным (например, админам/владельцам)
if (!isset($_SESSION['user_id']) || !is_numeric($_SESSION['user_id'])) {
    http_response_code(401);
    echo "Unauthorized\n";
    exit;
}

if ($GOOGLE_API_KEY === '') {
    echo "Missing GOOGLE_MAPS_API_KEY\n";
    exit;
}

if (!isset($pdo) || !($pdo instanceof PDO)) {
    die("Error: Database connection not configured\n");
}

try {
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    
    // Получаем рестораны без координат, но с адресом
    $stmt = $pdo->query("
        SELECT id, name, address 
        FROM restaurants 
        WHERE (latitude IS NULL OR longitude IS NULL) 
        AND address IS NOT NULL 
        AND address != ''
        ORDER BY id ASC
    ");
    
    $restaurants = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    if (empty($restaurants)) {
        echo "✅ Все рестораны уже имеют координаты!\n";
        exit;
    }
    
    echo "🔍 Найдено " . count($restaurants) . " ресторанов без координат\n\n";
    
    $updated = 0;
    $failed = 0;
    
    foreach ($restaurants as $restaurant) {
        echo "📍 Обрабатываю: {$restaurant['name']} ({$restaurant['address']})\n";
        
        // Добавляем ", Алматы" если не указан город
        $address = $restaurant['address'];
        if (stripos($address, 'алматы') === false && stripos($address, 'almaty') === false) {
            $address .= ', Алматы, Казахстан';
        }
        
        // Запрос к Google Geocoding API
        $url = 'https://maps.googleapis.com/maps/api/geocode/json?' . http_build_query([
            'address' => $address,
            'key' => $GOOGLE_API_KEY,
            'language' => 'ru'
        ]);
        
        $response = @file_get_contents($url);
        
        if ($response === false) {
            echo "   ❌ Ошибка запроса к API\n";
            $failed++;
            sleep(1); // задержка между запросами
            continue;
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
            
            echo "   ✅ Координаты обновлены: {$lat}, {$lng}\n";
            $updated++;
        } else {
            echo "   ❌ Не удалось найти координаты (статус: {$data['status']})\n";
            $failed++;
        }
        
        // Задержка между запросами (Google ограничивает частоту)
        sleep(1);
    }
    
    echo "\n📊 Итого:\n";
    echo "   ✅ Обновлено: {$updated}\n";
    echo "   ❌ Ошибок: {$failed}\n";
    
} catch (PDOException $e) {
    echo "❌ Ошибка базы данных: " . $e->getMessage() . "\n";
}
