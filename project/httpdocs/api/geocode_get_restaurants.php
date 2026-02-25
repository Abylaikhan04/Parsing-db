<?php
/**
 * API: Получение списка ресторанов с ценами для конкретного блюда
 * 
 * Возвращает список заведений, которые предлагают указанное блюдо,
 * через таблицу restaurant_dishes (связка многие-ко-многим)
 * 
 * Метод: GET
 * Параметры:
 *   - dish_id (обязательный) - ID блюда из таблицы dishes
 * 
 * URL: /api/get_dish_restaurants.php?dish_id=5
 * 
 * Ответ (JSON):
 * {
 *   "success": true,
 *   "dish_id": 5,
 *   "dish_name": "Пицца Маргарита",
 *   "restaurants": [
 *     {
 *       "restaurant_id": 12,
 *       "restaurant_name": "Траттория Иль Патио",
 *       "price": 450.00,
 *       "address": "ул. Ленина, 10",
 *       "phone": "+7 (495) 123-45-67"
 *     },
 *     ...
 *   ]
 * }
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

require_once 'db.php';

// Проверяем наличие обязательного параметра dish_id
if (!isset($_GET['dish_id']) || empty(trim($_GET['dish_id']))) {
    http_response_code(200);  // HTTP 200 вместо 400
    echo json_encode([
        'success' => false,
        'error' => 'Параметр dish_id обязателен'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$dish_id = intval($_GET['dish_id']);

if ($dish_id <= 0) {
    http_response_code(200);  // HTTP 200 вместо 400
    echo json_encode([
        'success' => false,
        'error' => 'Параметр dish_id должен быть положительным числом'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // Сначала получаем название блюда
    $stmt = $pdo->prepare("SELECT name FROM dishes WHERE id = :dish_id");
    $stmt->execute(['dish_id' => $dish_id]);
    $dish = $stmt->fetch();
    
    if (!$dish) {
        http_response_code(200);  // HTTP 200 вместо 404
        echo json_encode([
            'success' => false,
            'error' => 'Блюдо с указанным ID не найдено'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }
    
    // Получаем рестораны через связующую таблицу restaurant_dishes
    $stmt = $pdo->prepare("
        SELECT 
            r.id as restaurant_id,
            r.name as restaurant_name,
            rd.price,
            r.address,
            r.phone,
            r.cuisine_types
        FROM restaurant_dishes rd
        INNER JOIN restaurants r ON rd.restaurant_id = r.id
        WHERE rd.dish_id = :dish_id
        AND r.status = 'active'
        ORDER BY rd.price ASC
    ");
    
    $stmt->execute(['dish_id' => $dish_id]);
    $restaurants = $stmt->fetchAll();
    
    // Возвращаем успешный ответ
    echo json_encode([
        'success' => true,
        'dish_id' => $dish_id,
        'dish_name' => $dish['name'],
        'restaurants' => $restaurants,
        'count' => count($restaurants)
    ], JSON_UNESCAPED_UNICODE);
    
} catch (PDOException $e) {
    // Логируем детальную ошибку
    error_log('get_dish_restaurants.php Error: ' . $e->getMessage());
    
    // Возвращаем безопасное сообщение с HTTP 200
    http_response_code(200);
    echo json_encode([
        'success' => false,
        'error' => 'Не удалось загрузить список ресторанов. Попробуйте позже.'
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    error_log('get_dish_restaurants.php Unexpected Error: ' . $e->getMessage());
    
    http_response_code(200);
    echo json_encode([
        'success' => false,
        'error' => 'Произошла непредвиденная ошибка'
    ], JSON_UNESCAPED_UNICODE);
}
