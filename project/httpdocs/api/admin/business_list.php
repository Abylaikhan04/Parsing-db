<?php
/**
 * API для получения списка бизнес-заявок (для админов)
 * Endpoint: GET /api/admin/business_list.php
 *
 * Параметры:
 * - status: pending/active/rejected/all (по умолчанию: pending)
 * - page: номер страницы (по умолчанию: 1)
 * - limit: количество на странице (по умолчанию: 20)
 */

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/../config.php';

// CORS headers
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

try {
    // TODO: Добавить проверку админ-доступа

    $status = $_GET['status'] ?? 'pending';
    $page = max(1, (int)($_GET['page'] ?? 1));
    $limit = min(100, max(1, (int)($_GET['limit'] ?? 20)));
    $offset = ($page - 1) * $limit;

    // Базовый запрос
    $where = "WHERE u.type = 'business'";
    $params = [];

    if ($status !== 'all') {
        $where .= " AND r.business_status = ?";
        $params[] = $status;
    }

    // Получаем общее количество
    $countSql = "
        SELECT COUNT(*) as total
        FROM restaurants r
        JOIN users u ON u.restaurant_id = r.id
        $where
    ";
    $stmt = $pdo->prepare($countSql);
    $stmt->execute($params);
    $total = (int)$stmt->fetch(PDO::FETCH_ASSOC)['total'];

    // Получаем список
    $sql = "
        SELECT
            r.id as restaurant_id,
            r.name as restaurant_name,
            r.owner_name,
            r.type,
            r.cuisines,
            r.address,
            r.phone as restaurant_phone,
            r.status,
            r.business_status,
            r.rejection_reason,
            r.created_at,
            r.verified_at,
            u.id as user_id,
            u.name as user_name,
            u.email,
            u.phone as user_phone,
            (SELECT document_path FROM business_documents bd WHERE bd.restaurant_id = r.id ORDER BY id DESC LIMIT 1) as document_path
        FROM restaurants r
        JOIN users u ON u.restaurant_id = r.id
        $where
        ORDER BY r.created_at DESC
        LIMIT ? OFFSET ?
    ";

    $params[] = $limit;
    $params[] = $offset;

    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);
    $businesses = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Статистика
    $statsSql = "
        SELECT
            business_status,
            COUNT(*) as count
        FROM restaurants r
        JOIN users u ON u.restaurant_id = r.id
        WHERE u.type = 'business'
        GROUP BY business_status
    ";
    $stmt = $pdo->query($statsSql);
    $statsRaw = $stmt->fetchAll(PDO::FETCH_ASSOC);

    $stats = [
        'pending' => 0,
        'active' => 0,
        'rejected' => 0,
        'total' => 0
    ];
    foreach ($statsRaw as $row) {
        $stats[$row['business_status']] = (int)$row['count'];
        $stats['total'] += (int)$row['count'];
    }

    echo json_encode([
        'success' => true,
        'businesses' => $businesses,
        'pagination' => [
            'page' => $page,
            'limit' => $limit,
            'total' => $total,
            'pages' => ceil($total / $limit)
        ],
        'stats' => $stats
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    error_log("Business List Error: " . $e->getMessage());

    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Ошибка базы данных'
    ], JSON_UNESCAPED_UNICODE);
}

