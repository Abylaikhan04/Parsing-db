<?php
/**
 * Исправление координат для ресторанов
 * Находит все рестораны без координат и геокодирует их адреса
 * Использует Nominatim (OpenStreetMap) - бесплатный геокодинг
 * Updated: 2025-12-03
 */

header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/config.php';

if (!isset($pdo) || !($pdo instanceof PDO)) {
    http_response_code(500);
    echo json_encode(['error' => 'DB connection not configured'], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    
    // Параметры
    $action = $_GET['action'] ?? 'check';
    $limit = (int)($_GET['limit'] ?? 10);
    
    if ($action === 'check') {
        // Проверка: сколько ресторанов без координат
        $stmt = $pdo->query("
            SELECT COUNT(*) as count
            FROM restaurants 
            WHERE (latitude IS NULL OR longitude IS NULL) 
            AND address IS NOT NULL 
            AND address != ''
        ");
        
        $result = $stmt->fetch();
        
        echo json_encode([
            'success' => true,
            'action' => 'check',
            'restaurants_without_coordinates' => $result['count'],
            'message' => "Найдено {$result['count']} ресторанов без координат"
        ], JSON_UNESCAPED_UNICODE);
        
    } elseif ($action === 'list') {
        // Список ресторанов без координат
        $stmt = $pdo->prepare("
            SELECT id, name, address 
            FROM restaurants 
            WHERE (latitude IS NULL OR longitude IS NULL) 
            AND address IS NOT NULL 
            AND address != ''
            ORDER BY id ASC
            LIMIT :limit
        ");
        
        $stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
        $stmt->execute();
        $restaurants = $stmt->fetchAll();
        
        echo json_encode([
            'success' => true,
            'action' => 'list',
            'count' => count($restaurants),
            'restaurants' => $restaurants
        ], JSON_UNESCAPED_UNICODE);
        
    } elseif ($action === 'fix') {
        // Исправление координат
        $stmt = $pdo->prepare("
            SELECT id, name, address 
            FROM restaurants 
            WHERE (latitude IS NULL OR longitude IS NULL) 
            AND address IS NOT NULL 
            AND address != ''
            ORDER BY id ASC
            LIMIT :limit
        ");
        
        $stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
        $stmt->execute();
        $restaurants = $stmt->fetchAll();
        
        $results = [];
        $successCount = 0;
        $failCount = 0;
        
        foreach ($restaurants as $restaurant) {
            $address = $restaurant['address'];
            
            // Создаём несколько вариантов адреса для поиска
            $addressVariants = [];
            
            // Вариант 1: Оригинальный адрес с добавлением города
            $geocodeAddress = $address;
            if (stripos($geocodeAddress, 'алматы') === false && 
                stripos($geocodeAddress, 'almaty') === false) {
                $geocodeAddress = $address . ', Алматы, Казахстан';
            }
            $addressVariants[] = $geocodeAddress;
            
            // Вариант 2: Только улица + Алматы (убираем номер дома если не помогло)
            if (preg_match('/([а-яёА-ЯЁa-zA-Z\s]+)[\s,]+\d+/u', $address, $matches)) {
                $addressVariants[] = $matches[1] . ', Алматы, Казахстан';
            }
            
            // Вариант 3: Транслитерация улицы (если кириллица)
            $translitAddress = str_replace(
                ['Жунисова', 'Абая', 'Торайгырова', 'Мирзиоева', 'Радостовца'],
                ['Zhunissova', 'Abay', 'Toraygyrov', 'Mirzioyev', 'Radostovtsa'],
                $address
            );
            if ($translitAddress !== $address) {
                $addressVariants[] = $translitAddress . ', Almaty, Kazakhstan';
            }
            
            $foundCoordinates = false;
            $latitude = null;
            $longitude = null;
            $lastError = null;
            
            // Пробуем все варианты адреса
            foreach ($addressVariants as $tryAddress) {
            
            try {
                // Запрос к Nominatim (OpenStreetMap) - бесплатный геокодинг
                $url = 'https://nominatim.openstreetmap.org/search?' . http_build_query([
                    'q' => $tryAddress,
                    'format' => 'json',
                    'limit' => 1,
                    'addressdetails' => 1,
                    'countrycodes' => 'kz'
                ]);
                
                $context = stream_context_create([
                    'http' => [
                        'timeout' => 10,
                        'header' => 'User-Agent: RESTOR-ONE/1.0 (restor-one.com)\r\n'
                    ]
                ]);
                
                $response = @file_get_contents($url, false, $context);
                
                if ($response === false) {
                    $lastError = 'API request failed';
                    continue;
                }
                
                $data = json_decode($response, true);
                
                if (!empty($data) && isset($data[0]['lat']) && isset($data[0]['lon'])) {
                    $latitude = (float)$data[0]['lat'];
                    $longitude = (float)$data[0]['lon'];
                    $foundCoordinates = true;
                    break; // Нашли координаты, выходим из цикла
                }
                
                // Задержка между попытками (Nominatim требует 1 сек между запросами)
                sleep(1);
                
            } catch (Exception $e) {
                $lastError = $e->getMessage();
            }
            }
            
            // Если нашли координаты, обновляем базу
            if ($foundCoordinates && $latitude && $longitude) {
                try {
                    // Обновляем координаты в базе
                    $updateStmt = $pdo->prepare("
                        UPDATE restaurants 
                        SET latitude = :lat, longitude = :lng 
                        WHERE id = :id
                    ");
                    
                    $updateStmt->execute([
                        ':lat' => $latitude,
                        ':lng' => $longitude,
                        ':id' => $restaurant['id']
                    ]);
                    
                    $successCount++;
                    $results[] = [
                        'id' => $restaurant['id'],
                        'name' => $restaurant['name'],
                        'address' => $address,
                        'status' => 'success',
                        'latitude' => $latitude,
                        'longitude' => $longitude
                    ];
                } catch (Exception $e) {
                    $failCount++;
                    $results[] = [
                        'id' => $restaurant['id'],
                        'name' => $restaurant['name'],
                        'address' => $address,
                        'status' => 'failed',
                        'error' => 'Database update failed: ' . $e->getMessage()
                    ];
                }
            } else {
                $failCount++;
                $results[] = [
                    'id' => $restaurant['id'],
                    'name' => $restaurant['name'],
                    'address' => $address,
                    'status' => 'failed',
                    'error' => $lastError ?: 'No results found for any address variant'
                ];
            }
        }
        
        echo json_encode([
            'success' => true,
            'action' => 'fix',
            'total' => count($restaurants),
            'success_count' => $successCount,
            'fail_count' => $failCount,
            'details' => $results
        ], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
        
    } else {
        echo json_encode([
            'error' => 'Invalid action. Use: check, list, or fix'
        ], JSON_UNESCAPED_UNICODE);
    }
    
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'Database error',
        'message' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
