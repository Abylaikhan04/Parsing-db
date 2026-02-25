<?php
header('Content-Type: text/html; charset=utf-8');
require_once __DIR__ . '/config.php';

echo "<h1>Проверка базы данных</h1>";
echo "<style>
    body { font-family: Arial; padding: 20px; background: #f5f5f5; }
    table { background: white; border-collapse: collapse; width: 100%; margin: 20px 0; }
    th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
    th { background: #21a038; color: white; }
    .success { color: green; font-weight: bold; }
    .error { color: red; font-weight: bold; }
    .section { background: white; padding: 20px; margin: 20px 0; border-radius: 8px; }
</style>";

try {
    // 1. Проверка таблицы dishes
    echo "<div class='section'>";
    echo "<h2>📊 Таблица DISHES</h2>";
    
    $dishCount = $pdo->query("SELECT COUNT(*) FROM dishes")->fetchColumn();
    echo "<p>Всего записей: <span class='success'>$dishCount</span></p>";
    
    if ($dishCount > 0) {
        echo "<h3>Первые 10 блюд:</h3>";
        $dishes = $pdo->query("SELECT * FROM dishes LIMIT 10")->fetchAll(PDO::FETCH_ASSOC);
        echo "<table>";
        echo "<tr><th>ID</th><th>Название</th><th>Описание</th><th>Кухня</th><th>Цена</th></tr>";
        foreach ($dishes as $dish) {
            $cuisine = $dish['cuisine'] ?: '<span class="error">NULL</span>';
            $price = $dish['price'] ?: '0';
            echo "<tr>
                <td>{$dish['id']}</td>
                <td>{$dish['name']}</td>
                <td>" . substr($dish['description'] ?? '', 0, 50) . "...</td>
                <td>$cuisine</td>
                <td>{$price} ₸</td>
            </tr>";
        }
        echo "</table>";
        
        // Статистика по кухням
        echo "<h3>Статистика по кухням:</h3>";
        $cuisineStats = $pdo->query("
            SELECT cuisine, COUNT(*) as cnt 
            FROM dishes 
            WHERE cuisine IS NOT NULL AND cuisine != '' 
            GROUP BY cuisine 
            ORDER BY cnt DESC
        ")->fetchAll(PDO::FETCH_ASSOC);
        
        if (count($cuisineStats) > 0) {
            echo "<table>";
            echo "<tr><th>Кухня</th><th>Количество блюд</th></tr>";
            foreach ($cuisineStats as $stat) {
                echo "<tr><td>{$stat['cuisine']}</td><td class='success'>{$stat['cnt']}</td></tr>";
            }
            echo "</table>";
        } else {
            echo "<p class='error'>⚠️ В таблице dishes нет блюд с заполненным полем 'cuisine'!</p>";
            echo "<p><strong>Решение:</strong> Запустите <a href='populate_test_data.php'>populate_test_data.php</a></p>";
        }
    } else {
        echo "<p class='error'>⚠️ Таблица dishes пуста!</p>";
        echo "<p><strong>Решение:</strong> Запустите <a href='populate_test_data.php'>populate_test_data.php</a></p>";
    }
    echo "</div>";
    
    // 2. Проверка таблицы restaurants
    echo "<div class='section'>";
    echo "<h2>🏪 Таблица RESTAURANTS</h2>";
    
    $restCount = $pdo->query("SELECT COUNT(*) FROM restaurants")->fetchColumn();
    echo "<p>Всего записей: <span class='success'>$restCount</span></p>";
    
    if ($restCount > 0) {
        echo "<h3>Первые 10 ресторанов:</h3>";
        $restaurants = $pdo->query("SELECT id, name, type, address FROM restaurants LIMIT 10")->fetchAll(PDO::FETCH_ASSOC);
        echo "<table>";
        echo "<tr><th>ID</th><th>Название</th><th>Тип</th><th>Адрес</th></tr>";
        foreach ($restaurants as $rest) {
            echo "<tr>
                <td>{$rest['id']}</td>
                <td>{$rest['name']}</td>
                <td>{$rest['type']}</td>
                <td>{$rest['address']}</td>
            </tr>";
        }
        echo "</table>";
    } else {
        echo "<p class='error'>⚠️ Таблица restaurants пуста!</p>";
    }
    echo "</div>";
    
    // 3. Проверка таблицы restaurant_dishes
    echo "<div class='section'>";
    echo "<h2>🔗 Таблица RESTAURANT_DISHES (связи)</h2>";
    
    $linkCount = $pdo->query("SELECT COUNT(*) FROM restaurant_dishes")->fetchColumn();
    echo "<p>Всего связей: <span class='success'>$linkCount</span></p>";
    
    if ($linkCount > 0) {
        echo "<h3>Первые 10 связей:</h3>";
        $links = $pdo->query("
            SELECT rd.id, r.name as restaurant, d.name as dish, rd.price 
            FROM restaurant_dishes rd
            JOIN restaurants r ON rd.restaurant_id = r.id
            JOIN dishes d ON rd.dish_id = d.id
            LIMIT 10
        ")->fetchAll(PDO::FETCH_ASSOC);
        
        echo "<table>";
        echo "<tr><th>ID</th><th>Ресторан</th><th>Блюдо</th><th>Цена</th></tr>";
        foreach ($links as $link) {
            echo "<tr>
                <td>{$link['id']}</td>
                <td>{$link['restaurant']}</td>
                <td>{$link['dish']}</td>
                <td>{$link['price']} ₸</td>
            </tr>";
        }
        echo "</table>";
    } else {
        echo "<p class='error'>⚠️ Нет связей между ресторанами и блюдами!</p>";
    }
    echo "</div>";
    
    // 4. Тестирование API
    echo "<div class='section'>";
    echo "<h2>🔌 Тестирование API</h2>";
    echo "<p><a href='cuisines.php' target='_blank'>📋 Открыть /api/cuisines.php</a></p>";
    echo "<p><a href='dishes_by_cuisine.php?cuisine=Европейская' target='_blank'>🍽️ Открыть /api/dishes_by_cuisine.php?cuisine=Европейская</a></p>";
    echo "<p><a href='restaurants.php' target='_blank'>🏪 Открыть /api/restaurants.php</a></p>";
    echo "</div>";
    
    // 5. Кнопка заполнения
    echo "<div class='section'>";
    echo "<h2>🚀 Действия</h2>";
    echo "<p><a href='populate_test_data.php' style='display: inline-block; background: #21a038; color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold;'>Заполнить тестовыми данными</a></p>";
    echo "<p><a href='../registr_login/Registr_login_profile_mainPage.html' style='display: inline-block; background: #3865f7; color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold; margin-left: 10px;'>Открыть сайт</a></p>";
    echo "</div>";
    
} catch (Exception $e) {
    echo "<div class='section'>";
    echo "<p class='error'>Ошибка подключения к БД: " . htmlspecialchars($e->getMessage()) . "</p>";
    echo "</div>";
}
?>
