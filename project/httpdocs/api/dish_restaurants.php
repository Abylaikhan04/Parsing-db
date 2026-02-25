<?php
// dish_restaurants.php - Получить заведения где доступно конкретное блюдо
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

try {
    require __DIR__ . '/config.php';
} catch (Exception $e) {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
    exit;
}

if (!isset($_GET['dish_id'])) {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
    exit;
}

$dishId = (int)$_GET['dish_id'];

try {
    // Проверяем существование таблиц
    $tableCheck = $pdo->query("SHOW TABLES LIKE 'restaurant_dishes'");
    if ($tableCheck->rowCount() === 0) {
        echo json_encode([], JSON_UNESCAPED_UNICODE);
        exit;
    }
    
    // Получаем заведения которые предлагают это блюдо
    $sql = "
        SELECT 
            r.id,
            r.name,
            r.type,
            r.address,
            r.phone,
            r.cuisines,
            rd.price,
            r.latitude,
            r.longitude
        FROM restaurant_dishes rd
        INNER JOIN restaurants r ON rd.restaurant_id = r.id
        WHERE rd.dish_id = :dish_id
        ORDER BY rd.price ASC
    ";
    
    $stmt = $pdo->prepare($sql);
    $stmt->execute([':dish_id' => $dishId]);
    
    $restaurants = [];
    while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
        $row['id'] = (int)$row['id'];
        $row['price'] = isset($row['price']) ? (float)$row['price'] : 0.0;
        if (isset($row['latitude'])) {
            $row['latitude'] = (float)$row['latitude'];
        }
        if (isset($row['longitude'])) {
            $row['longitude'] = (float)$row['longitude'];
        }
        $restaurants[] = $row;
    }
    
    echo json_encode($restaurants, JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
}
