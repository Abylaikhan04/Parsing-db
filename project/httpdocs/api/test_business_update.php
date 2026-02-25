<?php
// Тестовый скрипт для проверки обновления ресторана
header('Content-Type: application/json; charset=utf-8');

require_once 'config.php';

echo "<h2>Тест обновления ресторана</h2>";

try {
    // 1. Проверяем наличие ресторана с ID 50
    $stmt = $pdo->prepare("SELECT * FROM restaurants WHERE id = 50");
    $stmt->execute();
    $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);
    
    echo "<h3>1. Текущие данные ресторана (ID=50):</h3>";
    echo "<pre>" . print_r($restaurant, true) . "</pre>";
    
    // 2. Проверяем пользователя
    $stmt = $pdo->prepare("SELECT * FROM users WHERE email = 'AboGmail@gmail.com'");
    $stmt->execute();
    $user = $stmt->fetch(PDO::FETCH_ASSOC);
    
    echo "<h3>2. Данные пользователя:</h3>";
    echo "<pre>" . print_r($user, true) . "</pre>";
    
    // 3. Пробуем обновить ресторан
    $testData = [
        'type' => 'cafe',
        'cuisines' => 'Казахская, Европейская'
    ];
    
    $updateFields = [];
    $params = [];
    
    if (isset($testData['type'])) {
        $updateFields[] = "type = ?";
        $params[] = $testData['type'];
    }
    if (isset($testData['cuisines'])) {
        $updateFields[] = "cuisines = ?";
        $params[] = $testData['cuisines'];
    }
    
    $params[] = 50; // restaurant_id
    
    echo "<h3>3. SQL запрос:</h3>";
    $sql = "UPDATE restaurants SET " . implode(", ", $updateFields) . " WHERE id = ?";
    echo "<pre>SQL: " . $sql . "</pre>";
    echo "<pre>Params: " . print_r($params, true) . "</pre>";
    
    $stmt = $pdo->prepare($sql);
    $result = $stmt->execute($params);
    
    echo "<h3>4. Результат UPDATE:</h3>";
    echo "<pre>Success: " . ($result ? 'YES' : 'NO') . "</pre>";
    echo "<pre>Affected rows: " . $stmt->rowCount() . "</pre>";
    
    // 5. Проверяем обновленные данные
    $stmt = $pdo->prepare("SELECT * FROM restaurants WHERE id = 50");
    $stmt->execute();
    $updatedRestaurant = $stmt->fetch(PDO::FETCH_ASSOC);
    
    echo "<h3>5. Данные после обновления:</h3>";
    echo "<pre>" . print_r($updatedRestaurant, true) . "</pre>";
    
} catch (PDOException $e) {
    echo "<h3>ОШИБКА:</h3>";
    echo "<pre>" . $e->getMessage() . "</pre>";
}
