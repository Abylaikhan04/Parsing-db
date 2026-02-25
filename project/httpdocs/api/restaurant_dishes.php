<?php
// restaurant_dishes.php — список блюд конкретного ресторана

header('Content-Type: application/json; charset=utf-8');

// CORS for credentialed requests (echo Origin when present)
// CORS for credentialed requests (echo Origin when present)
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
header('Vary: Origin');

// Align cookie params with auth.php — do not force 'domain'
$isSecure = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (isset($_SERVER['SERVER_PORT']) && $_SERVER['SERVER_PORT'] == 443);
$samesite = $isSecure ? 'None' : 'Lax';
$current = session_get_cookie_params();
$cookieParams = [
    'lifetime' => $current['lifetime'] ?? 0,
    'path'     => $current['path'] ?? '/',
    'secure'   => $isSecure,
    'httponly' => true,
    'samesite' => $samesite,
];
session_set_cookie_params($cookieParams);

session_start();

// Allow public GET requests (reading dishes) but require auth for modifying actions
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
if (strtoupper($method) !== 'GET') {
    if (!isset($_SESSION['user_id'])) {
        http_response_code(401);
        echo json_encode(['error' => 'Unauthorized'], JSON_UNESCAPED_UNICODE);
        exit;
    }
}

require __DIR__ . '/config.php';

if (!isset($pdo) || !$pdo) {
    http_response_code(500);
    echo json_encode([
        'error' => 'db_connection_failed',
        'details' => $DB_CONNECT_ERROR ?? 'Database connection failed',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

function _getCols(PDO $pdo, string $table): array {
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM `{$table}`");
        $cols = [];
        while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
            if (!empty($row['Field'])) $cols[$row['Field']] = true;
        }
        return $cols;
    } catch (Throwable $e) {
        return [];
    }
}

if (!isset($_GET['restaurant_id'])) {
    http_response_code(400);
    echo json_encode(['error' => 'restaurant_id is required'], JSON_UNESCAPED_UNICODE);
    exit;
}

$restaurantId = (int)$_GET['restaurant_id'];
if ($restaurantId <= 0) {
    http_response_code(400);
    echo json_encode(['error' => 'Invalid restaurant_id'], JSON_UNESCAPED_UNICODE);
    exit;
}

$rdCols = _getCols($pdo, 'restaurant_dishes');
$dCols = _getCols($pdo, 'dishes');

$rdDishCol = isset($rdCols['dish_id']) ? 'dish_id' : (isset($rdCols['dishId']) ? 'dishId' : null);
$rdRestaurantCol = isset($rdCols['restaurant_id']) ? 'restaurant_id' : (isset($rdCols['restaurantId']) ? 'restaurantId' : null);

// Schema A: link table (restaurant_id + dish_id)
$isLinkTable = (bool)($rdDishCol && $rdRestaurantCol);

// Schema B: menu table fields stored in restaurant_dishes
$hasMenuRestaurantId = isset($rdCols['restaurant_id']) || isset($rdCols['restaurantId']);
$rdNameCol = isset($rdCols['name']) ? 'name' : (isset($rdCols['dish_name']) ? 'dish_name' : null);
$rdPriceCol = isset($rdCols['price']) ? 'price' : null;
$rdCategoryCol = isset($rdCols['category']) ? 'category' : null;
$rdImageCol = isset($rdCols['image_url']) ? 'image_url' : (isset($rdCols['imageUrl']) ? 'imageUrl' : null);
$isMenuTable = (bool)(!$isLinkTable && $hasMenuRestaurantId && ($rdNameCol || $rdPriceCol || $rdCategoryCol));

if ($isLinkTable) {
    // pick name col from dishes table
    $dishNameCol = isset($dCols['name']) ? 'name' : (isset($dCols['name_ru']) ? 'name_ru' : 'name');
    $sql = "
        SELECT
            d.*,
            rd.id AS link_id,
            rd.`{$rdRestaurantCol}` AS restaurant_id
        FROM restaurant_dishes rd
        INNER JOIN dishes d ON d.id = rd.`{$rdDishCol}`
        WHERE rd.`{$rdRestaurantCol}` = :rid
        ORDER BY d.`{$dishNameCol}` ASC
    ";
} elseif ($isMenuTable) {
    // restaurant_dishes already contains menu rows
    $select = [
        'rd.id AS link_id',
        'rd.' . ($rdRestaurantCol ?: 'restaurant_id') . ' AS restaurant_id',
    ];
    if ($rdNameCol) $select[] = "rd.`{$rdNameCol}` AS name";
    if ($rdCategoryCol) $select[] = "rd.`{$rdCategoryCol}` AS category";
    if ($rdPriceCol) $select[] = "rd.`{$rdPriceCol}` AS price";
    if ($rdImageCol) $select[] = "rd.`{$rdImageCol}` AS image_url";
    if (isset($rdCols['is_available'])) $select[] = "rd.is_available";
    if (isset($rdCols['created_at'])) $select[] = "rd.created_at";
    if (isset($rdCols['weight'])) $select[] = "rd.weight";

    $nameOrder = $rdNameCol ? "ORDER BY rd.`{$rdNameCol}` ASC" : "ORDER BY rd.id ASC";
    $sql = "
        SELECT
            " . implode(",\n            ", $select) . "
        FROM restaurant_dishes rd
        WHERE rd.`" . ($rdRestaurantCol ?: 'restaurant_id') . "` = :rid
        {$nameOrder}
    ";
} else {
    http_response_code(500);
    echo json_encode([
        'error' => 'schema_error',
        'details' => 'restaurant_dishes schema is not supported (missing dish_id or name)',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    $stmt = $pdo->prepare($sql);
    $stmt->execute([':rid' => $restaurantId]);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error'   => 'SQL error',
        'details' => $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$dishes = [];
while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
    // Приводим типы
    // Для schema B (menu table) у записи может не быть dish id из dishes.
    // Оставляем id как есть (если есть), чтобы фронт не падал.
    if (isset($row['id'])) {
        $row['id'] = is_numeric($row['id']) ? (int)$row['id'] : $row['id'];
    }
    if (isset($row['price'])) {
        $row['price'] = $row['price'] !== null ? (float)$row['price'] : 0.0;
    }
    $row['restaurant_id'] = isset($row['restaurant_id']) ? (int)$row['restaurant_id'] : $restaurantId;
    if (isset($row['link_id'])) {
        $row['link_id'] = (int)$row['link_id'];
    }

    $dishes[] = $row;
}

echo json_encode($dishes, JSON_UNESCAPED_UNICODE);
