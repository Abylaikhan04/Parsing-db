<?php
/**
 * ═══════════════════════════════════════════════════════════════
 * 📊 БИЗНЕС-АНАЛИТИКА API
 * ═══════════════════════════════════════════════════════════════
 *
 * Назначение:
 * - Выручка за период (день/неделя/месяц)
 * - Средний чек
 * - Количество заказов
 * - Топ блюд
 * - Сравнение с прошлым периодом (% роста)
 *
 * Использование:
 * GET /api/business_analytics.php?period=day
 * Authorization: Bearer {user_id}
 *
 * Периоды: day | week | month
 * ═══════════════════════════════════════════════════════════════
 */

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// ═══════════════════════════════════════════════════════════════
// CORS
// ═══════════════════════════════════════════════════════════════
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// ═══════════════════════════════════════════════════════════════
// 1️⃣ АУТЕНТИФИКАЦИЯ
// ═══════════════════════════════════════════════════════════════
$user = getUserFromBearer($pdo);

if (!$user || $user['type'] !== 'business') {
    http_response_code(401);
    echo json_encode([
        'success' => false,
        'error' => 'Unauthorized'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$restaurantId = (int)$user['restaurant_id'];

if (!$restaurantId) {
    http_response_code(400);
    echo json_encode([
        'success' => false,
        'error' => 'Restaurant not linked'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// ═══════════════════════════════════════════════════════════════
// 2️⃣ ПЕРИОД
// ═══════════════════════════════════════════════════════════════
$period = $_GET['period'] ?? 'day';
$allowedPeriods = ['day', 'week', 'month'];

if (!in_array($period, $allowedPeriods)) {
    $period = 'day';
}

// Определяем временные рамки
switch ($period) {
    case 'day':
        $dateCondition = "DATE(o.created_at) = CURDATE()";
        $prevDateCondition = "DATE(o.created_at) = CURDATE() - INTERVAL 1 DAY";
        $groupBy = "HOUR(o.created_at)";
        $labelFormat = "CONCAT(LPAD(HOUR(o.created_at), 2, '0'), ':00')";
        break;

    case 'week':
        $dateCondition = "o.created_at >= CURDATE() - INTERVAL 6 DAY";
        $prevDateCondition = "o.created_at >= CURDATE() - INTERVAL 13 DAY
                              AND o.created_at < CURDATE() - INTERVAL 6 DAY";
        $groupBy = "DATE(o.created_at)";
        $labelFormat = "DATE_FORMAT(o.created_at, '%d.%m')";
        break;

    case 'month':
        $dateCondition = "o.created_at >= CURDATE() - INTERVAL 29 DAY";
        $prevDateCondition = "o.created_at >= CURDATE() - INTERVAL 59 DAY
                              AND o.created_at < CURDATE() - INTERVAL 29 DAY";
        $groupBy = "DATE(o.created_at)";
        $labelFormat = "DATE_FORMAT(o.created_at, '%d.%m')";
        break;
}

// Учитываемые статусы
$statusCondition = "o.status IN ('accepted', 'cooking', 'ready', 'completed')";

// ═══════════════════════════════════════════════════════════════
// 3️⃣ ОСНОВНАЯ СТАТИСТИКА (текущий период)
// ═══════════════════════════════════════════════════════════════
try {
    $stmt = $pdo->prepare("
        SELECT
            COUNT(*) AS orders_count,
            COALESCE(SUM(o.total_price), 0) AS revenue,
            COALESCE(AVG(o.total_price), 0) AS avg_check
        FROM orders o
        WHERE o.restaurant_id = ?
          AND $statusCondition
          AND $dateCondition
    ");
    $stmt->execute([$restaurantId]);
    $stats = $stmt->fetch(PDO::FETCH_ASSOC);

    // ═══════════════════════════════════════════════════════════════
    // 4️⃣ ПРЕДЫДУЩИЙ ПЕРИОД (для расчёта роста)
    // ═══════════════════════════════════════════════════════════════
    $stmt = $pdo->prepare("
        SELECT
            COALESCE(SUM(o.total_price), 0) AS revenue
        FROM orders o
        WHERE o.restaurant_id = ?
          AND $statusCondition
          AND $prevDateCondition
    ");
    $stmt->execute([$restaurantId]);
    $prevRevenue = (float)$stmt->fetchColumn();

    // Расчёт процента роста
    $growthPercent = null;
    if ($prevRevenue > 0) {
        $currentRevenue = (float)$stats['revenue'];
        $growthPercent = round((($currentRevenue - $prevRevenue) / $prevRevenue) * 100, 1);
    }

    // ═══════════════════════════════════════════════════════════════
    // 5️⃣ ГРАФИК (данные для барчарта)
    // ═══════════════════════════════════════════════════════════════
    $stmt = $pdo->prepare("
        SELECT
            $labelFormat AS label,
            COALESCE(SUM(o.total_price), 0) AS value
        FROM orders o
        WHERE o.restaurant_id = ?
          AND $statusCondition
          AND $dateCondition
        GROUP BY $groupBy
        ORDER BY o.created_at ASC
    ");
    $stmt->execute([$restaurantId]);
    $chartData = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Форматируем данные графика
    $chart = array_map(function($row) {
        return [
            'label' => (string)$row['label'],
            'value' => (float)$row['value']
        ];
    }, $chartData);

    // ═══════════════════════════════════════════════════════════════
    // 6️⃣ ТОП БЛЮД за период
    // ═══════════════════════════════════════════════════════════════
    $stmt = $pdo->prepare("
        SELECT
            d.id AS dish_id,
            d.name,
            d.image_url,
            SUM(oi.quantity) AS quantity
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        JOIN dishes d ON d.id = oi.dish_id
        WHERE o.restaurant_id = ?
          AND $statusCondition
          AND $dateCondition
        GROUP BY d.id, d.name, d.image_url
        ORDER BY quantity DESC
        LIMIT 5
    ");
    $stmt->execute([$restaurantId]);
    $topDishesData = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Форматируем топ блюд
    $topDishes = array_map(function($row) {
        return [
            'dish_id' => (int)$row['dish_id'],
            'name' => (string)$row['name'],
            'quantity' => (int)$row['quantity'],
            'image_url' => $row['image_url'] ? (string)$row['image_url'] : null
        ];
    }, $topDishesData);

    // ═══════════════════════════════════════════════════════════════
    // 7️⃣ ФИНАЛЬНЫЙ ОТВЕТ
    // ═══════════════════════════════════════════════════════════════
    echo json_encode([
        'success' => true,
        'period' => $period,
        'summary' => [
            'revenue' => (float)$stats['revenue'],
            'avg_check' => round((float)$stats['avg_check']),
            'orders_count' => (int)$stats['orders_count'],
            'growth_percent' => $growthPercent
        ],
        'chart' => $chart,
        'top_dishes' => $topDishes
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    error_log("Analytics API Error: " . $e->getMessage());

    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database error'
    ], JSON_UNESCAPED_UNICODE);
}

