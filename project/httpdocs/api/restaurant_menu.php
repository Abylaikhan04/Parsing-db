<?php
// api/restaurant_menu.php
header('Content-Type: application/json');

require_once __DIR__ . '/config.php';

if (!isset($pdo)) {
    http_response_code(500);
    echo json_encode(['error' => 'Database connection not available']);
    exit;
}


if (!isset($_GET['restaurant_id'])) {
    http_response_code(400);
    echo json_encode(['error' => 'restaurant_id parameter is required']);
    exit;
}

$restaurantId = $_GET['restaurant_id'];

try {
    // $pdo is already available from config.php
    
    // Проверяем существование таблицы restaurant_menu
    $tableCheck = $pdo->query("SHOW TABLES LIKE 'restaurant_menu'");
    if ($tableCheck->rowCount() === 0) {
        // Таблица не существует, возвращаем пустой массив
        echo json_encode([]);
        exit;
    }
    
    $stmt = $pdo->prepare("
        SELECT 
            d.name, 
            d.description, 
            rm.price 
        FROM restaurant_menu rm
        JOIN dishes d ON rm.dish_id = d.id
        WHERE rm.restaurant_id = ?
        ORDER BY d.name
    ");
    $stmt->execute([$restaurantId]);
    
    $menu = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    echo json_encode($menu, JSON_UNESCAPED_UNICODE);
    
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['error' => 'Database error: ' . $e->getMessage()]);
}
?>
