<?php
// dishes.php
header('Content-Type: application/json; charset=utf-8');
error_reporting(E_ALL);
ini_set('display_errors', 0); // Не показываем ошибки в выводе
ini_set('log_errors', 1);

require __DIR__ . '/config.php';
require __DIR__ . '/_lang.php';
$lang = getLang(); // ru | kk | en

if (!$pdo) {
    http_response_code(500);
    echo json_encode([
        'error' => 'db_connection_failed',
        'message' => $DB_CONNECT_ERROR ?? 'Database connection failed',
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

/**
 * Определяем доступные колонки таблицы dishes.
 * Поддерживаем 2 схемы:
 *  - старая: name/category/ingredients/image_url
 *  - новая мультиязычная: name_ru/name_kk/name_en и т.п. + imageUrl
 */
function getTableColumns(PDO $pdo, string $table): array {
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM `{$table}`");
        $cols = [];
        while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
            if (!empty($row['Field'])) {
                $cols[$row['Field']] = true;
            }
        }
        return $cols;
    } catch (Throwable $e) {
        return [];
    }
}

$dishesCols = getTableColumns($pdo, 'dishes');

$rdCols = getTableColumns($pdo, 'restaurant_dishes');

$colName = isset($dishesCols["name_{$lang}"]) ? "name_{$lang}" : (isset($dishesCols['name']) ? 'name' : null);
$colCategory = isset($dishesCols["category_{$lang}"]) ? "category_{$lang}" : (isset($dishesCols['category']) ? 'category' : null);
$colIngredients = isset($dishesCols["ingredients_{$lang}"]) ? "ingredients_{$lang}" : (isset($dishesCols['ingredients']) ? 'ingredients' : null);
$colCuisine = isset($dishesCols["cuisine_{$lang}"]) ? "cuisine_{$lang}" : (isset($dishesCols['cuisine']) ? 'cuisine' : null);
$colImage = isset($dishesCols['imageUrl']) ? 'imageUrl' : (isset($dishesCols['image_url']) ? 'image_url' : null);

// restaurant_dishes может быть:
//  A) таблица-связка: dish_id + restaurant_id
//  B) таблица меню ресторана: name + restaurant_id (без dish_id)
$rdDishCol = isset($rdCols['dish_id']) ? 'dish_id' : (isset($rdCols['dishId']) ? 'dishId' : (isset($rdCols['dishID']) ? 'dishID' : null));
$rdRestaurantCol = isset($rdCols['restaurant_id']) ? 'restaurant_id' : (isset($rdCols['restaurantId']) ? 'restaurantId' : (isset($rdCols['restaurantID']) ? 'restaurantID' : null));
$rdNameCol = isset($rdCols['name']) ? 'name' : (isset($rdCols['dish_name']) ? 'dish_name' : (isset($rdCols['dishName']) ? 'dishName' : null));

$hasLinkByDishId = (bool)($rdDishCol && $rdRestaurantCol);
$hasLinkByName = (bool)(!$hasLinkByDishId && $rdRestaurantCol && $rdNameCol);

if (!$colName || !$colCategory) {
    http_response_code(500);
    echo json_encode([
        'error' => 'schema_error',
        'message' => 'Dishes table schema is missing required columns',
        'missing' => [
            'name' => $colName ? null : 'name',
            'category' => $colCategory ? null : 'category',
        ],
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$selectImage = $colImage ? "`{$colImage}` AS imageUrl" : "NULL AS imageUrl";
$selectIngredients = $colIngredients ? "`{$colIngredients}` AS ingredients" : "'' AS ingredients";

function _lc(string $s): string {
    return function_exists('mb_strtolower') ? mb_strtolower($s, 'UTF-8') : strtolower($s);
}

// Унифицируем сравнение строк между таблицами с разными collations.
// Важно: колляция должна существовать на сервере (utf8mb4_unicode_ci есть почти всегда).
$COMPARE_COLLATION = 'utf8mb4_unicode_ci';

$restaurantIdsSubquery = 'NULL';
if ($hasLinkByDishId) {
    $restaurantIdsSubquery = "(SELECT GROUP_CONCAT(DISTINCT rd.`{$rdRestaurantCol}`) FROM restaurant_dishes rd WHERE rd.`{$rdDishCol}` = d.id)";
} elseif ($hasLinkByName) {
    $restaurantIdsSubquery = "(SELECT GROUP_CONCAT(DISTINCT rd.`{$rdRestaurantCol}`) FROM restaurant_dishes rd WHERE rd.`{$rdNameCol}` COLLATE {$COMPARE_COLLATION} = d.`{$colName}` COLLATE {$COMPARE_COLLATION})";
}

// Если есть параметр поиска - возвращаем найденные блюда
if (isset($_GET['search']) && !empty(trim($_GET['search']))) {
    $search = trim($_GET['search']);
    $searchParam = '%' . $search . '%';
    $page = isset($_GET['page']) ? max(1, (int)$_GET['page']) : 1;
    $perPage = isset($_GET['per_page']) ? max(1, min(100, (int)$_GET['per_page'])) : 50;
    $offset = ($page - 1) * $perPage;

    try {
        // Сначала получаем блюда
        $sql = "
        SELECT
           id,
           price,
           {$selectImage},
       	`{$colName}`     AS name,
       	`{$colCategory}` AS category,
       	{$selectIngredients}
        FROM dishes
        WHERE `{$colName}` LIKE ?
      	OR `{$colCategory}` LIKE ?
       	OR " . ($colIngredients ? "`{$colIngredients}`" : "''") . " LIKE ?
        ORDER BY `{$colName}` ASC
        LIMIT ? OFFSET ?
";
        $stmt = $pdo->prepare($sql);
        $stmt->execute([$searchParam, $searchParam, $searchParam, $perPage, $offset]);

        $dishes = [];
        $dishIds = [];

        while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
            $dishIds[] = (int)$row['id'];
            $row['id'] = (int)$row['id'];
            $row['price'] = isset($row['price']) ? (float)$row['price'] : 0.0;
            $row['restaurants'] = []; // Инициализируем пустым массивом
            $dishes[$row['id']] = $row;
        }

        // Теперь получаем связи с ресторанами для найденных блюд
        if (!empty($dishIds) && $hasLinkByDishId) {
            $placeholders = implode(',', array_fill(0, count($dishIds), '?'));
            $sqlRest = "SELECT `{$rdDishCol}` AS dish_id, `{$rdRestaurantCol}` AS restaurant_id
                        FROM restaurant_dishes
                        WHERE `{$rdDishCol}` IN ($placeholders)";
            $stmtRest = $pdo->prepare($sqlRest);
            $stmtRest->execute($dishIds);

            while ($row = $stmtRest->fetch(PDO::FETCH_ASSOC)) {
                $dishId = (int)$row['dish_id'];
                $restId = (int)$row['restaurant_id'];
                if (isset($dishes[$dishId])) {
                    $dishes[$dishId]['restaurants'][] = $restId;
                }
            }
        } elseif (!empty($dishIds) && $hasLinkByName) {
            // Фолбэк: restaurant_dishes без dish_id — связываем по имени блюда
            $nameToIds = [];
            $names = [];
            foreach ($dishes as $dish) {
                $n = isset($dish['name']) ? trim((string)$dish['name']) : '';
                if ($n === '') continue;
                $key = _lc($n);
                $nameToIds[$key] = $nameToIds[$key] ?? [];
                $nameToIds[$key][] = (int)$dish['id'];
                $names[$key] = $n;
            }

            $uniqueNames = array_values($names);
            if (!empty($uniqueNames)) {
                $placeholders = implode(',', array_fill(0, count($uniqueNames), '?'));
                $sqlRest = "SELECT `{$rdNameCol}` AS dish_name, `{$rdRestaurantCol}` AS restaurant_id
                            FROM restaurant_dishes
                            WHERE `{$rdNameCol}` COLLATE {$COMPARE_COLLATION} IN ($placeholders)";
                $stmtRest = $pdo->prepare($sqlRest);
                $stmtRest->execute($uniqueNames);

                while ($row = $stmtRest->fetch(PDO::FETCH_ASSOC)) {
                    $dishName = trim((string)($row['dish_name'] ?? ''));
                    if ($dishName === '') continue;
                    $key = _lc($dishName);
                    $restId = (int)($row['restaurant_id'] ?? 0);
                    if ($restId <= 0 || empty($nameToIds[$key])) continue;
                    foreach ($nameToIds[$key] as $dishId) {
                        if (isset($dishes[$dishId])) {
                            $dishes[$dishId]['restaurants'][] = $restId;
                        }
                    }
                }
            }
        }

        // Преобразуем обратно в индексированный массив
        $dishes = array_values($dishes);

        // Считаем общее количество
         $sqlCount = "
SELECT COUNT(*) as total FROM dishes
WHERE `{$colName}` LIKE ?
    OR `{$colCategory}` LIKE ?
    OR " . ($colIngredients ? "`{$colIngredients}`" : "''") . " LIKE ?
";
        $stmtCount = $pdo->prepare($sqlCount);
        $stmtCount->execute([$searchParam, $searchParam, $searchParam]);
        $total = (int)$stmtCount->fetch(PDO::FETCH_ASSOC)['total'];

        $totalPages = ceil($total / $perPage);
        $response = [
            'data' => $dishes,
            'pagination' => [
                'page' => $page,
                'per_page' => $perPage,
                'total' => $total,
                'total_pages' => $totalPages,
                'has_more' => $page < $totalPages
            ]
        ];

        echo json_encode($response, JSON_UNESCAPED_UNICODE);
        exit;
    } catch (PDOException $e) {
        error_log("Dishes search error: " . $e->getMessage());
        http_response_code(500);
        echo json_encode([
            'error' => 'Database error',
            'details' => $e->getMessage(),
            'search' => $search
        ], JSON_UNESCAPED_UNICODE);
        exit;
    } catch (Exception $e) {
        error_log("Dishes search general error: " . $e->getMessage());
        http_response_code(500);
        echo json_encode(['error' => 'General error', 'details' => $e->getMessage()], JSON_UNESCAPED_UNICODE);
        exit;
    }
}

// Если запрошена кухня - возвращаем блюда по кухне
if (isset($_GET['cuisine'])) {
    $cuisine = trim($_GET['cuisine']);

    // Если в схеме нет cuisine*, используем category как замену (в старой схеме это фактически "кухня")
    $cuisineColumn = $colCuisine ?: $colCategory;

    try {
        $sql = "
SELECT
    id,
    price,
    {$selectImage},
    `{$colName}` AS name,
    `{$colCategory}` AS category
FROM dishes
WHERE `{$cuisineColumn}` = :cuisine
ORDER BY `{$colName}` ASC
";
        $stmt = $pdo->prepare($sql);
        $stmt->execute([':cuisine' => $cuisine]);

        $dishes = [];
        while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
            $row['id'] = (int)$row['id'];
            $row['price'] = isset($row['price']) ? (float)$row['price'] : 0.0;
            $dishes[] = $row;
        }

        echo json_encode($dishes, JSON_UNESCAPED_UNICODE);
        exit;
    } catch (PDOException $e) {
        http_response_code(500);
        echo json_encode(['error' => 'Database error', 'details' => $e->getMessage()], JSON_UNESCAPED_UNICODE);
        exit;
    }
}

// Если запрошено конкретное блюдо по id
if (isset($_GET['id'])) {
    $id = (int)$_GET['id'];

    $sql = "
SELECT
    d.id,
    d.price,
    " . ($colImage ? "d.`{$colImage}`" : "NULL") . " AS imageUrl,
    d.`{$colName}`     AS name,
    d.`{$colCategory}` AS category,
    " . ($colIngredients ? "d.`{$colIngredients}`" : "''") . " AS ingredients,
    {$restaurantIdsSubquery} AS restaurant_ids
FROM dishes d
WHERE d.id = :id
";

    try {
        $stmt = $pdo->prepare($sql);
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch(PDO::FETCH_ASSOC);
    } catch (PDOException $e) {
        http_response_code(500);
        echo json_encode([
            "error"   => "SQL error",
            "details" => $e->getMessage(),
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    if (!$row) {
        http_response_code(404);
        echo json_encode(["error" => "Dish not found"], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // Преобразуем restaurants
    if (!empty($row['restaurant_ids'])) {
        $restaurants = array_map('intval', explode(',', $row['restaurant_ids']));
    } else {
        $restaurants = [];
    }
    unset($row['restaurant_ids']);

    // типы
    $row['id']    = isset($row['id'])    ? (int)$row['id']    : null;
    $row['price'] = isset($row['price']) ? (float)$row['price'] : 0.0;

    $row['restaurants'] = $restaurants;

    echo json_encode($row, JSON_UNESCAPED_UNICODE);
    exit;
}

// Иначе — все блюда с пагинацией
$page = isset($_GET['page']) ? max(1, (int)$_GET['page']) : 1;
$perPage = isset($_GET['per_page']) ? max(1, min(1000, (int)$_GET['per_page'])) : 1000;
$offset = ($page - 1) * $perPage;

// Считаем общее количество
$sqlCount = "SELECT COUNT(*) as total FROM dishes";
try {
    $stmtCount = $pdo->query($sqlCount);
    $total = (int)$stmtCount->fetch(PDO::FETCH_ASSOC)['total'];
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(["error" => "Database error", "details" => $e->getMessage()], JSON_UNESCAPED_UNICODE);
    exit;
}

$sql = "
SELECT
    d.id,
    d.price,
    " . ($colImage ? "d.`{$colImage}`" : "NULL") . " AS imageUrl,
    d.`{$colName}`     AS name,
    d.`{$colCategory}` AS category,
    " . ($colIngredients ? "d.`{$colIngredients}`" : "''") . " AS ingredients,
    {$restaurantIdsSubquery} AS restaurant_ids
FROM dishes d
LIMIT :limit OFFSET :offset
";

try {
    $stmt = $pdo->prepare($sql);
    $stmt->bindValue(':limit', $perPage, PDO::PARAM_INT);
    $stmt->bindValue(':offset', $offset, PDO::PARAM_INT);
    $stmt->execute();
} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode([
        "error"   => "SQL error",
        "details" => $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$dishes = [];
while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
    if (!empty($row['restaurant_ids'])) {
        $restaurants = array_map('intval', explode(',', $row['restaurant_ids']));
    } else {
        $restaurants = [];
    }
    unset($row['restaurant_ids']);

    $row['id']    = isset($row['id'])    ? (int)$row['id']    : null;
    $row['price'] = isset($row['price']) ? (float)$row['price'] : 0.0;

    $row['restaurants'] = $restaurants;

    $dishes[] = $row;
}

$totalPages = ceil($total / $perPage);
$response = [
    'data' => $dishes,
    'pagination' => [
        'page' => $page,
        'per_page' => $perPage,
        'total' => $total,
        'total_pages' => $totalPages,
        'has_more' => $page < $totalPages
    ]
];

echo json_encode($response, JSON_UNESCAPED_UNICODE);
