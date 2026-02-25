<?php
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

try {
    require __DIR__ . '/config.php';
} catch (Exception $e) {
    http_response_code(500);
    error_log('Cuisines API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error'   => 'Ошибка подключения к базе данных.',
        'debug'   => $e->getMessage(),
        'file'    => $e->getFile(),
        'line'    => $e->getLine()
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // Проверяем таблицу dishes
    $tableCheck = $pdo->query("SHOW TABLES LIKE 'dishes'");
    if ($tableCheck->rowCount() === 0) {
        echo json_encode([
            'success' => true,
            'cuisines' => []
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Получаем колонки
    $columnsStmt = $pdo->query("SHOW COLUMNS FROM dishes");
    $columns = $columnsStmt->fetchAll(PDO::FETCH_COLUMN);

    // Меняем cuisine -> category
    if (!in_array('category', $columns)) {
        echo json_encode([
            'success' => true,
            'cuisines' => []
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Берём уникальные категории
    $sql = "SELECT DISTINCT category 
            FROM dishes 
            WHERE category IS NOT NULL AND category <> '' 
            ORDER BY category ASC";

    $stmt = $pdo->query($sql);
    
    $cuisines = [];
    while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
        $cuisines[] = $row['category'];
    }

    echo json_encode([
        'success' => true,
        'cuisines' => $cuisines,
        'count' => count($cuisines)
    ], JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    error_log('Cuisines API error: ' . $e->getMessage());
    echo json_encode([
        'success' => false,
        'error'   => 'Ошибка при загрузке кухонь.'
    ], JSON_UNESCAPED_UNICODE);
}
