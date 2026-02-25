<?php
/**
 * Утилита для отправки Push-уведомлений через Firebase FCM
 */

require_once __DIR__ . '/config.php';

/**
 * Отправить push-уведомление
 *
 * @param PDO $pdo База данных
 * @param int $userId ID пользователя
 * @param string $title Заголовок уведомления
 * @param string $body Текст уведомления
 * @param array $data Дополнительные данные
 * @return bool Успешность отправки
 */
function sendPushNotification($pdo, $userId, $title, $body, $data = []) {
    // Получаем FCM токены пользователя
    $stmt = $pdo->prepare("
        SELECT fcm_token
        FROM user_devices
        WHERE user_id = ? AND fcm_token IS NOT NULL
        ORDER BY updated_at DESC
    ");
    $stmt->execute([$userId]);
    $devices = $stmt->fetchAll(PDO::FETCH_COLUMN);

    if (empty($devices)) {
        error_log("⚠️ FCM: Нет токенов для user_id=$userId");
        return false;
    }

    // Firebase Server Key (из консоли Firebase)
    $serverKey = FIREBASE_SERVER_KEY ?? null;

    if (!$serverKey) {
        error_log("❌ FCM: FIREBASE_SERVER_KEY не настроен");
        return false;
    }

    $success = false;

    foreach ($devices as $token) {
        try {
            $result = sendFCM($serverKey, $token, $title, $body, $data);
            if ($result) {
                $success = true;
                error_log("✅ FCM: Push отправлен user_id=$userId");
            }
        } catch (Exception $e) {
            error_log("❌ FCM: Ошибка отправки: " . $e->getMessage());
        }
    }

    return $success;
}

/**
 * Отправить push всем устройствам ресторана
 */
function sendPushToRestaurant($pdo, $restaurantId, $title, $body, $data = []) {
    // Получаем owner_id ресторана
    $stmt = $pdo->prepare("
        SELECT u.id
        FROM users u
        JOIN restaurants r ON r.id = u.restaurant_id
        WHERE r.id = ? AND u.type = 'business'
    ");
    $stmt->execute([$restaurantId]);
    $owners = $stmt->fetchAll(PDO::FETCH_COLUMN);

    $success = false;

    foreach ($owners as $userId) {
        if (sendPushNotification($pdo, $userId, $title, $body, $data)) {
            $success = true;
        }
    }

    return $success;
}

/**
 * Отправка через Firebase FCM API v1 (HTTP)
 */
function sendFCM($serverKey, $token, $title, $body, $data = []) {
    $url = 'https://fcm.googleapis.com/fcm/send';

    $notification = [
        'title' => $title,
        'body' => $body,
        'sound' => 'default',
        'badge' => '1',
    ];

    $payload = [
        'to' => $token,
        'notification' => $notification,
        'data' => $data,
        'priority' => 'high',
    ];

    $headers = [
        'Authorization: key=' . $serverKey,
        'Content-Type: application/json',
    ];

    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($payload));
    curl_setopt($ch, CURLOPT_TIMEOUT, 10);

    $result = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);

    if ($httpCode === 200) {
        $response = json_decode($result, true);
        return isset($response['success']) && $response['success'] === 1;
    }

    error_log("❌ FCM HTTP Error: $httpCode | Response: $result");
    return false;
}

/**
 * Пример использования:
 *
 * // При создании заказа
 * sendPushToRestaurant(
 *     $pdo,
 *     $restaurantId,
 *     'Новый заказ #2044',
 *     'Сумма: 4 850 ₸',
 *     ['type' => 'new_order', 'order_id' => 2044]
 * );
 */

