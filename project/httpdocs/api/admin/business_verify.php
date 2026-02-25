<?php
/**
 * API для активации/отклонения бизнес-аккаунтов (для админов)
 * Endpoint: POST /api/admin/business_verify.php
 *
 * Параметры:
 * - restaurant_id: ID ресторана
 * - action: 'activate' или 'reject'
 * - reason: причина отказа (обязательно при action=reject)
 */

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/../config.php';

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
    // TODO: Добавить проверку админ-доступа
    // Пока без авторизации для тестирования

    $input = json_decode(file_get_contents('php://input'), true);

    $restaurantId = (int)($input['restaurant_id'] ?? 0);
    $action = $input['action'] ?? '';
    $reason = trim($input['reason'] ?? '');
    $adminId = (int)($input['admin_id'] ?? 1); // TODO: брать из сессии

    // Валидация
    if ($restaurantId <= 0) {
        echo json_encode([
            'success' => false,
            'error' => 'Неверный ID ресторана'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    if (!in_array($action, ['activate', 'reject'])) {
        echo json_encode([
            'success' => false,
            'error' => 'Неверное действие. Допустимо: activate, reject'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    if ($action === 'reject' && empty($reason)) {
        echo json_encode([
            'success' => false,
            'error' => 'Укажите причину отказа'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Проверяем существование ресторана
    $stmt = $pdo->prepare("SELECT id, name, business_status FROM restaurants WHERE id = ?");
    $stmt->execute([$restaurantId]);
    $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$restaurant) {
        echo json_encode([
            'success' => false,
            'error' => 'Ресторан не найден'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Обновляем статус
    if ($action === 'activate') {
        $stmt = $pdo->prepare("
            UPDATE restaurants
            SET
                business_status = 'active',
                status = 'active',
                rejection_reason = NULL,
                verified_at = NOW(),
                verified_by = ?
            WHERE id = ?
        ");
        $stmt->execute([$adminId, $restaurantId]);

        // Активируем пользователя
        $stmt = $pdo->prepare("
            UPDATE users
            SET is_active = 1
            WHERE restaurant_id = ? AND type = 'business'
        ");
        $stmt->execute([$restaurantId]);

        $newStatus = 'active';
        $message = "Бизнес-аккаунт активирован";

        // TODO: Отправить push/email пользователю
        error_log("✅ Business activated: Restaurant ID $restaurantId");

    } else {
        $stmt = $pdo->prepare("
            UPDATE restaurants
            SET
                business_status = 'rejected',
                rejection_reason = ?,
                verified_at = NOW(),
                verified_by = ?
            WHERE id = ?
        ");
        $stmt->execute([$reason, $adminId, $restaurantId]);

        $newStatus = 'rejected';
        $message = "Бизнес-аккаунт отклонён";

        // TODO: Отправить push/email пользователю с причиной
        error_log("❌ Business rejected: Restaurant ID $restaurantId. Reason: $reason");
    }

    echo json_encode([
        'success' => true,
        'message' => $message,
        'restaurant' => [
            'id' => $restaurantId,
            'name' => $restaurant['name'],
            'old_status' => $restaurant['business_status'],
            'new_status' => $newStatus
        ]
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    error_log("Business Verify Error: " . $e->getMessage());

    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных'
    ], JSON_UNESCAPED_UNICODE);
}

