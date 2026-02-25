<?php
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

try {
    require __DIR__ . '/config.php';
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Config error',
        'debug' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// Проверяем, передана ли кухня или поиск
$cuisine = isset($_GET['cuisine']) ? trim($_GET['cuisine']) : '';
$search = isset($_GET['search']) ? trim($_GET['search']) : '';

// Если ничего не передано
if ($cuisine === '' && $search === '') {
    echo json_encode([
        'success' => false,
        'error'   => 'Не передано название кухни или поисковый запрос.'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // Формируем SQL запрос
    if ($search !== '') {
        // Поиск по названию блюда
        $sql = "
            SELECT 
                id,
                name,
                category,
                price,
                description,
                image_url
            FROM dishes
            WHERE name LIKE :search
            ORDER BY name
        ";
        $stmt = $pdo->prepare($sql);
        $stmt->execute([':search' => '%' . $search . '%']);
    } else {
        // Берём блюда по точному совпадению категории
        $sql = "
            SELECT 
                id,
                name,
                category,
                price,
                description,
                image_url
            FROM dishes
            WHERE category = :cuisine
            ORDER BY name
        ";
        $stmt = $pdo->prepare($sql);
        $stmt->execute([':cuisine' => $cuisine]);
    }
    
    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);

    echo json_encode([
        'success' => true,
        'dishes'  => $rows,
        'count'   => count($rows),
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    error_log('ERB dishes error: ' . $e->getMessage());

    echo json_encode([
        'success' => false,
        'error'   => 'Ошибка при загрузке блюд. Попробуйте позже.',
    ], JSON_UNESCAPED_UNICODE);
}
