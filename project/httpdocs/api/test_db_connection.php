<?php
// test_db_connection.php - Диагностика подключения к БД
header('Content-Type: text/html; charset=utf-8');

echo "<!DOCTYPE html><html><head><meta charset='utf-8'><title>DB Connection Test</title>";
echo "<style>body{font-family:monospace;padding:20px;} .success{color:green;} .error{color:red;} .info{color:blue;} table{border-collapse:collapse;margin:10px 0;} td,th{border:1px solid #ccc;padding:5px;text-align:left;}</style>";
echo "</head><body>";

echo "<h1>🔍 Тест подключения к базе данных</h1>";

// Тест 1: Проверка PDO
echo "<h2>1. Проверка расширения PDO</h2>";
if (class_exists('PDO')) {
    echo "<p class='success'>✓ PDO доступен</p>";
    $drivers = PDO::getAvailableDrivers();
    echo "<p class='info'>Доступные драйверы: " . implode(', ', $drivers) . "</p>";
} else {
    echo "<p class='error'>✗ PDO не загружен!</p>";
    exit;
}

// Тест 2: Попытка подключения
echo "<h2>2. Попытка подключения к БД</h2>";

// Варианты подключения для тестирования
$attempts = [
    ['host' => 'localhost', 'user' => 'p-353140_restor_one_user', 'pass' => '23june1970', 'db' => 'p-353140_restor_one_db'],
    ['host' => '127.0.0.1', 'user' => 'p-353140_restor_one_user', 'pass' => '23june1970', 'db' => 'p-353140_restor_one_db'],
];

$pdo = null;
$successful_config = null;

foreach ($attempts as $index => $config) {
    $attempt_num = $index + 1;
    echo "<h3>Попытка #{$attempt_num}: {$config['host']}</h3>";
    
    try {
        $dsn = "mysql:host={$config['host']};dbname={$config['db']};charset=utf8mb4";
        $options = [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ];
        
        $test_pdo = new PDO($dsn, $config['user'], $config['pass'], $options);
        echo "<p class='success'>✓ Подключение успешно!</p>";
        echo "<p class='info'>DSN: {$dsn}</p>";
        echo "<p class='info'>User: {$config['user']}</p>";
        
        $pdo = $test_pdo;
        $successful_config = $config;
        break;
        
    } catch (PDOException $e) {
        echo "<p class='error'>✗ Ошибка: " . htmlspecialchars($e->getMessage()) . "</p>";
    }
}

if (!$pdo) {
    echo "<h2 class='error'>Не удалось подключиться ни одним из способов!</h2>";
    echo "<p>Проверьте:</p><ul>";
    echo "<li>Правильность имени пользователя БД</li>";
    echo "<li>Правильность пароля БД (проверьте в панели Plesk)</li>";
    echo "<li>Название базы данных</li>";
    echo "<li>Права пользователя на подключение</li>";
    echo "</ul>";
    exit;
}

