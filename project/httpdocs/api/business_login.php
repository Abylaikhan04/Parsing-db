<?php
/**
 * API для логина бизнес-пользователей
 * Endpoint: POST /api/business_login.php
 *
 * Возвращает:
 * - success: true/false
 * - status: pending/active/rejected
 * - user: данные пользователя
 * - restaurant: данные ресторана (если активен)
 */

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';

// CORS headers
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method Not Allowed'], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // Получаем данные из JSON
    $input = json_decode(file_get_contents('php://input'), true);

    $email = trim($input['email'] ?? '');
    $password = $input['password'] ?? '';

    // Валидация
    if (empty($email) || empty($password)) {
        echo json_encode([
            'success' => false,
            'error' => 'Email и пароль обязательны'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Ищем пользователя
    $stmt = $pdo->prepare("
        SELECT
            u.id,
            u.name,
            u.email,
            u.password,
            u.phone,
            u.type,
            u.restaurant_id,
            u.is_active,
            u.created_at
        FROM users u
        WHERE u.email = ? AND u.type = 'business'
    ");
    $stmt->execute([$email]);
    $user = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$user) {
        echo json_encode([
            'success' => false,
            'error' => 'Бизнес-аккаунт с таким email не найден'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Проверяем пароль
    if (!password_verify($password, $user['password'])) {
        echo json_encode([
            'success' => false,
            'error' => 'Неверный пароль'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Получаем данные ресторана
    $restaurant = null;
    $businessStatus = 'pending';
    $rejectionReason = null;

    if ($user['restaurant_id']) {
        $stmt = $pdo->prepare("
            SELECT
                id,
                name,
                owner_name,
                type,
                cuisines,
                address,
                phone,
                rating,
                status,
                business_status,
                rejection_reason,
                verified_at,
                created_at
            FROM restaurants
            WHERE id = ?
        ");
        $stmt->execute([$user['restaurant_id']]);
        $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);

        if ($restaurant) {
            // Определяем статус бизнеса
            $businessStatus = $restaurant['business_status'] ??
                              ($restaurant['status'] === 'active' ? 'active' : 'pending');
            $rejectionReason = $restaurant['rejection_reason'];
        }
    }

    // Генерируем простой токен (для вашей архитектуры)
    $accessToken = bin2hex(random_bytes(32));

    // Формируем ответ в зависимости от статуса
    $response = [
        'success' => true,
        'status' => $businessStatus,
        'access_token' => $accessToken,
        'refresh_token' => $accessToken,
        'user' => [
            'id' => (int)$user['id'],
            'name' => $user['name'],
            'email' => $user['email'],
            'phone' => $user['phone'],
            'type' => 'business',
            'restaurant_id' => $user['restaurant_id'] ? (int)$user['restaurant_id'] : null,
            'business_status' => $businessStatus,
        ],
    ];

    // Добавляем данные ресторана
    if ($restaurant) {
        $response['restaurant'] = [
            'id' => (int)$restaurant['id'],
            'name' => $restaurant['name'],
            'owner_name' => $restaurant['owner_name'],
            'type' => $restaurant['type'],
            'cuisines' => $restaurant['cuisines'],
            'address' => $restaurant['address'],
            'phone' => $restaurant['phone'],
            'rating' => $restaurant['rating'],
            'status' => $businessStatus,
            'business_status' => $businessStatus,
        ];
    }

    // Если отклонено - добавляем причину
    if ($businessStatus === 'rejected' && $rejectionReason) {
        $response['rejection_reason'] = $rejectionReason;
        $response['user']['rejection_reason'] = $rejectionReason;
    }

    // Добавляем подсказку для фронтенда
    switch ($businessStatus) {
        case 'active':
            $response['redirect'] = 'business_dashboard';
            $response['message'] = 'Добро пожаловать!';
            break;
        case 'pending':
            $response['redirect'] = 'business_pending';
            $response['message'] = 'Ваша заявка на модерации. Обычно это занимает 1-2 рабочих дня.';
            break;
        case 'rejected':
            $response['redirect'] = 'business_rejected';
            $response['message'] = 'К сожалению, ваша заявка была отклонена.';
            break;
    }

    echo json_encode($response, JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    error_log("Business Login Error: " . $e->getMessage());

    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных'
    ], JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    error_log("Business Login Error: " . $e->getMessage());

    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка сервера'
    ], JSON_UNESCAPED_UNICODE);
}

