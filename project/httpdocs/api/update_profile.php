<?php
/**
 * API для обновления профиля пользователя
 * Endpoint: POST /api/update_profile.php
 */

header('Content-Type: application/json');
// CORS: allow cookies + Bearer
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Обработка OPTIONS запроса
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

// Проверка метода
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['success' => false, 'message' => 'Method not allowed']);
    exit();
}

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

$authUserId = null;
if (isset($_SESSION['user_id']) && is_numeric($_SESSION['user_id']) && (int)$_SESSION['user_id'] > 0) {
    $authUserId = (int)$_SESSION['user_id'];
} else {
    $u = getUserFromBearer($pdo);
    if ($u && isset($u['id']) && (int)$u['id'] > 0) {
        $authUserId = (int)$u['id'];
    }
}

if (!$authUserId) {
    http_response_code(401);
    echo json_encode(['success' => false, 'message' => 'Unauthorized']);
    exit();
}

// Получение данных из тела запроса
$input = json_decode(file_get_contents('php://input'), true);

if (!$input) {
    http_response_code(400);
    echo json_encode(['success' => false, 'message' => 'Некорректные данные']);
    exit();
}

// Cache columns and update only what exists
$cols = [];
$stmtCols = $pdo->query("SHOW COLUMNS FROM users");
foreach ($stmtCols->fetchAll(PDO::FETCH_ASSOC) as $r) {
    $cols[$r['Field']] = true;
}

$updateFields = [];
$params = [];

if (isset($input['name']) && isset($cols['name'])) {
    $updateFields[] = "name = ?";
    $params[] = $input['name'];
}
if (isset($input['email']) && isset($cols['email'])) {
    $email = trim((string)$input['email']);
    if ($email !== '') {
        // prevent email duplication
        $stmt = $pdo->prepare("SELECT id FROM users WHERE email = ? AND id <> ? LIMIT 1");
        $stmt->execute([$email, $authUserId]);
        if ($stmt->fetch(PDO::FETCH_ASSOC)) {
            http_response_code(409);
            echo json_encode(['success' => false, 'message' => 'Email already exists']);
            exit();
        }
        $updateFields[] = "email = ?";
        $params[] = $email;
    }
}
if (isset($input['phone']) && isset($cols['phone'])) {
    $updateFields[] = "phone = ?";
    $params[] = $input['phone'];
}
if (isset($input['about']) && isset($cols['about'])) {
    $updateFields[] = "about = ?";
    $params[] = $input['about'];
}
if (isset($input['avatar']) && isset($cols['avatar'])) {
    $updateFields[] = "avatar = ?";
    $params[] = $input['avatar'];
}
if (isset($input['is_pro']) && isset($cols['is_pro'])) {
    $updateFields[] = "is_pro = ?";
    $params[] = (int)!!$input['is_pro'];
}
if (isset($input['password']) && !empty($input['password']) && isset($cols['password'])) {
    $updateFields[] = "password = ?";
    $params[] = password_hash($input['password'], PASSWORD_DEFAULT);
}

if (!$updateFields) {
    http_response_code(400);
    echo json_encode(['success' => false, 'message' => 'No data to update']);
    exit();
}

// Обновление профиля
try {
    $sql = "UPDATE users SET " . implode(', ', $updateFields);
    if (isset($cols['updated_at'])) {
        $sql .= ", updated_at = NOW()";
    }
    $sql .= " WHERE id = ?";
    $params[] = $authUserId;

    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);

    // Build select list based on existing columns
    $selectCols = ['id'];
    foreach (['name','email','phone','type','restaurant_id','avatar','about','is_pro'] as $c) {
        if (isset($cols[$c])) $selectCols[] = $c;
    }
    $stmt = $pdo->prepare("SELECT " . implode(',', $selectCols) . " FROM users WHERE id = ?");
    $stmt->execute([$authUserId]);
    $updatedUser = $stmt->fetch(PDO::FETCH_ASSOC);

    echo json_encode([
        'success' => true,
        'message' => 'Профиль успешно обновлён',
        'user' => $updatedUser
    ]);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'message' => 'Ошибка базы данных: ' . $e->getMessage()
    ]);
}

