<?php
header('Content-Type: application/json; charset=utf-8');
require __DIR__ . '/config.php';

/**
 * ⚠️ ВРЕМЕННО
 * Здесь должна быть проверка admin-пользователя
 * (например user.type == 'admin')
 */

$stmt = $pdo->query("
    SELECT
        rr.id,
        rr.reason,
        rr.comment,
        rr.created_at,
        r.id AS restaurant_id,
        r.name AS restaurant_name,
        u.id AS user_id,
        u.name AS user_name
    FROM restaurant_reports rr
    JOIN restaurants r ON r.id = rr.restaurant_id
    LEFT JOIN users u ON u.id = rr.user_id
    ORDER BY rr.created_at DESC
");

echo json_encode([
    'reports' => $stmt->fetchAll()
], JSON_UNESCAPED_UNICODE);
