<?php
/**
 * API для регистрации бизнеса
 * Endpoint: POST /api/business_register.php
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
    // Логирование запроса
    error_log("Business Register: " . print_r($_POST, true));

    // Получаем данные из POST
    $ownerName = trim($_POST['owner_name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $password = $_POST['password'] ?? '';
    $restaurantName = trim($_POST['name'] ?? '');
    $restaurantType = trim($_POST['type'] ?? '');
    $cuisines = trim($_POST['cuisines'] ?? '');
    $address = trim($_POST['address'] ?? '');
    $phone = trim($_POST['phone'] ?? '');
    $bin = trim($_POST['bin'] ?? '');

    // Валидация обязательных полей
    if (empty($ownerName) || empty($email) || empty($password) ||
        empty($restaurantName) || empty($restaurantType) || empty($address) || empty($phone)) {
        echo json_encode([
            'success' => false,
            'error' => 'Заполните все обязательные поля'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Проверка email
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        echo json_encode([
            'success' => false,
            'error' => 'Некорректный email'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Проверка: email уже существует?
    $stmt = $pdo->prepare("SELECT id FROM users WHERE email = ?");
    $stmt->execute([$email]);
    if ($stmt->fetch()) {
        echo json_encode([
            'success' => false,
            'error' => 'Пользователь с таким email уже существует'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Обработка загрузки документа
    $documentPath = null;
    if (isset($_FILES['document']) && $_FILES['document']['error'] === UPLOAD_ERR_OK) {
        $file = $_FILES['document'];
        $allowedTypes = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg'];
        $maxSize = 5 * 1024 * 1024; // 5MB

        if (!in_array($file['type'], $allowedTypes)) {
            echo json_encode([
                'success' => false,
                'error' => 'Недопустимый тип файла. Разрешены: PDF, JPG, PNG'
            ], JSON_UNESCAPED_UNICODE);
            exit;
        }

        if ($file['size'] > $maxSize) {
            echo json_encode([
                'success' => false,
                'error' => 'Размер файла превышает 5MB'
            ], JSON_UNESCAPED_UNICODE);
            exit;
        }

        // Создаем папку для документов
        $uploadDir = __DIR__ . '/uploads/business_documents/';
        if (!is_dir($uploadDir)) {
            mkdir($uploadDir, 0755, true);
        }

        // Генерируем уникальное имя файла
        $ext = pathinfo($file['name'], PATHINFO_EXTENSION);
        $filename = uniqid('doc_') . '.' . $ext;
        $targetPath = $uploadDir . $filename;

        if (move_uploaded_file($file['tmp_name'], $targetPath)) {
            $documentPath = 'uploads/business_documents/' . $filename;
        } else {
            echo json_encode([
                'success' => false,
                'error' => 'Ошибка загрузки файла'
            ], JSON_UNESCAPED_UNICODE);
            exit;
        }
    }

    // Начинаем транзакцию
    $pdo->beginTransaction();

    // 1. Создаем ресторан с business_status = 'pending'
    $stmt = $pdo->prepare("
        INSERT INTO restaurants
        (name, owner_name, type, cuisines, address, phone, bin, created_at, status, business_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, NOW(), 'pending', 'pending')
    ");
    $stmt->execute([
        $restaurantName,
        $ownerName,
        $restaurantType,
        $cuisines,
        $address,
        $phone,
        $bin
    ]);
    $restaurantId = $pdo->lastInsertId();

    // Отправляем уведомление администратору (email)
    $adminEmail = 'admin@restor-one.com';
    $subject = "Новая заявка бизнеса: $restaurantName";
    $message = "Получена новая заявка на регистрацию бизнеса:\n\n";
    $message .= "Ресторан: $restaurantName\n";
    $message .= "Владелец: $ownerName\n";
    $message .= "Email: $email\n";
    $message .= "Телефон: $phone\n";
    $message .= "Адрес: $address\n";
    $message .= "Тип: $restaurantType\n";
    $message .= "Кухни: $cuisines\n";
    $message .= "\nID ресторана: $restaurantId\n";

    // Логируем для отладки
    error_log("📧 Business Registration Notification:\n$message");

    // Отправляем email (опционально, если настроен mail())
    @mail($adminEmail, $subject, $message, "From: noreply@restor-one.com");

    // 2. Создаем пользователя (бизнес-аккаунт)
    $passwordHash = password_hash($password, PASSWORD_BCRYPT);
    $stmt = $pdo->prepare("
        INSERT INTO users
        (name, email, password, phone, type, restaurant_id, is_active, created_at)
        VALUES (?, ?, ?, ?, 'business', ?, 0, NOW())
    ");
    $stmt->execute([
        $ownerName,
        $email,
        $passwordHash,
        $phone,
        $restaurantId
    ]);
    $userId = $pdo->lastInsertId();

    // 3. Сохраняем документ
    if ($documentPath) {
        // Проверяем, существует ли таблица business_documents
        $checkTable = $pdo->query("SHOW TABLES LIKE 'business_documents'")->fetch();

        if ($checkTable) {
            $stmt = $pdo->prepare("
                INSERT INTO business_documents
                (user_id, restaurant_id, document_path, uploaded_at)
                VALUES (?, ?, ?, NOW())
            ");
            $stmt->execute([$userId, $restaurantId, $documentPath]);
        } else {
            // Создаем таблицу, если её нет
            $pdo->exec("
                CREATE TABLE IF NOT EXISTS business_documents (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    restaurant_id INT NOT NULL,
                    document_path VARCHAR(255) NOT NULL,
                    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
                )
            ");

            $stmt = $pdo->prepare("
                INSERT INTO business_documents
                (user_id, restaurant_id, document_path, uploaded_at)
                VALUES (?, ?, ?, NOW())
            ");
            $stmt->execute([$userId, $restaurantId, $documentPath]);
        }
    }

    // Фиксируем транзакцию
    $pdo->commit();

    // Отправляем email (опционально)
    // TODO: Добавить отправку email администратору и пользователю

    // Возвращаем успешный ответ
    echo json_encode([
        'success' => true,
        'message' => 'Регистрация успешна. Ожидайте активации аккаунта.',
        'status' => 'pending',
        'redirect' => 'business_pending',
        'user' => [
            'id' => $userId,
            'email' => $email,
            'name' => $ownerName,
            'type' => 'business',
            'business_status' => 'pending'
        ],
        'restaurant' => [
            'id' => $restaurantId,
            'name' => $restaurantName,
            'status' => 'pending',
            'business_status' => 'pending'
        ]
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    // Откатываем транзакцию при ошибке
    if ($pdo->inTransaction()) {
        $pdo->rollBack();
    }

    error_log("Business Register Error: " . $e->getMessage());

    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных: ' . $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    error_log("Business Register Error: " . $e->getMessage());

    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка сервера: ' . $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}

