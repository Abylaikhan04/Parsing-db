<?php
/**
 * API аналитики для бизнес-кабинета
 * Возвращает:
 * - график выручки по периодам (день/неделя/месяц)
 * - KPI (выручка, средний чек, кол-во заказов)
 * - топ блюд за период
 */

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/config.php';
require_once __DIR__ . '/auth_helpers.php';

// CORS
$origin = $_SERVER['HTTP_ORIGIN'] ?? '*';
header("Access-Control-Allow-Origin: $origin");
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    http_response_code(405);
    echo json_encode(['success' => false, 'error' => 'Method Not Allowed']);
    exit;
}

try {
    // ===== AUTHENTICATION =====
    $user = getUserFromBearer($pdo);

    if (!$user || $user['type'] !== 'business') {
        http_response_code(401);
        echo json_encode(['success' => false, 'error' => 'Unauthorized']);
        exit;
    }

    $restaurantId = (int)$user['restaurant_id'];

    if (!$restaurantId) {
        echo json_encode(['success' => false, 'error' => 'Restaurant not linked']);
        exit;
    }

    // ===== PERIOD =====
    $period = $_GET['period'] ?? 'day';
    $allowedPeriods = ['day', 'week', 'month'];

    if (!in_array($period, $allowedPeriods)) {
        $period = 'day';
    }

    // ===== CALCULATE DATE RANGE =====
    switch ($period) {
        case 'day':
            $dateFrom = date('Y-m-d 00:00:00');
            $dateTo = date('Y-m-d 23:59:59');
            $groupBy = 'HOUR(o.created_at)';
            $labelFormat = '%H:00';
            break;

        case 'week':
            $dateFrom = date('Y-m-d 00:00:00', strtotime('monday this week'));
            $dateTo = date('Y-m-d 23:59:59', strtotime('sunday this week'));
            $groupBy = 'DATE(o.created_at)';
            $labelFormat = '%a'; // Mon, Tue, etc
            break;

        case 'month':
            $dateFrom = date('Y-m-01 00:00:00');
            $dateTo = date('Y-m-t 23:59:59');
            $groupBy = 'DAY(o.created_at)';
            $labelFormat = '%d'; // 1, 2, 3...
            break;
    }

    // ===== REVENUE CHART =====
    $stmt = $pdo->prepare("
        SELECT
            DATE_FORMAT(o.created_at, :labelFormat) as label,
            COALESCE(SUM(o.total_price), 0) as value
        FROM orders o
        WHERE o.restaurant_id = :restaurant_id
          AND o.created_at BETWEEN :date_from AND :date_to
          AND o.status IN ('completed', 'ready', 'cooking', 'accepted')
        GROUP BY $groupBy
        ORDER BY o.created_at ASC
    ");

    $stmt->execute([
        'restaurant_id' => $restaurantId,
        'date_from' => $dateFrom,
        'date_to' => $dateTo,
        'labelFormat' => $labelFormat
    ]);

    $revenueChart = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Ensure numeric values
    foreach ($revenueChart as &$point) {
        $point['value'] = (int)$point['value'];
    }

    // ===== SUMMARY KPI =====
    $stmt = $pdo->prepare("
        SELECT
            COALESCE(SUM(o.total_price), 0) as total_revenue,
            COALESCE(AVG(o.total_price), 0) as average_check,
            COUNT(o.id) as orders_count
        FROM orders o
        WHERE o.restaurant_id = :restaurant_id
          AND o.created_at BETWEEN :date_from AND :date_to
          AND o.status IN ('completed', 'ready', 'cooking', 'accepted')
    ");

    $stmt->execute([
        'restaurant_id' => $restaurantId,
        'date_from' => $dateFrom,
        'date_to' => $dateTo
    ]);

    $summary = $stmt->fetch(PDO::FETCH_ASSOC);

    $summary['total_revenue'] = (int)$summary['total_revenue'];
    $summary['average_check'] = (int)$summary['average_check'];
    $summary['orders_count'] = (int)$summary['orders_count'];

    // ===== TOP DISHES =====
    $stmt = $pdo->prepare("
        SELECT
            d.id as dish_id,
            d.name,
            d.image_url,
            SUM(oi.quantity) as count
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        JOIN dishes d ON d.id = oi.dish_id
        WHERE o.restaurant_id = :restaurant_id
          AND o.created_at BETWEEN :date_from AND :date_to
          AND o.status IN ('completed', 'ready', 'cooking', 'accepted')
        GROUP BY d.id
        ORDER BY count DESC
        LIMIT 5
    ");

    $stmt->execute([
        'restaurant_id' => $restaurantId,
        'date_from' => $dateFrom,
        'date_to' => $dateTo
    ]);

    $topDishes = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Ensure numeric values
    foreach ($topDishes as &$dish) {
        $dish['count'] = (int)$dish['count'];
    }

    // ===== RESPONSE =====
    echo json_encode([
        'success' => true,
        'period' => $period,
        'revenue_chart' => $revenueChart,
        'summary' => $summary,
        'top_dishes' => $topDishes
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database error: ' . $e->getMessage()
    ]);
}

