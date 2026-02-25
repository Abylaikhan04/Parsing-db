<?php
/**
 * init_dishes_database.php
 * Скрипт для инициализации таблицы dishes с примерами блюд
 * 
 * Использование:
 * 1. Откройте в браузере: http://ваш-домен/api/init_dishes_database.php
 * 2. Или выполните через PHP CLI: php init_dishes_database.php
 */

header('Content-Type: text/html; charset=utf-8');

require __DIR__ . '/config.php';

echo "<h1>Инициализация базы данных блюд</h1>";

try {
    // Создание таблицы dishes
    echo "<h2>1. Создание таблицы dishes...</h2>";
    
    $createTable = "
    CREATE TABLE IF NOT EXISTS `dishes` (
      `id` INT(11) NOT NULL AUTO_INCREMENT,
      `name` VARCHAR(255) NOT NULL,
      `description` TEXT,
      `cuisine` VARCHAR(100) NOT NULL,
      `price` DECIMAL(10,2) DEFAULT 0.00,
      `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
      PRIMARY KEY (`id`),
      KEY `idx_cuisine` (`cuisine`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    ";
    
    $pdo->exec($createTable);
    echo "<p style='color: green;'>✓ Таблица dishes создана или уже существует</p>";
    
    // Проверяем есть ли данные
    $countStmt = $pdo->query("SELECT COUNT(*) as cnt FROM dishes");
    $count = $countStmt->fetch(PDO::FETCH_ASSOC)['cnt'];
    
    echo "<h2>2. Добавление блюд...</h2>";
    echo "<p>Текущее количество блюд: $count</p>";
    
    // Добавляем блюда
    $dishes = [
        ['name' => 'Бешбармак', 'description' => 'Традиционное казахское блюдо из отварного мяса и тонкой лапши', 'cuisine' => 'Казахская', 'price' => 2500.00],
        ['name' => 'Куырдак', 'description' => 'Жаркое из субпродуктов с луком и картофелем', 'cuisine' => 'Казахская', 'price' => 1800.00],
        ['name' => 'Баурсаки "1"кг', 'description' => 'Традиционная казахская выпечка - жареные в масле кусочки теста', 'cuisine' => 'Казахская', 'price' => 1200.00],
        ['name' => 'Манты', 'description' => 'Паровые пельмени с мясом и луком', 'cuisine' => 'Казахская', 'price' => 1500.00],
        ['name' => 'Лагман', 'description' => 'Густой суп с длинной лапшой, мясом и овощами', 'cuisine' => 'Казахская', 'price' => 1600.00],
        
        ['name' => 'Хачапури', 'description' => 'Грузинская лепешка с сыром и яйцом', 'cuisine' => 'Кавказская', 'price' => 1400.00],
        ['name' => 'Хинкали', 'description' => 'Грузинские пельмени с сочной начинкой', 'cuisine' => 'Кавказская', 'price' => 1800.00],
        ['name' => 'Шашлык', 'description' => 'Маринованное мясо, приготовленное на мангале', 'cuisine' => 'Кавказская', 'price' => 2200.00],
        ['name' => 'Долма', 'description' => 'Фаршированные виноградные листья с рисом и мясом', 'cuisine' => 'Кавказская', 'price' => 1600.00],
        ['name' => 'Чахохбили', 'description' => 'Тушеная курица в томатном соусе с травами', 'cuisine' => 'Кавказская', 'price' => 1900.00],
        
        ['name' => 'Паста Карбонара', 'description' => 'Итальянская паста со сливочным соусом и беконом', 'cuisine' => 'Европейская', 'price' => 2000.00],
        ['name' => 'Пицца Маргарита', 'description' => 'Классическая итальянская пицца с томатами и моцареллой', 'cuisine' => 'Европейская', 'price' => 1800.00],
        ['name' => 'Стейк Рибай', 'description' => 'Сочный говяжий стейк с мраморными прожилками', 'cuisine' => 'Европейская', 'price' => 4500.00],
        ['name' => 'Рататуй', 'description' => 'Французское овощное рагу из баклажанов, кабачков и томатов', 'cuisine' => 'Европейская', 'price' => 1500.00],
        ['name' => 'Лазанья', 'description' => 'Итальянская запеканка из слоев теста, мяса и сыра', 'cuisine' => 'Европейская', 'price' => 2200.00],
        
        ['name' => 'Суши сет', 'description' => 'Японские роллы с рисом, рыбой и овощами', 'cuisine' => 'Азиатская', 'price' => 3500.00],
        ['name' => 'Рамен', 'description' => 'Японский суп с лапшой, яйцом и мясом', 'cuisine' => 'Азиатская', 'price' => 2000.00],
        ['name' => 'Пад Тай', 'description' => 'Тайская рисовая лапша с креветками и арахисом', 'cuisine' => 'Азиатская', 'price' => 2200.00],
        ['name' => 'Том Ям', 'description' => 'Острый тайский суп с креветками и лемонграссом', 'cuisine' => 'Азиатская', 'price' => 1800.00],
        ['name' => 'Димсамы', 'description' => 'Китайские паровые пельмени с различными начинками', 'cuisine' => 'Азиатская', 'price' => 1600.00],
        
        ['name' => 'Плов', 'description' => 'Рис с мясом, морковью и специями', 'cuisine' => 'Узбекская', 'price' => 1800.00],
        ['name' => 'Самса', 'description' => 'Слоеные пирожки с мясом или овощами', 'cuisine' => 'Узбекская', 'price' => 600.00],
        ['name' => 'Шурпа', 'description' => 'Наваристый мясной суп с крупными кусками овощей', 'cuisine' => 'Узбекская', 'price' => 1500.00],
        ['name' => 'Нарын', 'description' => 'Конское мясо с домашней лапшой и бульоном', 'cuisine' => 'Узбекская', 'price' => 2000.00],
        ['name' => 'Мастава', 'description' => 'Густой рисовый суп с мясом и овощами', 'cuisine' => 'Узбекская', 'price' => 1400.00],
        
        ['name' => 'Бургер классический', 'description' => 'Сочная котлета, овощи и соус в булочке', 'cuisine' => 'Американская', 'price' => 1500.00],
        ['name' => 'Хот-дог', 'description' => 'Сосиска в булочке с горчицей и кетчупом', 'cuisine' => 'Американская', 'price' => 800.00],
        ['name' => 'Крылышки Баффало', 'description' => 'Острые куриные крылышки в пряном соусе', 'cuisine' => 'Американская', 'price' => 1600.00],
        ['name' => 'Стейк Нью-Йорк', 'description' => 'Классический американский стейк из говядины', 'cuisine' => 'Американская', 'price' => 4000.00],
        ['name' => 'Панкейки', 'description' => 'Американские блинчики с кленовым сиропом', 'cuisine' => 'Американская', 'price' => 1000.00]
    ];
    
    $insertStmt = $pdo->prepare("
        INSERT INTO dishes (name, description, cuisine, price) 
        VALUES (:name, :description, :cuisine, :price)
        ON DUPLICATE KEY UPDATE 
            description = VALUES(description),
            cuisine = VALUES(cuisine),
            price = VALUES(price)
    ");
    
    $added = 0;
    foreach ($dishes as $dish) {
        $insertStmt->execute($dish);
        $added++;
    }
    
    echo "<p style='color: green;'>✓ Добавлено/обновлено блюд: $added</p>";
    
    // Проверяем результат
    $countStmt = $pdo->query("SELECT COUNT(*) as cnt FROM dishes");
    $newCount = $countStmt->fetch(PDO::FETCH_ASSOC)['cnt'];
    
    echo "<h2>3. Результат</h2>";
    echo "<p>Всего блюд в базе: <strong>$newCount</strong></p>";
    
    // Показываем список кухонь
    $cuisinesStmt = $pdo->query("SELECT DISTINCT cuisine, COUNT(*) as cnt FROM dishes GROUP BY cuisine ORDER BY cuisine");
    echo "<h3>Кухни:</h3><ul>";
    while ($row = $cuisinesStmt->fetch(PDO::FETCH_ASSOC)) {
        echo "<li><strong>{$row['cuisine']}</strong>: {$row['cnt']} блюд</li>";
    }
    echo "</ul>";
    
    echo "<p style='color: green; font-size: 1.2em; font-weight: bold;'>✓ Инициализация завершена успешно!</p>";
    echo "<p><a href='../registr_login/Registr_login_profile_mainPage.html#erb'>Перейти к Единому Реестру Блюд</a></p>";
    
} catch (PDOException $e) {
    echo "<p style='color: red;'>✗ Ошибка: " . htmlspecialchars($e->getMessage()) . "</p>";
}
