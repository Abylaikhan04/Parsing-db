<?php
/**
 * API для получения настроек бизнес-аккаунта
 * Endpoint: GET /api/business_settings.php
 *
 * Возвращает:
 * - Данные ресторана
 * - Статус приёма заказов
 * - Настройки уведомлений
 * - Язык интерфейса
 */
header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode([
        'success' => false,
        'error' => 'Method Not Allowed'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // 1️⃣ Аутентификация
    $user = getUserFromBearer($pdo);

    if (!$user || $user['type'] !== 'business') {
        http_response_code(401);
        echo json_encode([
            'success' => false,
            'error' => 'Unauthorized'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $userId = (int)$user['id'];
    $restaurantId = (int)$user['restaurant_id'];

    if (!$restaurantId) {
        echo json_encode([
            'success' => false,
            'error' => 'Restaurant not linked'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // 2️⃣ Получаем данные ресторана
    $stmt = $pdo->prepare("
        SELECT
            id,
            name,
            image_url,
            is_open,
            address,
            phone,
            type,
            cuisines,
            rating
        FROM restaurants
        WHERE id = ?
    ");
    $stmt->execute([$restaurantId]);
    $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$restaurant) {
        echo json_encode([
            'success' => false,
            'error' => 'Restaurant not found'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // 3️⃣ Получаем настройки пользователя (если таблица существует)
    $notificationsEnabled = true;
    $language = 'ru';

    try {
        $stmt = $pdo->prepare("
            SELECT
                notifications_enabled,
                language
            FROM user_settings
            WHERE user_id = ?
        ");
        $stmt->execute([$userId]);
        $settings = $stmt->fetch(PDO::FETCH_ASSOC);

        if ($settings) {
            $notificationsEnabled = (bool)$settings['notifications_enabled'];
            $language = $settings['language'] ?? 'ru';
        }
    } catch (PDOException $e) {
        // Таблица может не существовать - используем значения по умолчанию
        error_log("⚠️ user_settings table not found, using defaults");
    }

    // 4️⃣ Формируем ответ
    echo json_encode([
        'success' => true,
        'restaurant' => [
            'id' => (int)$restaurant['id'],
            'name' => $restaurant['name'],
            'image_url' => $restaurant['image_url'],
            'is_open' => (bool)$restaurant['is_open'],
            'address' => $restaurant['address'],
            'phone' => $restaurant['phone'],
            'type' => $restaurant['type'],
            'cuisines' => $restaurant['cuisines'],
            'rating' => (float)$restaurant['rating']
        ],
        'settings' => [
            'notifications_enabled' => $notificationsEnabled,
            'language' => $language
        ]
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    error_log("❌ business_settings.php PDO Error: " . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Database error'
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    http_response_code(500);
    error_log("❌ business_settings.php Error: " . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Server error'
    ], JSON_UNESCAPED_UNICODE);
}

