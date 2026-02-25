<?php
// API для получения и обновления профиля обычного пользователя
header('Content-Type: application/json');

require_once 'config.php';
require_once __DIR__ . '/auth_helpers.php';

// Разрешаем CORS (с поддержкой cookies и Bearer)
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
        echo json_encode([
            'success' => false,
            'error' => 'Unauthorized'
        ]);
        exit;
    }

    $input = json_decode(file_get_contents('php://input'), true);

    // Backward-compat: if client sends user_id, it must match.
    if (is_array($input) && isset($input['user_id']) && (int)$input['user_id'] > 0 && (int)$input['user_id'] !== $authUserId) {
        http_response_code(403);
        echo json_encode([
            'success' => false,
            'error' => 'Forbidden'
        ]);
        exit;
    }

    // Cache user table columns for safe updates
    $cols = [];
    $stmtCols = $pdo->query("SHOW COLUMNS FROM users");
    foreach ($stmtCols->fetchAll(PDO::FETCH_ASSOC) as $r) {
        $cols[$r['Field']] = true;
    }
    
    // GET - получить данные пользователя
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && !isset($input['update'])) {
        $userId = $authUserId;
        
        // Получаем данные пользователя
        $stmt = $pdo->prepare("
            SELECT 
                id,
                email,
                name,
                phone,
                type,
                created_at
            FROM users 
            WHERE id = ?
        ");
        $stmt->execute([$userId]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);
        
        if (!$user) {
            echo json_encode([
                'success' => false,
                'error' => 'Пользователь не найден'
            ]);
            exit;
        }
        
        // Получаем количество избранных ресторанов
        $stmt = $pdo->prepare("
            SELECT COUNT(*) as favorites_count 
            FROM user_favorites 
            WHERE user_id = ?
        ");
        $stmt->execute([$userId]);
        $favStats = $stmt->fetch(PDO::FETCH_ASSOC);
        
        // Получаем количество отзывов (если такая таблица существует)
        // Пока ставим 0, так как таблицы reviews нет
        $reviewsCount = 0;
        
        $user['favorites_count'] = $favStats['favorites_count'];
        $user['reviews_count'] = $reviewsCount;
        
        echo json_encode([
            'success' => true,
            'user' => $user
        ]);
    }
    
    // UPDATE - обновить данные пользователя
    else if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($input['update']) && $input['update'] === true) {
        $userId = $authUserId;
        
        // Проверяем существование пользователя
        $stmt = $pdo->prepare("SELECT id FROM users WHERE id = ?");
        $stmt->execute([$userId]);
        if (!$stmt->fetch()) {
            echo json_encode([
                'success' => false,
                'error' => 'Пользователь не найден'
            ]);
            exit;
        }
        
        // Обновляем данные пользователя
        $updateFields = [];
        $params = [];
        
        if (isset($input['name'])) {
            $updateFields[] = "name = ?";
            $params[] = $input['name'];
        }
        if (isset($input['phone'])) {
            $updateFields[] = "phone = ?";
            $params[] = $input['phone'];
        }
        if (isset($input['password']) && !empty($input['password'])) {
            $updateFields[] = "password = ?";
            $params[] = password_hash($input['password'], PASSWORD_DEFAULT);
        }
        
        if (count($updateFields) > 0) {
            $params[] = $userId;
            $sql = "UPDATE users SET " . implode(", ", $updateFields);
            if (isset($cols['updated_at'])) {
                $sql .= ", updated_at = NOW()";
            }
            $sql .= " WHERE id = ?";
            $stmt = $pdo->prepare($sql);
            $stmt->execute($params);
            
            // Возвращаем обновлённые данные
            $stmt = $pdo->prepare("
                SELECT id, email, name, phone, type 
                FROM users 
                WHERE id = ?
            ");
            $stmt->execute([$userId]);
            $updatedUser = $stmt->fetch(PDO::FETCH_ASSOC);
            
            echo json_encode([
                'success' => true,
                'message' => 'Профиль успешно обновлён',
                'user' => $updatedUser
            ]);
        } else {
            echo json_encode([
                'success' => false,
                'error' => 'Нет данных для обновления'
            ]);
        }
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
