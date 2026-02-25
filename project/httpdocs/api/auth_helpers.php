<?php
/**
 * Вспомогательные функции для аутентификации
 */

/**
 * Получить пользователя по Bearer токену
 *
 * @param PDO $pdo
 * @return array|null Данные пользователя или null
 */
function getUserFromBearer($pdo) {
    $headers = getallheaders();

    if (!isset($headers['Authorization'])) {
        return null;
    }

    $authHeader = $headers['Authorization'];

    // Извлекаем user_id из формата "Bearer {user_id}"
    if (!preg_match('/Bearer\s+(\d+)/', $authHeader, $matches)) {
        return null;
    }

    $userId = (int)$matches[1];

    if ($userId <= 0) {
        return null;
    }

    // Получаем данные пользователя из БД
    try {
        $stmt = $pdo->prepare("
            SELECT
                id,
                name,
                email,
                phone,
                type,
                restaurant_id,
                is_active
            FROM users
            WHERE id = ?
            LIMIT 1
        ");

        $stmt->execute([$userId]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);

        if (!$user) {
            return null;
        }

        // Проверяем, активен ли пользователь
        if (!$user['is_active']) {
            return null;
        }

        return $user;

    } catch (PDOException $e) {
        error_log("getUserFromBearer error: " . $e->getMessage());
        return null;
    }
}

/**
 * Проверить, является ли пользователь бизнес-аккаунтом
 *
 * @param array $user
 * @return bool
 */
function isBusinessUser($user) {
    return isset($user['type']) && $user['type'] === 'business';
}

/**
 * Получить ID ресторана пользователя
 *
 * @param array $user
 * @return int|null
 */
function getRestaurantId($user) {
    if (!isBusinessUser($user)) {
        return null;
    }

    return isset($user['restaurant_id']) ? (int)$user['restaurant_id'] : null;
}

/**
 * Проверить статус ресторана
 *
 * @param PDO $pdo
 * @param int $restaurantId
 * @return string|null Статус: pending, active, rejected
 */
function getRestaurantStatus($pdo, $restaurantId) {
    try {
        $stmt = $pdo->prepare("
            SELECT business_status
            FROM restaurants
            WHERE id = ?
            LIMIT 1
        ");

        $stmt->execute([$restaurantId]);
        $result = $stmt->fetch(PDO::FETCH_ASSOC);

        return $result ? $result['business_status'] : null;

    } catch (PDOException $e) {
        error_log("getRestaurantStatus error: " . $e->getMessage());
        return null;
    }
}

/**
 * Проверить доступ бизнес-пользователя
 * Возвращает массив с пользователем и статусом ресторана
 *
 * @param PDO $pdo
 * @return array|null ['user' => array, 'restaurant_status' => string]
 */
function checkBusinessAccess($pdo) {
    $user = getUserFromBearer($pdo);

    if (!$user) {
        return null;
    }

    if (!isBusinessUser($user)) {
        return null;
    }

    $restaurantId = getRestaurantId($user);

    if (!$restaurantId) {
        return null;
    }

    $restaurantStatus = getRestaurantStatus($pdo, $restaurantId);

    return [
        'user' => $user,
        'restaurant_status' => $restaurantStatus
    ];
}

