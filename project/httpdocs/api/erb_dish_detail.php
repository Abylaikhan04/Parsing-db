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

// Получаем ID блюда
$dishId = isset($_GET['id']) ? intval($_GET['id']) : 0;

if ($dishId === 0) {
    echo json_encode([
        'success' => false,
        'error'   => 'Не передан ID блюда.'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // Получаем информацию о блюде
    $sql = "
        SELECT 
            id,
            name,
            category,
            price,
            description,
            ingredients,
            time_to_prepare,
            image_url
        FROM dishes
        WHERE id = :id
        LIMIT 1
    ";

    $stmt = $pdo->prepare($sql);
    $stmt->execute([':id' => $dishId]);
    $dish = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$dish) {
        echo json_encode([
            'success' => false,
            'error'   => 'Блюдо не найдено.'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    echo json_encode([
        'success' => true,
        'dish'    => $dish
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    error_log('ERB dish detail error: ' . $e->getMessage());

    echo json_encode([
        'success' => false,
        'error'   => 'Ошибка при загрузке информации о блюде. Попробуйте позже.',
    ], JSON_UNESCAPED_UNICODE);
}
