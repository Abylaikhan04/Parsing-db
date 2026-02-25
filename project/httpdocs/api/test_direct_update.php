<?php
// Прямой тест UPDATE запроса
header('Content-Type: text/html; charset=utf-8');

require_once 'config.php';

echo "<h2>🔍 Диагностика UPDATE проблемы</h2>";

try {
    // 1. Текущие данные
    echo "<h3>1️⃣ Данные ДО обновления:</h3>";
    $stmt = $pdo->prepare("SELECT id, name, type, cuisines FROM restaurants WHERE id = 50");
    $stmt->execute();
    $before = $stmt->fetch(PDO::FETCH_ASSOC);
    echo "<pre>" . print_r($before, true) . "</pre>";
    
    // 2. Пробуем UPDATE
    echo "<h3>2️⃣ Выполняем UPDATE:</h3>";
    $sql = "UPDATE restaurants SET type = ?, cuisines = ? WHERE id = ?";
    $params = ['cafe', 'Казахская, Кавказская', 50];
    
    echo "<pre>SQL: $sql</pre>";
    echo "<pre>Params: " . print_r($params, true) . "</pre>";
    
    $stmt = $pdo->prepare($sql);
    $result = $stmt->execute($params);
    
    echo "<pre>Execute result: " . ($result ? 'TRUE' : 'FALSE') . "</pre>";
    echo "<pre>Affected rows: " . $stmt->rowCount() . "</pre>";
    echo "<pre>Error info: " . print_r($stmt->errorInfo(), true) . "</pre>";
    
    // 3. Данные ПОСЛЕ
    echo "<h3>3️⃣ Данные ПОСЛЕ обновления:</h3>";
    $stmt = $pdo->prepare("SELECT id, name, type, cuisines FROM restaurants WHERE id = 50");
    $stmt->execute();
    $after = $stmt->fetch(PDO::FETCH_ASSOC);
    echo "<pre>" . print_r($after, true) . "</pre>";
    
    // 4. Сравнение
    echo "<h3>4️⃣ Изменения:</h3>";
    echo "<table border='1' cellpadding='10'>";
    echo "<tr><th>Поле</th><th>ДО</th><th>ПОСЛЕ</th><th>Изменилось?</th></tr>";
    echo "<tr><td>type</td><td>{$before['type']}</td><td>{$after['type']}</td><td>" . ($before['type'] !== $after['type'] ? '✅ ДА' : '❌ НЕТ') . "</td></tr>";
    echo "<tr><td>cuisines</td><td>{$before['cuisines']}</td><td>{$after['cuisines']}</td><td>" . ($before['cuisines'] !== $after['cuisines'] ? '✅ ДА' : '❌ НЕТ') . "</td></tr>";
    echo "</table>";
    
    // 5. Информация о таблице
    echo "<h3>5️⃣ Структура таблицы:</h3>";
    $stmt = $pdo->query("DESCRIBE restaurants");
    $columns = $stmt->fetchAll(PDO::FETCH_ASSOC);
    echo "<table border='1' cellpadding='5'>";
    echo "<tr><th>Field</th><th>Type</th><th>Null</th><th>Key</th><th>Default</th></tr>";
    foreach ($columns as $col) {
        if (in_array($col['Field'], ['type', 'cuisines'])) {
            echo "<tr style='background: yellow;'>";
        } else {
            echo "<tr>";
        }
        echo "<td>{$col['Field']}</td>";
        echo "<td>{$col['Type']}</td>";
        echo "<td>{$col['Null']}</td>";
        echo "<td>{$col['Key']}</td>";
        echo "<td>{$col['Default']}</td>";
        echo "</tr>";
    }
    echo "</table>";
    
} catch (PDOException $e) {
    echo "<h3 style='color: red;'>❌ ОШИБКА:</h3>";
    echo "<pre>" . $e->getMessage() . "</pre>";
}
