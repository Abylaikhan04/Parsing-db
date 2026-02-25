<?php
// /api/restaurants_list.php
header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/config.php';

$q = trim($_GET['q'] ?? '');

// БЕРЁМ ТОЛЬКО ТЕ ПОЛЯ, КОТОРЫЕ У ТЕБЯ ТОЧНО ЕСТЬ В ТАБЛИЦЕ restaurants
// Если какого-то нет (например, latitude / longitude / rating / type),
// можно убрать его из SELECT или заменить на NULL AS ...
$sql = "
    SELECT
        id,
        name,
        cuisines       AS cuisine,
        address        AS city,
        NULL           AS short_description,
        COALESCE(img_url, NULL) AS img_url,
        type,
        rating,
        latitude,
        longitude
    FROM restaurants
";

$params = [];

// Если есть строка поиска – фильтруем
if ($q !== '') {
    $sql .= " WHERE
        name      LIKE :q1
        OR address  LIKE :q2
        OR cuisines LIKE :q3
    ";
    $params[':q1'] = '%' . $q . '%';
    $params[':q2'] = '%' . $q . '%';
    $params[':q3'] = '%' . $q . '%';
}

$sql .= " ORDER BY id DESC LIMIT 200";

try {
    if (!empty($params)) {
        $stmt = $pdo->prepare($sql);
        $stmt->execute($params);
    } else {
        $stmt = $pdo->query($sql);
    }

    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    // Добавляем алиас image_url для совместимости с фронтендом
    foreach ($rows as &$row) {
        if (isset($row['img_url'])) {
            $row['image_url'] = $row['img_url'];
        }
    }
    unset($row);

    echo json_encode($rows, JSON_UNESCAPED_UNICODE);
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'DB error: ' . $e->getMessage(),
        'sql'   => $sql,
    ], JSON_UNESCAPED_UNICODE);
}
