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

$dishId = isset($_GET['dish_id']) ? (int)$_GET['dish_id'] : 0;

if ($dishId <= 0) {
    echo json_encode([
        'success' => false,
        'error'   => 'Некорректный идентификатор блюда.',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    // Берём заведения, где есть это блюдо
    $sql = "
        SELECT 
            r.id,
            r.name,
            r.address,
            r.phone,
            r.latitude,
            r.longitude,
            d.price
        FROM restaurant_dishes rd
        JOIN restaurants r ON rd.restaurant_id = r.id
        JOIN dishes d ON rd.dish_id = d.id
        WHERE rd.dish_id = :dish_id
        ORDER BY r.name
    ";

    $stmt = $pdo->prepare($sql);
    $stmt->execute([':dish_id' => $dishId]);
    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);

    echo json_encode([
        'success'     => true,
        'restaurants' => $rows,
        'count'       => count($rows),
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    error_log('ERB restaurants error: ' . $e->getMessage());

    echo json_encode([
        'success' => false,
        'error'   => 'Ошибка при загрузке заведений. Попробуйте позже.',
    ], JSON_UNESCAPED_UNICODE);
}
