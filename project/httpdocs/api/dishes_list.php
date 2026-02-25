<?php
// dishes_list.php — выдаёт список блюд в JSON
header('Content-Type: application/json; charset=utf-8');

// CORS, как в других API
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

require __DIR__ . '/config.php';

// Параметр поиска
$q = isset($_GET['q']) ? trim($_GET['q']) : '';
$like = '%' . $q . '%';

// helper: check if column exists in a table
function hasColumn($pdo, $table, $column) {
    $st = $pdo->prepare("SELECT 1 FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = :t AND column_name = :c LIMIT 1");
    $st->execute([':t' => $table, ':c' => $column]);
    return $st->fetchColumn() !== false;
}

// Determine which table holds dishes (dishes or restaurant_dishes)
$dishesTable = 'dishes';
$st = $pdo->prepare("SELECT 1 FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = :t LIMIT 1");
$st->execute([':t' => 'dishes']);
if (!$st->fetchColumn()) {
    $st->execute([':t' => 'restaurant_dishes']);
    if ($st->fetchColumn()) $dishesTable = 'restaurant_dishes';
}

// Check if we can join restaurants via restaurant_id
$canJoinRestaurants = hasColumn($pdo, $dishesTable, 'restaurant_id') && hasColumn($pdo, 'restaurants', 'id');

try {
    if ($q === '') {
        // Без поиска — последние 50 блюд
        if ($canJoinRestaurants) {
            $sql = "SELECT d.id, d.name, d.ingredients, d.image_url, r.image_url AS restaurant_image, r.name AS restaurant_name FROM {$dishesTable} d LEFT JOIN restaurants r ON r.id = d.restaurant_id ORDER BY d.id DESC LIMIT 50";
        } else {
            $sql = "SELECT d.id, d.name, d.ingredients, d.image_url, NULL AS restaurant_name FROM {$dishesTable} d ORDER BY d.id DESC LIMIT 50";
        }
        $stmt = $pdo->query($sql);
    } else {
        // С поиском по названию / ингредиентам / ресторану
        if ($canJoinRestaurants) {
            $sql = "SELECT d.id, d.name, d.ingredients, d.image_url, r.image_url AS restaurant_image, r.name AS restaurant_name FROM {$dishesTable} d LEFT JOIN restaurants r ON r.id = d.restaurant_id WHERE d.name LIKE :q OR d.ingredients LIKE :q OR r.name LIKE :q ORDER BY d.id DESC LIMIT 100";
        } else {
            $sql = "SELECT d.id, d.name, d.ingredients, d.image_url, NULL AS restaurant_name FROM {$dishesTable} d WHERE d.name LIKE :q OR d.ingredients LIKE :q ORDER BY d.id DESC LIMIT 100";
        }
        $stmt = $pdo->prepare($sql);
        $stmt->execute([':q' => $like]);
    }

    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);

    echo json_encode($rows, JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'DB error: ' . $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE);
}
