<?php
// Тестовый скрипт для проверки данных в БД
header('Content-Type: text/html; charset=utf-8');
require __DIR__ . '/config.php';

echo "<h1>Проверка данных ЕРБ</h1>";

try {
    // Проверяем таблицу dishes
    echo "<h2>1. Проверка таблицы dishes</h2>";
    $tableCheck = $pdo->query("SHOW TABLES LIKE 'dishes'");
    if ($tableCheck->rowCount() === 0) {
        echo "<p style='color: red;'>❌ Таблица dishes не существует!</p>";
        exit;
    }
    echo "<p style='color: green;'>✓ Таблица dishes существует</p>";
    
    // Проверяем структуру
    echo "<h3>Структура таблицы:</h3>";
    $columns = $pdo->query("SHOW COLUMNS FROM dishes");
    echo "<ul>";
    while ($col = $columns->fetch(PDO::FETCH_ASSOC)) {
        echo "<li><strong>{$col['Field']}</strong> ({$col['Type']})</li>";
    }
    echo "</ul>";
    
    // Проверяем данные
    echo "<h3>Данные в таблице:</h3>";
    $count = $pdo->query("SELECT COUNT(*) as cnt FROM dishes")->fetch()['cnt'];
    echo "<p>Всего записей: <strong>$count</strong></p>";
    
    if ($count > 0) {
        // Показываем первые 10 записей
        $dishes = $pdo->query("SELECT id, name, cuisine FROM dishes LIMIT 10")->fetchAll(PDO::FETCH_ASSOC);
        echo "<table border='1' cellpadding='5' style='border-collapse: collapse;'>";
        echo "<tr><th>ID</th><th>Название</th><th>Кухня</th></tr>";
        foreach ($dishes as $dish) {
            $cuisine = $dish['cuisine'] ?? '<span style="color: red;">NULL</span>';
            echo "<tr><td>{$dish['id']}</td><td>{$dish['name']}</td><td>$cuisine</td></tr>";
        }
        echo "</table>";
        
        // Проверяем уникальные кухни
        echo "<h3>Уникальные кухни:</h3>";
        $cuisines = $pdo->query("SELECT DISTINCT cuisine FROM dishes WHERE cuisine IS NOT NULL AND cuisine != ''")->fetchAll(PDO::FETCH_COLUMN);
        if (count($cuisines) > 0) {
            echo "<ul>";
            foreach ($cuisines as $c) {
                $cnt = $pdo->query("SELECT COUNT(*) FROM dishes WHERE cuisine = " . $pdo->quote($c))->fetchColumn();
                echo "<li><strong>$c</strong> ($cnt блюд)</li>";
            }
            echo "</ul>";
        } else {
            echo "<p style='color: red;'>❌ Нет блюд с заполненным полем cuisine!</p>";
            echo "<p><strong>Решение:</strong> Добавьте значение cuisine для блюд в БД</p>";
        }
    }
    
    echo "<hr>";
    echo "<h2>Тестирование API</h2>";
    echo "<p><a href='cuisines.php' target='_blank'>Открыть /api/cuisines.php</a></p>";
    
} catch (Exception $e) {
    echo "<p style='color: red;'>Ошибка: " . htmlspecialchars($e->getMessage()) . "</p>";
}
