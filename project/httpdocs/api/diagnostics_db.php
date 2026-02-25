<?php
// diagnostics_db.php — lightweight DB diagnostics (no secrets)
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

error_reporting(E_ALL);
ini_set('display_errors', 0);
ini_set('log_errors', 1);

require __DIR__ . '/config.php';

if (!isset($pdo) || !$pdo) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'db_connection_failed',
        'details' => $DB_CONNECT_ERROR ?? 'DB connection is not available',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

function safeScalar(PDO $pdo, string $sql) {
    try {
        return $pdo->query($sql)->fetchColumn();
    } catch (Throwable $e) {
        return null;
    }
}

function safeCount(PDO $pdo, string $table): ?int {
    try {
        $stmt = $pdo->query("SELECT COUNT(*) FROM `{$table}`");
        return (int)$stmt->fetchColumn();
    } catch (Throwable $e) {
        return null;
    }
}

function safeTableExists(PDO $pdo, string $table): bool {
    try {
        $stmt = $pdo->prepare("SHOW TABLES LIKE ?");
        $stmt->execute([$table]);
        return (bool)$stmt->fetchColumn();
    } catch (Throwable $e) {
        return false;
    }
}

$dbName = safeScalar($pdo, 'SELECT DATABASE()');

$tables = ['dishes', 'restaurants', 'restaurant_dishes', 'route_data'];
$tableInfo = [];
foreach ($tables as $t) {
    $exists = safeTableExists($pdo, $t);
    $tableInfo[$t] = [
        'exists' => $exists,
        'count' => $exists ? safeCount($pdo, $t) : null,
    ];
}

// Quick join sanity checks
$joinDishIdWorks = safeScalar($pdo, 'SELECT 1 FROM restaurant_dishes rd INNER JOIN dishes d ON d.id = rd.dish_id LIMIT 1');

// Quick sample queries (avoid large output)
$sampleDoner = null;
try {
    $stmt = $pdo->prepare("SELECT id, name FROM dishes WHERE name LIKE ? LIMIT 5");
    $stmt->execute(['%донер%']);
    $sampleDoner = $stmt->fetchAll(PDO::FETCH_ASSOC);
} catch (Throwable $e) {
    $sampleDoner = null;
}

echo json_encode([
    'success' => true,
    'db' => [
        'database' => $dbName,
        'host' => $host ?? null,
    ],
    'tables' => $tableInfo,
    'checks' => [
        'dish_id_join_works' => (bool)$joinDishIdWorks,
    ],
    'samples' => [
        'dishes_like_doner' => $sampleDoner,
    ],
], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
