<?php
/**
 * Скрипт для заполнения БД тестовыми данными
 * Создает блюда, рестораны и связи между ними
 */
header('Content-Type: application/json; charset=utf-8');
require_once __DIR__ . '/config.php';

try {
    // Проверяем существование таблиц
    $tables = ['dishes', 'restaurants', 'restaurant_dishes'];
    foreach ($tables as $table) {
        $check = $pdo->query("SHOW TABLES LIKE '$table'")->rowCount();
        if ($check === 0) {
            throw new Exception("Таблица $table не существует!");
        }
    }

    // Очищаем старые данные (опционально - раскомментируйте если нужно)
    // $pdo->exec("TRUNCATE TABLE restaurant_dishes");
    // $pdo->exec("TRUNCATE TABLE dishes");
    
    // Массив блюд по кухням (как в Yandex-Eda)
    $dishes = [
        // Европейская кухня
        ['name' => 'Цезарь с курицей', 'description' => 'Классический салат с курицей, пармезаном и соусом цезарь', 'cuisine' => 'Европейская', 'price' => 1500],
        ['name' => 'Паста Карбонара', 'description' => 'Спагетти с беконом, яйцом и сыром пармезан', 'cuisine' => 'Европейская', 'price' => 2000],
        ['name' => 'Стейк Рибай', 'description' => 'Мраморная говядина средней прожарки с соусом', 'cuisine' => 'Европейская', 'price' => 5500],
        ['name' => 'Греческий салат', 'description' => 'Свежие овощи, сыр фета, маслины', 'cuisine' => 'Европейская', 'price' => 1200],
        
        // Итальянская кухня
        ['name' => 'Маргарита', 'description' => 'Классическая пицца с томатами и моцареллой', 'cuisine' => 'Итальянская', 'price' => 1800],
        ['name' => 'Пепперони', 'description' => 'Пицца с пикантной салями пепперони', 'cuisine' => 'Итальянская', 'price' => 2200],
        ['name' => 'Равиоли со шпинатом', 'description' => 'Домашние равиоли с рикоттой и шпинатом', 'cuisine' => 'Итальянская', 'price' => 2500],
        ['name' => 'Тирамису', 'description' => 'Классический итальянский десерт', 'cuisine' => 'Итальянская', 'price' => 900],
        
        // Японская кухня
        ['name' => 'Филадельфия', 'description' => 'Ролл с лососем и сливочным сыром', 'cuisine' => 'Японская', 'price' => 1400],
        ['name' => 'Калифорния', 'description' => 'Ролл с крабом, авокадо и икрой тобико', 'cuisine' => 'Японская', 'price' => 1300],
        ['name' => 'Том Ям', 'description' => 'Острый тайский суп с морепродуктами', 'cuisine' => 'Японская', 'price' => 1800],
        ['name' => 'Мисо суп', 'description' => 'Традиционный японский суп', 'cuisine' => 'Японская', 'price' => 600],
        
        // Азиатская кухня
        ['name' => 'Pad Thai', 'description' => 'Тайская лапша с креветками и арахисом', 'cuisine' => 'Азиатская', 'price' => 1600],
        ['name' => 'Димсамы', 'description' => 'Паровые китайские пельмени ассорти', 'cuisine' => 'Азиатская', 'price' => 1200],
        ['name' => 'Курица в кисло-сладком соусе', 'description' => 'Хрустящая курица с овощами', 'cuisine' => 'Азиатская', 'price' => 1700],
        
        // Кавказская кухня
        ['name' => 'Хачапури по-аджарски', 'description' => 'Грузинская лепешка с сыром и яйцом', 'cuisine' => 'Кавказская', 'price' => 1400],
        ['name' => 'Хинкали', 'description' => 'Грузинские пельмени с мясом (5 шт)', 'cuisine' => 'Кавказская', 'price' => 1500],
        ['name' => 'Шашлык из баранины', 'description' => 'Сочный шашлык с луком и специями', 'cuisine' => 'Кавказская', 'price' => 2800],
        ['name' => 'Хачапури по-мегрельски', 'description' => 'Лепешка с сыром сулугуни', 'cuisine' => 'Кавказская', 'price' => 1200],
        
        // Американская кухня
        ['name' => 'Бургер классический', 'description' => 'Говяжья котлета, сыр, овощи, фирменный соус', 'cuisine' => 'Американская', 'price' => 1300],
        ['name' => 'Чизбургер', 'description' => 'Двойная котлета с сыром чеддер', 'cuisine' => 'Американская', 'price' => 1600],
        ['name' => 'Картофель фри', 'description' => 'Золотистый картофель с соусом', 'cuisine' => 'Американская', 'price' => 500],
        ['name' => 'Куриные крылышки BBQ', 'description' => 'Острые крылышки с соусом барбекю', 'cuisine' => 'Американская', 'price' => 1100],
        
        // Узбекская кухня
        ['name' => 'Плов', 'description' => 'Традиционный узбекский плов с бараниной', 'cuisine' => 'Узбекская', 'price' => 1500],
        ['name' => 'Лагман', 'description' => 'Лапша с мясом и овощами', 'cuisine' => 'Узбекская', 'price' => 1400],
        ['name' => 'Манты', 'description' => 'Паровые пельмени с мясом (4 шт)', 'cuisine' => 'Узбекская', 'price' => 1200],
        ['name' => 'Самса', 'description' => 'Слоеная выпечка с мясом (3 шт)', 'cuisine' => 'Узбекская', 'price' => 800],
    ];

    // Вставляем блюда
    $dishIds = [];
    $insertDish = $pdo->prepare("
        INSERT INTO dishes (name, description, cuisine, price) 
        VALUES (?, ?, ?, ?)
        ON DUPLICATE KEY UPDATE 
            description = VALUES(description),
            cuisine = VALUES(cuisine),
            price = VALUES(price)
    ");
    
    foreach ($dishes as $dish) {
        $insertDish->execute([
            $dish['name'],
            $dish['description'],
            $dish['cuisine'],
            $dish['price']
        ]);
        $dishIds[$dish['name']] = $pdo->lastInsertId() ?: 
            $pdo->query("SELECT id FROM dishes WHERE name = " . $pdo->quote($dish['name']))->fetchColumn();
    }

    // Создаем связи блюд с ресторанами
    // Получаем существующие рестораны
    $restaurants = $pdo->query("SELECT id, name, type FROM restaurants LIMIT 20")->fetchAll(PDO::FETCH_ASSOC);
    
    if (count($restaurants) > 0) {
        $insertLink = $pdo->prepare("
            INSERT IGNORE INTO restaurant_dishes (restaurant_id, dish_id, price) 
            VALUES (?, ?, ?)
        ");
        
        $linkCount = 0;
        foreach ($restaurants as $restaurant) {
            // Для каждого ресторана добавляем случайные блюда
            $restaurantDishes = array_rand($dishIds, min(8, count($dishIds)));
            if (!is_array($restaurantDishes)) {
                $restaurantDishes = [$restaurantDishes];
            }
            
            foreach ($restaurantDishes as $key) {
                $dishName = array_keys($dishIds)[$key];
                $dishId = $dishIds[$dishName];
                
                // Цена в ресторане = базовая цена ± 20%
                $baseDish = array_values(array_filter($dishes, fn($d) => $d['name'] === $dishName))[0];
                $restaurantPrice = $baseDish['price'] + rand(-200, 500);
                
                $insertLink->execute([
                    $restaurant['id'],
                    $dishId,
                    $restaurantPrice
                ]);
                $linkCount++;
            }
        }
        
        echo json_encode([
            'success' => true,
            'message' => 'База данных успешно заполнена!',
            'stats' => [
                'dishes_added' => count($dishIds),
                'restaurants_found' => count($restaurants),
                'links_created' => $linkCount
            ]
        ], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    } else {
        echo json_encode([
            'success' => false,
            'message' => 'Блюда добавлены, но рестораны не найдены в БД',
            'stats' => [
                'dishes_added' => count($dishIds),
                'restaurants_found' => 0
            ]
        ], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    }

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
}