// Тест 3: Список таблиц
echo "<h2>3. Список таблиц в базе данных</h2>";
try {
    $stmt = $pdo->query("SHOW TABLES");
    $tables = $stmt->fetchAll(PDO::FETCH_COLUMN);
    
    if (empty($tables)) {
        echo "<p class='error'>✗ Таблицы не найдены!</p>";
    } else {
        echo "<p class='success'>✓ Найдено таблиц: " . count($tables) . "</p>";
        echo "<ul>";
        foreach ($tables as $table) {
            echo "<li>" . htmlspecialchars($table) . "</li>";
        }
        echo "</ul>";
    }
    
    // Тест 4: Проверка ключевых таблиц
    echo "<h2>4. Проверка основных таблиц проекта</h2>";
    $required_tables = ['restaurants', 'dishes', 'restaurant_menu', 'users'];
    
    foreach ($required_tables as $table) {
        if (in_array($table, $tables)) {
            echo "<p class='success'>✓ Таблица '{$table}' существует</p>";
            
            // Подсчет записей
            $count_stmt = $pdo->query("SELECT COUNT(*) as cnt FROM `{$table}`");
            $count = $count_stmt->fetch()['cnt'];
            echo "<p class='info'>&nbsp;&nbsp;→ Записей: {$count}</p>";
            
            // Структура таблицы
            $struct_stmt = $pdo->query("DESCRIBE `{$table}`");
            $columns = $struct_stmt->fetchAll();
            echo "<details><summary>Показать структуру</summary><table>";
            echo "<tr><th>Field</th><th>Type</th><th>Null</th><th>Key</th><th>Default</th></tr>";
            foreach ($columns as $col) {
                echo "<tr>";
                echo "<td>" . htmlspecialchars($col['Field']) . "</td>";
                echo "<td>" . htmlspecialchars($col['Type']) . "</td>";
                echo "<td>" . htmlspecialchars($col['Null']) . "</td>";
                echo "<td>" . htmlspecialchars($col['Key']) . "</td>";
                echo "<td>" . htmlspecialchars($col['Default'] ?? 'NULL') . "</td>";
                echo "</tr>";
            }
            echo "</table></details>";
            
        } else {
            echo "<p class='error'>✗ Таблица '{$table}' НЕ существует!</p>";
        }
    }
    
    // Тест 5: Примеры данных
    echo "<h2>5. Примеры данных из таблиц</h2>";
    
    // Cuisines
    if (in_array('dishes', $tables)) {
        echo "<h3>Кухни (cuisines) из таблицы dishes:</h3>";
        $cuisine_stmt = $pdo->query("SELECT DISTINCT cuisine FROM dishes WHERE cuisine IS NOT NULL AND cuisine != '' LIMIT 10");
        $cuisines = $cuisine_stmt->fetchAll(PDO::FETCH_COLUMN);
        if (!empty($cuisines)) {
            echo "<p class='info'>Найдено кухонь: " . count($cuisines) . "</p>";
            echo "<ul>";
            foreach ($cuisines as $cuisine) {
                echo "<li>" . htmlspecialchars($cuisine) . "</li>";
            }
            echo "</ul>";
        } else {
            echo "<p class='error'>Кухни не найдены</p>";
        }
    }
    
    // Restaurant types
    if (in_array('restaurants', $tables)) {
        echo "<h3>Типы заведений из таблицы restaurants:</h3>";
        $type_stmt = $pdo->query("SELECT DISTINCT type FROM restaurants WHERE type IS NOT NULL AND type != '' LIMIT 10");
        $types = $type_stmt->fetchAll(PDO::FETCH_COLUMN);
        if (!empty($types)) {
            echo "<p class='info'>Найдено типов: " . count($types) . "</p>";
            echo "<ul>";
            foreach ($types as $type) {
                echo "<li>" . htmlspecialchars($type) . "</li>";
            }
            echo "</ul>";
        } else {
            echo "<p class='error'>Типы заведений не найдены</p>";
        }
        
        // Sample restaurants
        echo "<h3>Примеры ресторанов (первые 5):</h3>";
        $rest_stmt = $pdo->query("SELECT id, name, type, address FROM restaurants LIMIT 5");
        $restaurants = $rest_stmt->fetchAll();
        if (!empty($restaurants)) {
            echo "<table><tr><th>ID</th><th>Name</th><th>Type</th><th>Address</th></tr>";
            foreach ($restaurants as $rest) {
                echo "<tr>";
                echo "<td>" . htmlspecialchars($rest['id']) . "</td>";
                echo "<td>" . htmlspecialchars($rest['name']) . "</td>";
                echo "<td>" . htmlspecialchars($rest['type'] ?? 'N/A') . "</td>";
                echo "<td>" . htmlspecialchars($rest['address'] ?? 'N/A') . "</td>";
                echo "</tr>";
            }
            echo "</table>";
        }
    }
    
    // Тест 6: Рекомендации
    echo "<h2>6. ✅ Рекомендации</h2>";
    if ($successful_config) {
        echo "<div style='background:#f0f0f0;padding:15px;border-radius:5px;'>";
        echo "<p><strong>Используйте эти параметры в config.php:</strong></p>";
        echo "<pre>";
        echo "\$host = '" . htmlspecialchars($successful_config['host']) . "';\n";
        echo "\$user = '" . htmlspecialchars($successful_config['user']) . "';\n";
        echo "\$pass = '" . htmlspecialchars($successful_config['pass']) . "';\n";
        echo "\$db   = '" . htmlspecialchars($successful_config['db']) . "';\n";
        echo "</pre>";
        echo "</div>";
    }
    
} catch (PDOException $e) {
    echo "<p class='error'>Ошибка при работе с БД: " . htmlspecialchars($e->getMessage()) . "</p>";
}

echo "<hr><p><small>Тест завершён: " . date('Y-m-d H:i:s') . "</small></p>";
echo "</body></html>";
?>
