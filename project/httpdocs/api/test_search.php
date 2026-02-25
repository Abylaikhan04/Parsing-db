<?php
// Тестовый файл для проверки поиска блюд
header('Content-Type: application/json; charset=utf-8');
error_reporting(E_ALL);
ini_set('display_errors', 1);

require __DIR__ . '/config.php';

$search = isset($_GET['search']) ? trim($_GET['search']) : '';

if (empty($search)) {
    echo json_encode(['error' => 'Search parameter is required']);
    exit;
}

try {
    // Простой тест подключения
    $testQuery = $pdo->query("SELECT 1");
    
    // Тест 1: Простой поиск блюд
    $searchParam = '%' . $search . '%';
    $sql = "SELECT id, name, category, price FROM dishes 
            WHERE name LIKE ? 
            LIMIT 5";
    
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$searchParam]);
    $dishes = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    // Тест 2: Если нашли блюда, получаем рестораны
    $result = [
        'success' => true,
        'search' => $search,
        'found' => count($dishes),
        'dishes' => $dishes
    ];
    
    if (!empty($dishes)) {
        $dishIds = array_column($dishes, 'id');
        $placeholders = implode(',', array_fill(0, count($dishIds), '?'));
        
        $sqlRest = "SELECT dish_id, restaurant_id FROM restaurant_dishes 
                    WHERE dish_id IN ($placeholders)";
        $stmtRest = $pdo->prepare($sqlRest);
        $stmtRest->execute($dishIds);
        $relations = $stmtRest->fetchAll(PDO::FETCH_ASSOC);
        
        $result['relations'] = $relations;
    }
    
    echo json_encode($result, JSON_UNESCAPED_UNICODE);
    
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'Database error',
        'message' => $e->getMessage(),
        'code' => $e->getCode(),
        'file' => $e->getFile(),
        'line' => $e->getLine()
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'error' => 'General error',
        'message' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
