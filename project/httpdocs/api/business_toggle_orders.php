<?php
/**
 * API для обновления настроек пользователя (уведомления, язык)
 * Endpoint: POST /api/business_update_settings.php
 *
 * Входные данные:
 * {
 *   "notifications_enabled": true,  // опционально
 *   "language": "ru"                // опционально
 * }
 *
 * Возвращает:
 * {
 *   "success": true,
 *   "settings": {
 *     "notifications_enabled": true,
 *     "language": "ru"
 *   }
 * }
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
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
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

    // 2️⃣ Получаем данные из запроса
    $input = json_decode(file_get_contents('php://input'), true);

    if (!$input) {
        echo json_encode([
            'success' => false,
            'error' => 'Invalid JSON data'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // 3️⃣ Проверяем/создаём таблицу user_settings
    try {
        $pdo->exec("
            CREATE TABLE IF NOT EXISTS user_settings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL UNIQUE,
                notifications_enabled TINYINT(1) DEFAULT 1,
                language VARCHAR(10) DEFAULT 'ru',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ");
    } catch (PDOException $e) {
        // Таблица может уже существовать
    }

    // 4️⃣ Проверяем существование записи
    $stmt = $pdo->prepare("SELECT * FROM user_settings WHERE user_id = ?");
    $stmt->execute([$userId]);
    $existingSettings = $stmt->fetch(PDO::FETCH_ASSOC);

    $notificationsEnabled = $input['notifications_enabled'] ?? ($existingSettings['notifications_enabled'] ?? true);
    $language = $input['language'] ?? ($existingSettings['language'] ?? 'ru');

    // Валидация языка
    $allowedLanguages = ['ru', 'kk', 'en'];
    if (!in_array($language, $allowedLanguages)) {
        $language = 'ru';
    }

    // 5️⃣ Обновляем или создаём запись
    if ($existingSettings) {
        $stmt = $pdo->prepare("
            UPDATE user_settings
            SET notifications_enabled = ?,
                language = ?,
                updated_at = NOW()
            WHERE user_id = ?
        ");
        $stmt->execute([
            $notificationsEnabled ? 1 : 0,
            $language,
            $userId
        ]);
    } else {
        $stmt = $pdo->prepare("
            INSERT INTO user_settings (user_id, notifications_enabled, language)
            VALUES (?, ?, ?)
        ");
        $stmt->execute([
            $userId,
            $notificationsEnabled ? 1 : 0,
            $language
        ]);
    }

    // 6️⃣ Возвращаем результат
    echo json_encode([
        'success' => true,
        'settings' => [
            'notifications_enabled' => (bool)$notificationsEnabled,
            'language' => $language
        ]
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    error_log("❌ business_update_settings.php PDO Error: " . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Database error'
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    http_response_code(500);
    error_log("❌ business_update_settings.php Error: " . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error' => 'Server error'
    ], JSON_UNESCAPED_UNICODE);
}

