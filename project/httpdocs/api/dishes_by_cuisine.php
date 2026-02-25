<?php
// dishes_by_cuisine.php - Получить блюда по кухне
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

try {
    require __DIR__ . '/config.php';
} catch (Exception $e) {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
    exit;
}

if (!isset($_GET['cuisine'])) {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
    exit;
}

$cuisine = trim($_GET['cuisine']);

try {
    // Проверяем существование таблицы dishes
    $tableCheck = $pdo->query("SHOW TABLES LIKE 'dishes'");
    if ($tableCheck->rowCount() === 0) {
        echo json_encode([], JSON_UNESCAPED_UNICODE);
        exit;
    }
    
    // Получаем все колонки таблицы
    $columnsStmt = $pdo->query("SHOW COLUMNS FROM dishes");
    $columns = $columnsStmt->fetchAll(PDO::FETCH_COLUMN);
    
    // Проверяем какие поля доступны
    $hasName = in_array('name', $columns);
    $hasDescription = in_array('description', $columns);
    $hasCuisine = in_array('cuisine', $columns);
    $hasPrice = in_array('price', $columns);
    
    if (!$hasCuisine) {
        echo json_encode([], JSON_UNESCAPED_UNICODE);
        exit;
    }
    
    // Формируем SELECT в зависимости от доступных полей
    $selectFields = ['id'];
    if ($hasName) $selectFields[] = 'name';
    if ($hasDescription) $selectFields[] = 'description';
    if ($hasCuisine) $selectFields[] = 'cuisine';
    if ($hasPrice) $selectFields[] = 'price';
    
    $sql = "SELECT " . implode(', ', $selectFields) . " FROM dishes WHERE cuisine = :cuisine ORDER BY " . ($hasName ? 'name' : 'id') . " ASC";
    $stmt = $pdo->prepare($sql);
    $stmt->execute([':cuisine' => $cuisine]);
    
    $dishes = [];
    while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
        $row['id'] = (int)$row['id'];
        if (isset($row['price'])) {
            $row['price'] = (float)$row['price'];
        } else {
            $row['price'] = 0.0;
        }
        if (!isset($row['name'])) $row['name'] = 'Без названия';
        if (!isset($row['description'])) $row['description'] = '';
        $dishes[] = $row;
    }
    
    echo json_encode($dishes, JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
}
