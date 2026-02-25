<?php
/**
 * API для сохранения FCM токена устройства
 * POST /api/save_fcm_token.php
 */

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
$origin = $_SERVER['HTTP_ORIGIN'] ?? '*';
header("Access-Control-Allow-Origin: $origin");
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method Not Allowed']);
    exit;
}

try {
    // Аутентификация
    $user = getUserFromBearer($pdo);

    if (!$user) {
        http_response_code(401);
        echo json_encode(['success' => false, 'error' => 'Unauthorized']);
        exit;
    }

    $userId = (int)$user['id'];

    // Получаем данные
    $input = json_decode(file_get_contents('php://input'), true);

    $fcmToken = trim($input['fcm_token'] ?? '');
    $platform = trim($input['platform'] ?? 'android');

    if (empty($fcmToken)) {
        echo json_encode(['success' => false, 'error' => 'fcm_token обязателен']);
        exit;
    }

    // Проверяем, существует ли токен
    $stmt = $pdo->prepare("
        SELECT id FROM user_devices
        WHERE user_id = ? AND fcm_token = ?
    ");
    $stmt->execute([$userId, $fcmToken]);
    $existing = $stmt->fetch(PDO::FETCH_ASSOC);

    if ($existing) {
        // Обновляем timestamp
        $stmt = $pdo->prepare("
            UPDATE user_devices
            SET updated_at = NOW()
            WHERE id = ?
        ");
        $stmt->execute([$existing['id']]);
    } else {
        // Создаём новую запись
        $stmt = $pdo->prepare("
            INSERT INTO user_devices
            (user_id, fcm_token, platform, created_at, updated_at)
            VALUES (?, ?, ?, NOW(), NOW())
        ");
        $stmt->execute([$userId, $fcmToken, $platform]);
    }

    echo json_encode([
        'success' => true,
        'message' => 'FCM токен сохранён'
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных: ' . $e->getMessage()
    ]);
}

