<?php
// auth.php — регистрация/логин/профиль (JSON API)

error_reporting(E_ALL);
ini_set('display_errors', 0);
ini_set('display_startup_errors', 0);

header('Content-Type: application/json; charset=utf-8');

// PHP 8+ polyfills (prod currently runs PHP 7.4.x)
if (!function_exists('str_starts_with')) {
    function str_starts_with(string $haystack, string $needle): bool {
        return $needle === '' || strpos($haystack, $needle) === 0;
    }
}

// Preflight
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Ensure we always return JSON (no PHP warnings/notices in the body)
set_error_handler(function ($severity, $message, $file, $line) {
    throw new ErrorException($message, 0, $severity, $file, $line);
});

set_exception_handler(function (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Server error',
        'details' => $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE);
    exit;
});

session_start();

require __DIR__ . '/config.php';

if (!isset($pdo) || !($pdo instanceof PDO)) {
    // nginx currently strips bodies from 500s on /api, so keep this 200 with a clear JSON error.
    http_response_code(200);
    echo json_encode([
        'success' => false,
        'error' => 'DB unavailable',
        'details' => isset($DB_CONNECT_ERROR) ? $DB_CONNECT_ERROR : null,
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$action = $_GET['action'] ?? '';

function jsonError(int $status, string $message, ?string $details = null): void {
    http_response_code($status);
    $payload = ['success' => false, 'error' => $message];
    if ($details !== null && $details !== '') {
        $payload['details'] = $details;
    }
    echo json_encode($payload, JSON_UNESCAPED_UNICODE);
    exit;
}

function jsonSuccess(array $payload): void {
    $payload = array_merge(['success' => true], $payload);
    echo json_encode($payload, JSON_UNESCAPED_UNICODE);
    exit;
}

function readJsonBody(): array {
    $raw = file_get_contents('php://input');
    $data = json_decode($raw, true);
    if (!is_array($data)) {
        jsonError(400, 'Invalid JSON');
    }
    return $data;
}

function getAllHeadersSafe(): array {
    if (function_exists('getallheaders')) {
        $headers = getallheaders();
        return is_array($headers) ? $headers : [];
    }

    $headers = [];
    foreach ($_SERVER as $name => $value) {
        if (str_starts_with($name, 'HTTP_')) {
            $key = str_replace(' ', '-', ucwords(strtolower(str_replace('_', ' ', substr($name, 5)))));
            $headers[$key] = $value;
        }
    }
    return $headers;
}

function getUserIdFromBearerOrSession(): ?int {
    $headers = getAllHeadersSafe();
    $auth = $headers['Authorization'] ?? $headers['authorization'] ?? '';
    if (is_string($auth) && preg_match('/Bearer\s+(\d+)/', $auth, $m)) {
        $id = (int)$m[1];
        return $id > 0 ? $id : null;
    }

    $sid = $_SESSION['user_id'] ?? null;
    if (is_int($sid) && $sid > 0) return $sid;
    if (is_string($sid) && ctype_digit($sid) && (int)$sid > 0) return (int)$sid;
    return null;
}

function fetchUserById(PDO $pdo, int $userId): ?array {
    $stmt = $pdo->prepare('SELECT * FROM users WHERE id = ?');
    $stmt->execute([$userId]);
    $user = $stmt->fetch(PDO::FETCH_ASSOC);
    return $user ?: null;
}

function restaurantColumnExists(PDO $pdo, string $column): bool {
    static $cache = null;
    if (!is_array($cache)) {
        $cache = [];
        $stmt = $pdo->query('SHOW COLUMNS FROM restaurants');
        $cols = $stmt->fetchAll(PDO::FETCH_ASSOC);
        foreach ($cols as $c) {
            if (!empty($c['Field'])) $cache[$c['Field']] = true;
        }
    }
    return isset($cache[$column]);
}

/**
 * POST /api/auth.php?action=register
 * Body:
 *  - regular: {email, password, name, phone?, type:'regular'}
 *  - business: + {restaurantName, restaurantAddress, restaurantPhone, restaurantType, bin, cuisines[]}
 */
if ($method === 'POST' && $action === 'register') {
    $data = readJsonBody();

    $email = trim((string)($data['email'] ?? ''));
    $password = trim((string)($data['password'] ?? ''));
    $name = trim((string)($data['name'] ?? ''));
    $phone = trim((string)($data['phone'] ?? ''));
    $type = trim((string)($data['type'] ?? 'regular'));

    if ($email === '' || $password === '' || $name === '') {
        jsonError(400, 'Email, пароль и имя обязательны');
    }
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        jsonError(400, 'Неверный формат email');
    }
    if (mb_strlen($password) < 6) {
        jsonError(400, 'Пароль должен быть не менее 6 символов');
    }
    if (!in_array($type, ['business', 'regular'], true)) {
        $type = 'regular';
    }

    // email unique
    $check = $pdo->prepare('SELECT id FROM users WHERE email = ?');
    $check->execute([$email]);
    if ($check->fetch(PDO::FETCH_ASSOC)) {
        jsonError(409, 'Пользователь с таким email уже существует');
    }

    $pdo->beginTransaction();
    try {
        $restaurantId = null;

        if ($type === 'business') {
            $restaurantName = trim((string)($data['restaurantName'] ?? ''));
            $restaurantAddress = trim((string)($data['restaurantAddress'] ?? ''));
            $restaurantPhone = trim((string)($data['restaurantPhone'] ?? ''));
            $restaurantType = trim((string)($data['restaurantType'] ?? ''));
            $bin = trim((string)($data['bin'] ?? ''));
            $cuisines = $data['cuisines'] ?? [];
            $cuisinesStr = is_array($cuisines) ? implode(',', array_map('trim', $cuisines)) : trim((string)$cuisines);

            if ($restaurantName === '') {
                $pdo->rollBack();
                jsonError(400, 'Название ресторана обязательно для владельца бизнеса');
            }

            // Build insert dynamically (DBs may differ by migrations)
            $fields = ['name' => $restaurantName];

            if (restaurantColumnExists($pdo, 'owner_name')) {
                $fields['owner_name'] = $name;
            }
            if (restaurantColumnExists($pdo, 'address')) {
                $fields['address'] = $restaurantAddress !== '' ? $restaurantAddress : null;
            }
            if (restaurantColumnExists($pdo, 'phone')) {
                $fields['phone'] = $restaurantPhone !== '' ? $restaurantPhone : null;
            }
            if (restaurantColumnExists($pdo, 'bin')) {
                $fields['bin'] = $bin !== '' ? $bin : null;
            }
            if (restaurantColumnExists($pdo, 'type')) {
                $fields['type'] = $restaurantType !== '' ? $restaurantType : null;
            }
            if (restaurantColumnExists($pdo, 'cuisines')) {
                $fields['cuisines'] = $cuisinesStr !== '' ? $cuisinesStr : null;
            }
            if (restaurantColumnExists($pdo, 'rating')) {
                $fields['rating'] = 0;
            }

            $cols = array_keys($fields);
            $placeholders = array_map(fn($c) => ':' . $c, $cols);

            $sql = 'INSERT INTO restaurants (' . implode(', ', $cols) . ') VALUES (' . implode(', ', $placeholders) . ')';
            $stmtRest = $pdo->prepare($sql);
            $params = [];
            foreach ($fields as $k => $v) {
                $params[':' . $k] = $v;
            }
            $stmtRest->execute($params);
            $restaurantId = (int)$pdo->lastInsertId();
        }

        $hash = password_hash($password, PASSWORD_BCRYPT);

        $stmtUser = $pdo->prepare(
            'INSERT INTO users (email, password, name, phone, type, restaurant_id) VALUES (?, ?, ?, ?, ?, ?)'
        );
        $stmtUser->execute([$email, $hash, $name, ($phone !== '' ? $phone : null), $type, $restaurantId]);

        $userId = (int)$pdo->lastInsertId();
        $pdo->commit();

        jsonSuccess([
            'message' => 'Регистрация успешна',
            'access_token' => (string)$userId,
            'user' => [
                'id' => $userId,
                'email' => $email,
                'name' => $name,
                'phone' => $phone,
                'type' => $type,
                'restaurant_id' => $restaurantId,
            ],
        ]);
    } catch (Throwable $e) {
        if ($pdo->inTransaction()) {
            $pdo->rollBack();
        }
        jsonError(500, 'Ошибка БД', $e->getMessage());
    }
}

/**
 * POST /api/auth.php?action=login
 */
if ($method === 'POST' && $action === 'login') {
    $data = readJsonBody();

    $email = trim((string)($data['email'] ?? ''));
    $password = trim((string)($data['password'] ?? ''));
    if ($email === '' || $password === '') {
        jsonError(400, 'Email и пароль обязательны');
    }

    $stmt = $pdo->prepare('SELECT * FROM users WHERE email = ?');
    $stmt->execute([$email]);
    $user = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$user || !password_verify($password, (string)$user['password'])) {
        jsonError(401, 'Неверный email или пароль');
    }

    // Session (some APIs expect it)
    $_SESSION['user_id'] = (int)$user['id'];
    $_SESSION['user_type'] = (string)($user['type'] ?? 'regular');
    $_SESSION['restaurant_id'] = isset($user['restaurant_id']) ? (int)$user['restaurant_id'] : null;

    unset($user['password']);
    jsonSuccess([
        'message' => 'Авторизация успешна',
        'access_token' => (string)$user['id'],
        'user' => $user,
    ]);
}

/**
 * POST /api/auth.php?action=logout
 */
if ($method === 'POST' && $action === 'logout') {
    $_SESSION = [];
    if (ini_get('session.use_cookies')) {
        $params = session_get_cookie_params();
        setcookie(session_name(), '', time() - 42000, $params['path'], $params['domain'], $params['secure'], $params['httponly']);
    }
    session_destroy();
    jsonSuccess(['message' => 'Вы вышли из системы']);
}

/**
 * GET /api/auth.php?action=me
 */
if ($method === 'GET' && $action === 'me') {
    $userId = getUserIdFromBearerOrSession();
    if (!$userId) {
        jsonError(401, 'Unauthorized');
    }

    $user = fetchUserById($pdo, $userId);
    if (!$user) {
        jsonError(404, 'Пользователь не найден');
    }

    unset($user['password']);
    jsonSuccess(['user' => $user]);
}

jsonError(400, 'Неизвестное действие');
