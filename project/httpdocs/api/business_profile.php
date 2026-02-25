<?php
// API для получения и обновления данных бизнес-профиля
header('Content-Type: application/json');

require_once 'config.php';
require_once __DIR__ . '/auth_helpers.php';

// Разрешаем CORS
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

try {
    if (session_status() === PHP_SESSION_NONE) {
        session_start();
    }

    $authUserId = null;
    if (isset($_SESSION['user_id']) && is_numeric($_SESSION['user_id']) && (int)$_SESSION['user_id'] > 0) {
        $authUserId = (int)$_SESSION['user_id'];
    } else {
        $u = getUserFromBearer($pdo);
        if ($u && isset($u['id']) && (int)$u['id'] > 0) {
            $authUserId = (int)$u['id'];
        }
    }

    if (!$authUserId) {
        http_response_code(401);
        echo json_encode(['success' => false, 'error' => 'Unauthorized']);
        exit;
    }

    $input = json_decode(file_get_contents('php://input'), true);
    
    // Логирование входящего запроса
    error_log("Business Profile API - Входящий запрос: " . print_r($input, true));
    
    // PUT - обновить данные ресторана (ПРОВЕРЯЕМ ПЕРВЫМ!)
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($input['update']) && $input['update'] === true) {
        error_log("UPDATE MODE DETECTED");
        
        $restaurantId = $input['restaurant_id'];
        $userId = $authUserId;
        
        // Проверяем, что пользователь владелец этого ресторана
        $stmt = $pdo->prepare("
            SELECT restaurant_id 
            FROM users 
            WHERE id = ? AND type = 'business'
        ");
        $stmt->execute([$userId]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if (!$user || $user['restaurant_id'] != $restaurantId) {
            echo json_encode([
                'success' => false,
                'error' => 'Доступ запрещён'
            ]);
            exit;
        }
        
        // Обновляем данные ресторана
        $updateFields = [];
        $params = [];
        
        if (isset($input['name'])) {
            $updateFields[] = "name = ?";
            $params[] = $input['name'];
        }
        if (isset($input['owner_name'])) {
            $updateFields[] = "owner_name = ?";
            $params[] = $input['owner_name'];
        }
        if (isset($input['type'])) {
            $updateFields[] = "type = ?";
            $params[] = $input['type'];
        }
        if (isset($input['address'])) {
            $updateFields[] = "address = ?";
            $params[] = $input['address'];
        }
        if (isset($input['phone'])) {
            $updateFields[] = "phone = ?";
            $params[] = $input['phone'];
        }
        if (isset($input['cuisines'])) {
            $updateFields[] = "cuisines = ?";
            $params[] = $input['cuisines'];
        }
        if (isset($input['avg_price_manual'])) {
            $updateFields[] = "avg_price_manual = ?";
            $params[] = $input['avg_price_manual'];
        }
        
        if (count($updateFields) > 0) {
            $params[] = $restaurantId;
            $sql = "UPDATE restaurants SET " . implode(", ", $updateFields) . " WHERE id = ?";
            
            // Логирование SQL запроса
            error_log("SQL: " . $sql);
            error_log("Params: " . print_r($params, true));
            
            $stmt = $pdo->prepare($sql);
            $result = $stmt->execute($params);
            
            error_log("Update result: " . ($result ? 'SUCCESS' : 'FAILED'));
            error_log("Affected rows: " . $stmt->rowCount());
            
            if ($result) {
                // Получаем обновленные данные ресторана
                $stmt = $pdo->prepare("SELECT * FROM restaurants WHERE id = ?");
                $stmt->execute([$restaurantId]);
                $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);
                
                error_log("Updated restaurant data: " . print_r($restaurant, true));
                
                echo json_encode([
                    'success' => true,
                    'message' => 'Данные ресторана обновлены',
                    'restaurant' => $restaurant
                ]);
            } else {
                echo json_encode([
                    'success' => false,
                    'error' => 'Не удалось обновить данные'
                ]);
            }
        } else {
            echo json_encode([
                'success' => false,
                'error' => 'Нет данных для обновления'
            ]);
        }
        exit; // ВАЖНО: выходим после обработки UPDATE
    }
    
    // POST - получить данные ресторана по user_id
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && !isset($input['update'])) {
        $userId = $authUserId;
        
        // Получаем restaurant_id из таблицы users
        $stmt = $pdo->prepare("
            SELECT restaurant_id, name, email, phone, type 
            FROM users 
            WHERE id = ? AND type = 'business'
        ");
        $stmt->execute([$userId]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if (!$user || !$user['restaurant_id']) {
            echo json_encode([
                'success' => false,
                'error' => 'Пользователь не найден или не является владельцем ресторана'
            ]);
            exit;
        }
        
        // Получаем данные ресторана
        $stmt = $pdo->prepare("
            SELECT 
                id,
                name,
                owner_name,
                address,
                phone,
                bin,
                type,
                cuisines,
                rating,
                avg_price_auto,
                avg_price_manual,
                latitude,
                longitude,
                created_at
            FROM restaurants 
            WHERE id = ?
        ");
        $stmt->execute([$user['restaurant_id']]);
        $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if (!$restaurant) {
            echo json_encode([
                'success' => false,
                'error' => 'Ресторан не найден'
            ]);
            exit;
        }
        
        // Получаем количество блюд в меню
        $stmt = $pdo->prepare("
            SELECT COUNT(*) as dishes_count 
            FROM restaurant_dishes 
            WHERE restaurant_id = ?
        ");
        $stmt->execute([$restaurant['id']]);
        $menuStats = $stmt->fetch(PDO::FETCH_ASSOC);
        
        // Получаем количество пользователей, добавивших в избранное
        $stmt = $pdo->prepare("
            SELECT COUNT(*) as favorites_count 
            FROM user_favorites 
            WHERE restaurant_id = ?
        ");
        $stmt->execute([$restaurant['id']]);
        $favStats = $stmt->fetch(PDO::FETCH_ASSOC);
        
        $restaurant['dishes_count'] = $menuStats['dishes_count'];
        $restaurant['favorites_count'] = $favStats['favorites_count'];
        
        echo json_encode([
            'success' => true,
            'restaurant' => $restaurant,
            'user' => [
                'name' => $user['name'],
                'email' => $user['email'],
                'phone' => $user['phone']
            ]
        ]);
        exit;
    }
    
    else {
        echo json_encode([
            'success' => false,
            'error' => 'Неверный запрос'
        ]);
    }
    
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных: ' . $e->getMessage()
    ]);
}
