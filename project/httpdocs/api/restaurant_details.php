<?php
/**
 * restaurant_details.php
 * API для получения полных данных одного ресторана
 * + базовая информация + меню + средняя цена по меню
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');



require __DIR__ . '/config.php';

$restaurantId = isset($_GET['id']) ? (int)$_GET['id'] : 0;
if ($restaurantId <= 0) {
    http_response_code(400);
    echo json_encode(['error' => 'Restaurant ID is required'], JSON_UNESCAPED_UNICODE);
    exit;
}

try {
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

    // Узнаём, какие поля реально есть в таблице restaurants
    $columnsStmt = $pdo->query("SHOW COLUMNS FROM restaurants");
    $existingColumns = $columnsStmt->fetchAll(PDO::FETCH_COLUMN);

    $desiredFields = [
        'id', 'name', 'owner_name', 'address', 'phone', 'email',
        'bin', 'type', 'cuisines', 'rating', 'avg_price',
        'image_url', 'img_url',
        'latitude', 'longitude', 'created_at', 'updated_at'
    ];

    $fieldsToSelect = array_intersect($desiredFields, $existingColumns);
    $fieldsSQL = implode(', ', $fieldsToSelect);

    $stmt = $pdo->prepare("
        SELECT {$fieldsSQL}
        FROM restaurants
        WHERE id = :id
        LIMIT 1
    ");
    $stmt->execute([':id' => $restaurantId]);
    $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$restaurant) {
        http_response_code(404);
        echo json_encode(['error' => 'Restaurant not found'], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Значения по умолчанию
    $defaults = [
        'id'         => $restaurantId,
        'name'       => null,
        'owner_name' => null,
        'address'    => null,
        'phone'      => null,
        'email'      => null,
        'bin'        => null,
        'type'       => 'Ресторан',
        'cuisines'   => null,
        'rating'     => 0,
        'avg_price'  => null,
        'latitude'   => null,
        'longitude'  => null,
        'image_url'  => null,
        'img_url'    => null,
        'created_at' => null,
        'updated_at' => null,
    ];

    $restaurant = array_merge($defaults, $restaurant);

    // Приведение типов
    $restaurant['id']        = (int)$restaurant['id'];
    $restaurant['rating']    = $restaurant['rating'] !== null ? (float)$restaurant['rating'] : 0;
    $restaurant['latitude']  = $restaurant['latitude'] !== null ? (float)$restaurant['latitude'] : null;
    $restaurant['longitude'] = $restaurant['longitude'] !== null ? (float)$restaurant['longitude'] : null;
    $restaurant['avg_price'] = $restaurant['avg_price'] !== null ? (float)$restaurant['avg_price'] : null;

    // Кухни
    if (!empty($restaurant['cuisines'])) {
        $cuisines = $restaurant['cuisines'];
        if (is_string($cuisines)) {
            $trimmed = trim($cuisines);
            if (strpos($trimmed, '[') === 0 && substr($trimmed, -1) === ']') {
                $parsed = json_decode($trimmed, true);
                $restaurant['cuisines'] = is_array($parsed)
                    ? $parsed
                    : explode(',', str_replace(['[', ']', '"'], '', $trimmed));
            } else {
                $restaurant['cuisines'] = array_map('trim', explode(',', $trimmed));
            }
        } elseif (!is_array($cuisines)) {
            $restaurant['cuisines'] = [];
        }
    } else {
        $restaurant['cuisines'] = [];
    }

    // If image_url is empty, try to load primary image from restaurant_images
    if (empty($restaurant['image_url'])) {
        // first prefer old img_url (back-compat)
        if (!empty($restaurant['img_url'])) {
            $restaurant['image_url'] = $restaurant['img_url'];
        } else {
            // try restaurant_images table (primary image)
            try {
                $imgStmt = $pdo->prepare("SELECT url FROM restaurant_images WHERE restaurant_id = :rid AND is_primary = 1 LIMIT 1");
                $imgStmt->execute([':rid' => $restaurantId]);
                $imgUrl = $imgStmt->fetchColumn();
                if ($imgUrl) {
                    $restaurant['image_url'] = $imgUrl;
                }
            } catch (Exception $e) {
                // ignore - table may not exist on some installs
            }
        }
    }

    // Подтягиваем меню для расчёта средней цены
    $menuStmt = $pdo->prepare("
        SELECT d.id, d.name, d.category, d.price, d.ingredients
        FROM restaurant_dishes rd
        INNER JOIN dishes d ON d.id = rd.dish_id
        WHERE rd.restaurant_id = :rid
    ");
    $menuStmt->execute([':rid' => $restaurantId]);
    $menu = $menuStmt->fetchAll(PDO::FETCH_ASSOC);

    $menuPrices = [];
    foreach ($menu as &$dish) {
        $dish['id']    = (int)$dish['id'];
        $dish['price'] = $dish['price'] !== null ? (float)$dish['price'] : 0.0;

        if ($dish['price'] > 0) {
            $menuPrices[] = $dish['price'];
        }

        // Разбор ingredients (если когда-то пригодится)
        if (!empty($dish['ingredients']) && is_string($dish['ingredients'])) {
            $trimmed = trim($dish['ingredients']);
            if (strpos($trimmed, '[') === 0) {
                $parsed = json_decode($trimmed, true);
                if (is_array($parsed)) {
                    $dish['ingredients'] = $parsed;
                }
            }
        }
    }
    unset($dish);

    // Если avg_price не задан от владельца — считаем по меню
    if (empty($restaurant['avg_price']) && count($menuPrices) > 0) {
        $restaurant['avg_price'] = round(array_sum($menuPrices) / count($menuPrices), 2);
        $restaurant['avg_price_source'] = 'from_menu';
    } else {
        $restaurant['avg_price_source'] = 'from_owner';
    }

    echo json_encode([
        'restaurant' => $restaurant,
        'menu'       => $menu,
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        'error'   => 'SQL error',
        'details' => $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE);
}
