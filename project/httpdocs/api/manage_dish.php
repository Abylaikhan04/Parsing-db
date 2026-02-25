<?php
/**
 * API для управления блюдами ресторана (редактирование, удаление)
 */

header('Content-Type: application/json; charset=utf-8');
session_start();
require __DIR__ . '/config.php';

// Разрешаем CORS если нужно
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, PUT, DELETE');
header('Access-Control-Allow-Headers: Content-Type');

$method = $_SERVER['REQUEST_METHOD'];

// Обработка preflight запросов
if ($method === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Проверка авторизации: требуется активная сессия
function requireAuth(): void {
    if (!isset($_SESSION['user_id']) || !is_numeric($_SESSION['user_id'])) {
        http_response_code(401);
        echo json_encode(['error' => 'Unauthorized'], JSON_UNESCAPED_UNICODE);
        exit;
    }
}

// Получить restaurant_id пользователя из БД (или из сессии если есть)
function getUserRestaurantId(PDO $pdo): ?int {
    if (isset($_SESSION['restaurant_id']) && is_numeric($_SESSION['restaurant_id'])) {
        return (int)$_SESSION['restaurant_id'];
    }
    $uid = (int)($_SESSION['user_id'] ?? 0);
    if ($uid <= 0) return null;
    $stmt = $pdo->prepare('SELECT restaurant_id FROM users WHERE id = :id');
    $stmt->execute([':id' => $uid]);
    $rid = $stmt->fetchColumn();
    return $rid ? (int)$rid : null;
}

/**
 * Обновление блюда
 * POST /api/manage_dish.php?action=update
 * Body: {dish_id, restaurant_id, name, category, price, description, ingredients, time_to_prepare}
 */
if ($method === 'POST' && isset($_GET['action']) && $_GET['action'] === 'update') {
    requireAuth();
    $data = json_decode(file_get_contents('php://input'), true);
    
    $dishId = (int)($data['dish_id'] ?? 0);
    $restaurantId = (int)($data['restaurant_id'] ?? 0);
    
    if ($dishId <= 0 || $restaurantId <= 0) {
        http_response_code(400);
        echo json_encode(['error' => 'dish_id и restaurant_id обязательны'], JSON_UNESCAPED_UNICODE);
        exit;
    }
    
    // Авторизация пользователя на работу только со своим рестораном
    $userRestaurantId = getUserRestaurantId($pdo);
    if (!$userRestaurantId || $userRestaurantId !== $restaurantId) {
        http_response_code(403);
        echo json_encode(['error' => 'Forbidden: restaurant mismatch'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Проверяем, что блюдо принадлежит этому ресторану
    try {
        $checkStmt = $pdo->prepare("
            SELECT 1 FROM restaurant_dishes 
            WHERE restaurant_id = :rid AND dish_id = :did
        ");
        $checkStmt->execute([':rid' => $restaurantId, ':did' => $dishId]);
        
        if (!$checkStmt->fetchColumn()) {
            http_response_code(403);
            echo json_encode(['error' => 'Блюдо не принадлежит этому ресторану'], JSON_UNESCAPED_UNICODE);
            exit;
        }
        
        // Обновляем блюдо
        $updateStmt = $pdo->prepare("
            UPDATE dishes 
            SET name = :name,
                category = :category,
                price = :price,
                description = :description,
                ingredients = :ingredients,
                time_to_prepare = :time_to_prepare
            WHERE id = :id
        ");
        
        $updateStmt->execute([
            ':id' => $dishId,
            ':name' => trim($data['name'] ?? ''),
            ':category' => trim($data['category'] ?? ''),
            ':price' => isset($data['price']) ? (float)$data['price'] : null,
            ':description' => trim($data['description'] ?? ''),
            ':ingredients' => trim($data['ingredients'] ?? ''),
            ':time_to_prepare' => trim($data['time_to_prepare'] ?? '')
        ]);
        
        echo json_encode(['success' => true, 'message' => 'Блюдо обновлено'], JSON_UNESCAPED_UNICODE);
        
    } catch (PDOException $e) {
        http_response_code(500);
        echo json_encode(['error' => 'Ошибка БД: ' . $e->getMessage()], JSON_UNESCAPED_UNICODE);
    }
    exit;
}

/**
 * Удаление блюда из меню ресторана
 * POST /api/manage_dish.php?action=delete
 * Body: {dish_id, restaurant_id}
 */
if ($method === 'POST' && isset($_GET['action']) && $_GET['action'] === 'delete') {
    requireAuth();
    $data = json_decode(file_get_contents('php://input'), true);
    
    $dishId = (int)($data['dish_id'] ?? 0);
    $restaurantId = (int)($data['restaurant_id'] ?? 0);
    
    if ($dishId <= 0 || $restaurantId <= 0) {
        http_response_code(400);
        echo json_encode(['error' => 'dish_id и restaurant_id обязательны'], JSON_UNESCAPED_UNICODE);
        exit;
    }
    
    $userRestaurantId = getUserRestaurantId($pdo);
    if (!$userRestaurantId || $userRestaurantId !== $restaurantId) {
        http_response_code(403);
        echo json_encode(['error' => 'Forbidden: restaurant mismatch'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    try {
        // Удаляем связь ресторан-блюдо
        $deleteStmt = $pdo->prepare("
            DELETE FROM restaurant_dishes 
            WHERE restaurant_id = :rid AND dish_id = :did
        ");
        
        $deleteStmt->execute([':rid' => $restaurantId, ':did' => $dishId]);
        
        if ($deleteStmt->rowCount() > 0) {
            echo json_encode(['success' => true, 'message' => 'Блюдо удалено из меню'], JSON_UNESCAPED_UNICODE);
        } else {
            http_response_code(404);
            echo json_encode(['error' => 'Блюдо не найдено в меню'], JSON_UNESCAPED_UNICODE);
        }
        
    } catch (PDOException $e) {
        http_response_code(500);
        echo json_encode(['error' => 'Ошибка БД: ' . $e->getMessage()], JSON_UNESCAPED_UNICODE);
    }
    exit;
}

// Неизвестный метод или действие
http_response_code(400);
echo json_encode(['error' => 'Неизвестное действие'], JSON_UNESCAPED_UNICODE);
