<?php
/**
 * search_dishes_with_restaurants.php
 * 
 * Поиск блюд с группировкой по ресторанам
 * Возвращает рестораны, которые имеют искомое блюдо, 
 * и список всех найденных блюд для каждого ресторана
 * 
 * Параметры:
 * - search: название блюда для поиска
 * - per_page: количество ресторанов на страницу (default: 50)
 * - page: номер страницы (default: 1)
 * 
 * Формат ответа:
 * {
 *   "success": true,
 *   "restaurants": [
 *     {
 *       "id": 5,
 *       "name": "Донер на Абая",
 *       "address": "...",
 *       "type": "Ресторан",
 *       "rating": 4.5,
 *       "avg_price": 3500,
 *       "cuisines": "Турецкая кухня",
 *       "latitude": 43.23,
 *       "longitude": 76.89,
 *       "dishes": [
 *         {"id": 1, "name": "Донер стандарт", "price": 2800, "category": "..."},
 *         {"id": 2, "name": "Донер двойной", "price": 3500, "category": "..."}
 *       ]
 *     }
 *   ],
 *   "total_restaurants": 10,
 *   "total_dishes": 25
 * }
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
error_reporting(E_ALL);
ini_set('display_errors', 0);
ini_set('log_errors', 1);

try {
    require __DIR__ . '/config.php';
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database connection failed',
        'details' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

if (!isset($pdo) || !$pdo) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database connection failed',
        'details' => $DB_CONNECT_ERROR ?? 'DB connection is not available'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

function _getTableColumns(PDO $pdo, string $table): array {
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM `{$table}`");
        $cols = [];
        while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
            if (!empty($row['Field'])) $cols[$row['Field']] = true;
        }
        return $cols;
    } catch (Throwable $e) {
        return [];
    }
}

$dishesCols = _getTableColumns($pdo, 'dishes');
$rdCols = _getTableColumns($pdo, 'restaurant_dishes');

// dishes schema
$dishNameCol = isset($dishesCols['name']) ? 'name' : (isset($dishesCols['name_ru']) ? 'name_ru' : (isset($dishesCols['name_en']) ? 'name_en' : null));
$dishCategoryCol = isset($dishesCols['category']) ? 'category' : (isset($dishesCols['category_ru']) ? 'category_ru' : (isset($dishesCols['category_en']) ? 'category_en' : null));
$dishIngredientsCol = isset($dishesCols['ingredients']) ? 'ingredients' : (isset($dishesCols['ingredients_ru']) ? 'ingredients_ru' : null);
$dishImageCol = isset($dishesCols['image_url']) ? 'image_url' : (isset($dishesCols['imageUrl']) ? 'imageUrl' : null);

if (!$dishNameCol) {
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Schema error',
        'details' => 'dishes table has no name column'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// restaurant_dishes schema variants
$rdDishCol = isset($rdCols['dish_id']) ? 'dish_id' : (isset($rdCols['dishId']) ? 'dishId' : (isset($rdCols['dishID']) ? 'dishID' : null));
$rdRestaurantCol = isset($rdCols['restaurant_id']) ? 'restaurant_id' : (isset($rdCols['restaurantId']) ? 'restaurantId' : (isset($rdCols['restaurantID']) ? 'restaurantID' : null));
$rdNameCol = isset($rdCols['name']) ? 'name' : (isset($rdCols['dish_name']) ? 'dish_name' : (isset($rdCols['dishName']) ? 'dishName' : null));
$rdCategoryCol = isset($rdCols['category']) ? 'category' : null;
$rdPriceCol = isset($rdCols['price']) ? 'price' : null;
$rdImageCol = isset($rdCols['image_url']) ? 'image_url' : (isset($rdCols['imageUrl']) ? 'imageUrl' : null);

// dish-id link may exist but be broken (ids don't match dishes.id). We keep name-link as fallback when available.
$hasLinkByDishId = (bool)($rdDishCol && $rdRestaurantCol);
$hasLinkByName = (bool)($rdRestaurantCol && $rdNameCol);

function _linkByDishIdWorks(PDO $pdo, string $rdDishCol, string $rdRestaurantCol): bool {
    try {
        $sql = "SELECT 1 FROM restaurant_dishes rd INNER JOIN dishes d ON d.id = rd.`{$rdDishCol}` LIMIT 1";
        $stmt = $pdo->query($sql);
        return (bool)$stmt->fetchColumn();
    } catch (Throwable $e) {
        return false;
    }
}

// If dish-id link exists but doesn't produce any join rows, switch to name-link when possible.
if ($hasLinkByDishId && $hasLinkByName) {
    if (!_linkByDishIdWorks($pdo, $rdDishCol, $rdRestaurantCol)) {
        error_log("⚠️ restaurant_dishes.dish_id exists but join to dishes returns 0; using name-based linking");
        $hasLinkByDishId = false;
    }
}

// Унифицируем сравнение строк между таблицами с разными collations.
$COMPARE_COLLATION = 'utf8mb4_unicode_ci';

// Функция очистки строки от невидимых Unicode символов (Zero Width Space, etc.)
function cleanInvisibleChars(string $str): string {
    // Удаляем: Zero Width Space (U+200B), Zero Width Non-Joiner (U+200C), 
    // Zero Width Joiner (U+200D), Word Joiner (U+2060), BOM (U+FEFF), 
    // и другие невидимые символы
    $invisibleChars = [
        "\xE2\x80\x8B", // U+200B Zero Width Space
        "\xE2\x80\x8C", // U+200C Zero Width Non-Joiner
        "\xE2\x80\x8D", // U+200D Zero Width Joiner
        "\xE2\x81\xA0", // U+2060 Word Joiner
        "\xEF\xBB\xBF", // U+FEFF BOM
        "\xC2\xAD",     // U+00AD Soft Hyphen
        "\xE2\x80\x8E", // U+200E Left-to-Right Mark
        "\xE2\x80\x8F", // U+200F Right-to-Left Mark
    ];
    return str_replace($invisibleChars, '', $str);
}

// Проверка параметра поиска
if (!isset($_GET['search']) || empty(trim($_GET['search']))) {
    echo json_encode([
        'success' => false,
        'error' => 'Search parameter is required'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$search = cleanInvisibleChars(trim($_GET['search']));
$searchParam = '%' . $search . '%';

// Support searching multiple dish terms in one query (e.g. "плов лагман" or "плов, лагман").
// We split by whitespace/commas and match ANY token.
$rawTokens = preg_split('/[\s,]+/u', $search, -1, PREG_SPLIT_NO_EMPTY);
$rawTokens = is_array($rawTokens) ? $rawTokens : [];
$rawTokens = array_values(array_unique(array_map('trim', $rawTokens)));
// Avoid extremely broad queries and keep SQL size bounded.
$rawTokens = array_slice(array_filter($rawTokens, fn($t) => $t !== ''), 0, 6);
$searchTokens = array_map(fn($t) => '%' . $t . '%', $rawTokens);
if (empty($searchTokens)) {
    $searchTokens = [$searchParam];
}

error_log('Search tokens: ' . implode(' | ', $rawTokens));

$page = isset($_GET['page']) ? max(1, (int)$_GET['page']) : 1;
$perPage = isset($_GET['per_page']) ? max(1, min(100, (int)$_GET['per_page'])) : 50;
$offset = ($page - 1) * $perPage;
$debug = (isset($_GET['debug']) && (string)$_GET['debug'] === '1');

function _safeCount(PDO $pdo, string $table): ?int {
    try {
        $stmt = $pdo->query("SELECT COUNT(*) FROM `{$table}`");
        return (int)$stmt->fetchColumn();
    } catch (Throwable $e) {
        return null;
    }
}

function _safeScalar(PDO $pdo, string $sql) {
    try {
        return $pdo->query($sql)->fetchColumn();
    } catch (Throwable $e) {
        return null;
    }
}

function _debugMeta(PDO $pdo, array $rdCols, array $dishesCols, bool $hasLinkByDishId, bool $hasLinkByName): array {
    $dbName = _safeScalar($pdo, 'SELECT DATABASE()');
    $dishesCount = _safeCount($pdo, 'dishes');
    $restaurantsCount = _safeCount($pdo, 'restaurants');
    $rdCount = _safeCount($pdo, 'restaurant_dishes');
    $joinAny = _safeScalar($pdo, 'SELECT 1 FROM restaurant_dishes rd INNER JOIN dishes d ON d.id = rd.dish_id LIMIT 1');

    return [
        'db' => $dbName,
        'counts' => [
            'dishes' => $dishesCount,
            'restaurants' => $restaurantsCount,
            'restaurant_dishes' => $rdCount,
        ],
        'link' => [
            'hasLinkByDishId' => $hasLinkByDishId,
            'hasLinkByName' => $hasLinkByName,
            'dishIdJoinWorks' => (bool)$joinAny,
        ],
        'rdCols' => array_keys($rdCols),
        'dishesCols' => array_keys($dishesCols),
    ];
}

// Отладочная информация
error_log("=== DISH SEARCH DEBUG ===");
error_log("Search query: " . $search);
error_log("Search param: " . $searchParam);
error_log("Page: $page, Per page: $perPage, Offset: $offset");

try {
    // ШАГ 1: Найти все блюда, соответствующие поисковому запросу
     $selectImage = $dishImageCol ? "`{$dishImageCol}` AS image_url" : "NULL AS image_url";
     $selectCategory = $dishCategoryCol ? "`{$dishCategoryCol}` AS category" : "NULL AS category";
     $selectIngredients = $dishIngredientsCol ? "`{$dishIngredientsCol}` AS ingredients" : "'' AS ingredients";

     // Функция SQL для очистки от невидимых символов (Zero Width Space и др.)
     // U+200B = 0xE2808B в UTF-8
     $cleanName = "REPLACE(REPLACE(REPLACE(`{$dishNameCol}`, CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''), CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''), CHAR(0xC2, 0xAD USING utf8mb4), '')";
     $cleanCategory = $dishCategoryCol 
         ? "REPLACE(REPLACE(REPLACE(`{$dishCategoryCol}`, CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''), CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''), CHAR(0xC2, 0xAD USING utf8mb4), '')" 
         : "''";
     $cleanIngredients = $dishIngredientsCol 
         ? "REPLACE(REPLACE(REPLACE(`{$dishIngredientsCol}`, CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''), CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''), CHAR(0xC2, 0xAD USING utf8mb4), '')" 
         : "''";

     // IMPORTANT: Use positional placeholders. Reusing the same named placeholder multiple times
     // can trigger SQLSTATE[HY093] on some PDO MySQL configurations.
     $whereParts = [];
     $whereParams = [];
     foreach ($searchTokens as $tokenLike) {
         $whereParts[] = "({$cleanName} LIKE ? OR {$cleanCategory} LIKE ? OR {$cleanIngredients} LIKE ?)";
         // same token used for name/category/ingredients
         $whereParams[] = $tokenLike;
         $whereParams[] = $tokenLike;
         $whereParams[] = $tokenLike;
     }

     $sqlDishes = "SELECT id, `{$dishNameCol}` AS name, {$selectCategory}, price, {$selectIngredients}, {$selectImage}
                        FROM dishes 
                        WHERE " . implode(' OR ', $whereParts) . "
                        ORDER BY `{$dishNameCol}` ASC";
    
    $stmtDishes = $pdo->prepare($sqlDishes);
    $stmtDishes->execute($whereParams);
    
    $foundDishes = [];
    $dishIds = [];
    
    while ($row = $stmtDishes->fetch(PDO::FETCH_ASSOC)) {
        $dishId = (int)$row['id'];
        $dishIds[] = $dishId;
        $foundDishes[$dishId] = [
            'id' => $dishId,
            'name' => $row['name'],
            'category' => $row['category'],
            'price' => isset($row['price']) ? (float)$row['price'] : 0.0,
            'ingredients' => $row['ingredients'],
            'image_url' => $row['image_url']
        ];
    }
    
    error_log("✅ Found " . count($dishIds) . " dishes: " . implode(', ', array_column($foundDishes, 'name')));

    $useMenuFallback = false;
    if (empty($dishIds)) {
        // In production some DBs keep menu items only in restaurant_dishes (name-based schema),
        // while dishes table may be incomplete. In that case, search directly in restaurant_dishes.
        if ($hasLinkByName) {
            $useMenuFallback = true;
            error_log("⚠️ No dishes found in dishes table; falling back to restaurant_dishes name-based search");
        } else {
            error_log("❌ No dishes found with search: " . $search);
            $payload = [
                'success' => true,
                'restaurants' => [],
                'total_restaurants' => 0,
                'total_dishes' => 0,
                'message' => 'No dishes found'
            ];
            if ($debug) {
                $payload['debug'] = [
                    'mode' => 'no_dishes',
                    'meta' => _debugMeta($pdo, $rdCols, $dishesCols, $hasLinkByDishId, $hasLinkByName),
                ];
            }
            echo json_encode($payload, JSON_UNESCAPED_UNICODE);
            exit;
        }
    }

    // Determine available columns to avoid crashes on different DB schemas
    $restaurantCols = [];
    $stmtCols = $pdo->query("SHOW COLUMNS FROM restaurants");
    foreach ($stmtCols->fetchAll(PDO::FETCH_ASSOC) as $r) {
        $restaurantCols[$r['Field']] = true;
    }

    $hasCuisinePlural = isset($restaurantCols['cuisines']);
    $hasCuisineSingular = isset($restaurantCols['cuisine']);
    
    // ШАГ 2: Найти все рестораны, которые имеют эти блюда
    $dishNames = array_values(array_unique(array_map(function($d) {
        return trim((string)($d['name'] ?? ''));
    }, $foundDishes)));

    $placeholders = $useMenuFallback
        ? ''
        : implode(',', array_fill(0, $hasLinkByDishId ? count($dishIds) : count($dishNames), '?'));

    $selectParts = [
        'r.id',
        'r.name'
    ];
    foreach (['address','phone','type','rating','avg_price_auto','avg_price_manual','avg_price_source','latitude','longitude','img_url','created_at','owner_name'] as $col) {
        if (isset($restaurantCols[$col])) {
            $selectParts[] = 'r.' . $col;
        }
    }
    // Cuisine column can be `cuisines` or `cuisine`
    if ($hasCuisinePlural) {
        $selectParts[] = 'r.cuisines';
    } elseif ($hasCuisineSingular) {
        $selectParts[] = 'r.cuisine';
    }

    $orderParts = [];
    if (isset($restaurantCols['avg_price_manual']) && isset($restaurantCols['avg_price_auto'])) {
        $orderParts[] = 'COALESCE(r.avg_price_manual, r.avg_price_auto, 999999) ASC';
    } elseif (isset($restaurantCols['avg_price_manual'])) {
        $orderParts[] = 'COALESCE(r.avg_price_manual, 999999) ASC';
    } elseif (isset($restaurantCols['avg_price_auto'])) {
        $orderParts[] = 'COALESCE(r.avg_price_auto, 999999) ASC';
    }
    if (isset($restaurantCols['rating'])) {
        $orderParts[] = 'r.rating DESC';
    }
    $orderParts[] = 'r.name ASC';

    if (!$hasLinkByDishId && !$hasLinkByName) {
        http_response_code(500);
        echo json_encode([
            'success' => false,
            'error' => 'Schema error',
            'details' => 'restaurant_dishes table has no usable link columns'
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }

    // SQL-функция очистки от невидимых символов для restaurant_dishes
    $cleanRdName = $rdNameCol 
        ? "REPLACE(REPLACE(REPLACE(rd.`{$rdNameCol}`, CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''), CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''), CHAR(0xC2, 0xAD USING utf8mb4), '')" 
        : "''";
    $cleanRdCategory = $rdCategoryCol 
        ? "REPLACE(REPLACE(REPLACE(rd.`{$rdCategoryCol}`, CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''), CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''), CHAR(0xC2, 0xAD USING utf8mb4), '')" 
        : "''";

    $menuLikeExpr = function(int $tokenCount) use ($rdNameCol, $rdCategoryCol, $COMPARE_COLLATION, $cleanRdName, $cleanRdCategory) {
        $chunks = [];
        for ($i = 0; $i < $tokenCount; $i++) {
            $parts = [];
            if ($rdNameCol) {
                $parts[] = "{$cleanRdName} COLLATE {$COMPARE_COLLATION} LIKE ?";
            }
            if ($rdCategoryCol) {
                $parts[] = "{$cleanRdCategory} COLLATE {$COMPARE_COLLATION} LIKE ?";
            }
            $chunks[] = '(' . implode(' OR ', $parts) . ')';
        }
        return '(' . implode(' OR ', $chunks) . ')';
    };

    // Params for each token for menu fallback (order must match menuLikeExpr and dishFilter generation)
    $menuLikeParams = [];
    foreach ($searchTokens as $tokenLike) {
        if ($rdNameCol) $menuLikeParams[] = $tokenLike;
        if ($rdCategoryCol) $menuLikeParams[] = $tokenLike;
    }

    $whereExpr = $useMenuFallback
        ? $menuLikeExpr(count($searchTokens))
        : ($hasLinkByDishId
            ? "rd.`{$rdDishCol}` IN ($placeholders)"
            : "{$cleanRdName} COLLATE {$COMPARE_COLLATION} IN ($placeholders)");

    $sqlRestaurants = "
        SELECT DISTINCT
            " . implode(",\n            ", $selectParts) . "
        FROM restaurants r
        INNER JOIN restaurant_dishes rd ON r.id = rd.`{$rdRestaurantCol}`
        WHERE {$whereExpr}
        ORDER BY " . implode(", ", $orderParts) . "
        LIMIT ? OFFSET ?
    ";
    
    if ($useMenuFallback) {
        $baseParams = $menuLikeParams;
    } else {
        $baseParams = $hasLinkByDishId ? $dishIds : $dishNames;
    }
    $params = array_merge($baseParams, [$perPage, $offset]);
    $stmtRestaurants = $pdo->prepare($sqlRestaurants);
    $stmtRestaurants->execute($params);
    
    $restaurants = [];
    $restaurantIds = [];
    
    while ($row = $stmtRestaurants->fetch(PDO::FETCH_ASSOC)) {
        $restId = (int)$row['id'];
        $restaurantIds[] = $restId;
        
        // Определяем среднюю цену для отображения
        $avgPrice = null;
        $avgPriceSource = $row['avg_price_source'] ?? null;
        $avgManual = $row['avg_price_manual'] ?? null;
        $avgAuto = $row['avg_price_auto'] ?? null;
        if ($avgPriceSource === 'manual' && $avgManual !== null) {
            $avgPrice = (float)$avgManual;
        } elseif ($avgAuto !== null) {
            $avgPrice = (float)$avgAuto;
        } elseif ($avgManual !== null) {
            $avgPrice = (float)$avgManual;
        }

        $cuisinesValue = null;
        if (isset($row['cuisines'])) {
            $cuisinesValue = $row['cuisines'];
        } elseif (isset($row['cuisine'])) {
            $cuisinesValue = $row['cuisine'];
        }
        
        $restaurants[$restId] = [
            'id' => $restId,
            'name' => $row['name'],
            'owner_name' => $row['owner_name'] ?? null,
            'address' => $row['address'] ?? null,
            'phone' => $row['phone'] ?? null,
            'type' => $row['type'] ?? null,
            'cuisines' => $cuisinesValue,
            'rating' => isset($row['rating']) ? (float)$row['rating'] : 0.0,
            'avg_price' => $avgPrice,
            'latitude' => isset($row['latitude']) ? (float)$row['latitude'] : null,
            'longitude' => isset($row['longitude']) ? (float)$row['longitude'] : null,
            'img_url' => $row['img_url'] ?? null,
            'created_at' => $row['created_at'] ?? null,
            'dishes' => [] // Будет заполнено на следующем шаге
        ];
    }
    
    if (empty($restaurantIds)) {
        // Fallback: Sometimes dishes exist in `dishes`, but restaurant_dishes uses free-text menu items
        // (or dish_id values don't match). In that case, search restaurants by menu name LIKE.
        $canMenuFallback = (bool)($rdRestaurantCol && $rdNameCol);
        if (!$useMenuFallback && $canMenuFallback) {
            error_log("⚠️ No restaurants matched by dish ids; falling back to restaurant_dishes LIKE search");
            $useMenuFallback = true;

            // Re-run restaurant query using LIKE over restaurant_dishes
            $menuWhere = $menuLikeExpr(count($searchTokens));
            $sqlRestaurants = "
                SELECT DISTINCT
                    " . implode(",\n                    ", $selectParts) . "
                FROM restaurants r
                INNER JOIN restaurant_dishes rd ON r.id = rd.`{$rdRestaurantCol}`
                WHERE {$menuWhere}
                ORDER BY " . implode(", ", $orderParts) . "
                LIMIT ? OFFSET ?
            ";
            $baseParams = $menuLikeParams;
            $params = array_merge($baseParams, [$perPage, $offset]);

            $stmtRestaurants = $pdo->prepare($sqlRestaurants);
            $stmtRestaurants->execute($params);

            $restaurants = [];
            $restaurantIds = [];
            while ($row = $stmtRestaurants->fetch(PDO::FETCH_ASSOC)) {
                $restId = (int)$row['id'];
                $restaurantIds[] = $restId;

                $avgPrice = null;
                $avgPriceSource = $row['avg_price_source'] ?? null;
                $avgManual = $row['avg_price_manual'] ?? null;
                $avgAuto = $row['avg_price_auto'] ?? null;
                if ($avgPriceSource === 'manual' && $avgManual !== null) {
                    $avgPrice = (float)$avgManual;
                } elseif ($avgAuto !== null) {
                    $avgPrice = (float)$avgAuto;
                } elseif ($avgManual !== null) {
                    $avgPrice = (float)$avgManual;
                }

                $cuisinesValue = null;
                if (isset($row['cuisines'])) {
                    $cuisinesValue = $row['cuisines'];
                } elseif (isset($row['cuisine'])) {
                    $cuisinesValue = $row['cuisine'];
                }

                $restaurants[$restId] = [
                    'id' => $restId,
                    'name' => $row['name'],
                    'owner_name' => $row['owner_name'] ?? null,
                    'address' => $row['address'] ?? null,
                    'phone' => $row['phone'] ?? null,
                    'type' => $row['type'] ?? null,
                    'cuisines' => $cuisinesValue,
                    'rating' => isset($row['rating']) ? (float)$row['rating'] : 0.0,
                    'avg_price' => $avgPrice,
                    'latitude' => isset($row['latitude']) ? (float)$row['latitude'] : null,
                    'longitude' => isset($row['longitude']) ? (float)$row['longitude'] : null,
                    'img_url' => $row['img_url'] ?? null,
                    'created_at' => $row['created_at'] ?? null,
                    'dishes' => []
                ];
            }

            if (empty($restaurantIds)) {
                $payload = [
                    'success' => true,
                    'restaurants' => [],
                    'total_restaurants' => 0,
                    'total_dishes' => 0,
                    'message' => 'No restaurants found with these dishes'
                ];
                if ($debug) {
                    $payload['debug'] = [
                        'mode' => 'no_restaurants_after_fallback',
                        'useMenuFallback' => true,
                        'dishesFound' => count($dishIds),
                        'meta' => _debugMeta($pdo, $rdCols, $dishesCols, $hasLinkByDishId, $hasLinkByName),
                    ];
                }
                echo json_encode($payload, JSON_UNESCAPED_UNICODE);
                exit;
            }
        } else {
            $payload = [
                'success' => true,
                'restaurants' => [],
                'total_restaurants' => 0,
                'total_dishes' => count($dishIds),
                'message' => 'No restaurants found with these dishes'
            ];
            if ($debug) {
                $payload['debug'] = [
                    'mode' => 'no_restaurants',
                    'useMenuFallback' => $useMenuFallback,
                    'dishesFound' => count($dishIds),
                    'dishIdSample' => array_slice($dishIds, 0, 10),
                    'meta' => _debugMeta($pdo, $rdCols, $dishesCols, $hasLinkByDishId, $hasLinkByName),
                ];
            }
            echo json_encode($payload, JSON_UNESCAPED_UNICODE);
            exit;
        }
    }
    
    // ШАГ 3: Для каждого ресторана получить его блюда из найденных
    $placeholdersRest = implode(',', array_fill(0, count($restaurantIds), '?'));
    $placeholdersDish = $useMenuFallback ? '' : implode(',', array_fill(0, $hasLinkByDishId ? count($dishIds) : count($dishNames), '?'));
    
    $dishJoin = '';
    $dishFilter = '';
    $selectDishFields = '';
    $orderBy = '';

    if ($useMenuFallback) {
        // menu-table fallback: return items directly from restaurant_dishes
        $selectDishFields = "rd.`{$rdRestaurantCol}` AS restaurant_id, rd.id AS dish_id, rd.`{$rdNameCol}` AS name, " .
            ($rdCategoryCol ? "rd.`{$rdCategoryCol}`" : "NULL") . " AS category, " .
            ($rdPriceCol ? "rd.`{$rdPriceCol}`" : "0") . " AS price, " .
            ($rdImageCol ? "rd.`{$rdImageCol}`" : "NULL") . " AS image_url";

        $tokenChunks = [];
        for ($i = 0; $i < count($searchTokens); $i++) {
            $parts = [];
            $parts[] = "{$cleanRdName} COLLATE {$COMPARE_COLLATION} LIKE ?";
            if ($rdCategoryCol) {
                $parts[] = "{$cleanRdCategory} COLLATE {$COMPARE_COLLATION} LIKE ?";
            }
            $tokenChunks[] = '(' . implode(' OR ', $parts) . ')';
        }
        $dishFilter = '(' . implode(' OR ', $tokenChunks) . ')';
        $orderBy = "ORDER BY rd.`{$rdRestaurantCol}`, rd.`{$rdNameCol}` ASC";
        $dishJoin = '';
    } elseif ($hasLinkByDishId) {
        $dishJoin = "INNER JOIN dishes d ON rd.`{$rdDishCol}` = d.id";
        $dishFilter = "rd.`{$rdDishCol}` IN ($placeholdersDish)";
        $selectDishFields = "rd.`{$rdRestaurantCol}` AS restaurant_id, rd.`{$rdDishCol}` AS dish_id, d.`{$dishNameCol}` AS name, " .
            ($dishCategoryCol ? "d.`{$dishCategoryCol}`" : "NULL") . " AS category, d.price AS price, " .
            ($dishImageCol ? "d.`{$dishImageCol}`" : "NULL") . " AS image_url";
        $orderBy = "ORDER BY rd.`{$rdRestaurantCol}`, d.`{$dishNameCol}` ASC";
    } else {
        // link by name: join rd.name -> dishes.name to obtain dish id
        // Очищаем от невидимых символов для корректного JOIN
        $cleanDishName = "REPLACE(REPLACE(REPLACE(d.`{$dishNameCol}`, CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''), CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''), CHAR(0xC2, 0xAD USING utf8mb4), '')";
        $extraJoinCond = '';
        if ($rdCategoryCol && $dishCategoryCol) {
            $extraJoinCond = " AND d.`{$dishCategoryCol}` COLLATE {$COMPARE_COLLATION} = rd.`{$rdCategoryCol}` COLLATE {$COMPARE_COLLATION}";
        }
        $dishJoin = "INNER JOIN dishes d ON {$cleanDishName} COLLATE {$COMPARE_COLLATION} = {$cleanRdName} COLLATE {$COMPARE_COLLATION}{$extraJoinCond}";
        $dishFilter = "{$cleanRdName} COLLATE {$COMPARE_COLLATION} IN ($placeholdersDish)";
        $selectDishFields = "rd.`{$rdRestaurantCol}` AS restaurant_id, d.id AS dish_id, d.`{$dishNameCol}` AS name, " .
            ($dishCategoryCol ? "d.`{$dishCategoryCol}`" : "NULL") . " AS category, " .
            ($rdPriceCol ? "rd.`{$rdPriceCol}`" : "d.price") . " AS price, " .
            ($rdImageCol ? "rd.`{$rdImageCol}`" : ($dishImageCol ? "d.`{$dishImageCol}`" : "NULL")) . " AS image_url";
        $orderBy = "ORDER BY rd.`{$rdRestaurantCol}`, d.`{$dishNameCol}` ASC";
    }

    $sqlRestaurantDishes = "
        SELECT 
            {$selectDishFields}
        FROM restaurant_dishes rd
        {$dishJoin}
        WHERE rd.`{$rdRestaurantCol}` IN ($placeholdersRest)
          AND {$dishFilter}
        {$orderBy}
    ";

    if ($useMenuFallback) {
        $paramsRD = array_merge($restaurantIds, $menuLikeParams);
    } else {
        $paramsRD = array_merge($restaurantIds, $hasLinkByDishId ? $dishIds : $dishNames);
    }
    $stmtRD = $pdo->prepare($sqlRestaurantDishes);
    $stmtRD->execute($paramsRD);
    
    while ($row = $stmtRD->fetch(PDO::FETCH_ASSOC)) {
        $restId = (int)$row['restaurant_id'];
        $dishId = (int)$row['dish_id'];
        
        if (isset($restaurants[$restId])) {
            $restaurants[$restId]['dishes'][] = [
                'id' => $dishId,
                'name' => $row['name'],
                'category' => $row['category'],
                'price' => isset($row['price']) ? (float)$row['price'] : 0.0,
                'image_url' => $row['image_url']
            ];
        }
    }
    
    // ШАГ 4: Подсчитать общее количество ресторанов (для пагинации)
    $sqlCount = "
        SELECT COUNT(DISTINCT r.id) as total
        FROM restaurants r
        INNER JOIN restaurant_dishes rd ON r.id = rd.`{$rdRestaurantCol}`
        WHERE {$whereExpr}
    ";
    
    $stmtCount = $pdo->prepare($sqlCount);
    if ($useMenuFallback) {
        $stmtCount->execute($menuLikeParams);
    } else {
        $stmtCount->execute($hasLinkByDishId ? $dishIds : $dishNames);
    }
    $totalRestaurants = (int)$stmtCount->fetch(PDO::FETCH_ASSOC)['total'];

    // Count total dish rows for the query (for UI notification)
    $totalDishes = 0;
    if ($useMenuFallback) {
        $sqlDishCount = "SELECT COUNT(*) as total FROM restaurant_dishes rd WHERE {$whereExpr}";
        $stmtDishCount = $pdo->prepare($sqlDishCount);
        $stmtDishCount->execute($menuLikeParams);
        $totalDishes = (int)$stmtDishCount->fetch(PDO::FETCH_ASSOC)['total'];
    } else {
        $totalDishes = count($dishIds);
    }
    
    // Преобразуем ассоциативный массив в индексированный
    $restaurantsArray = array_values($restaurants);
    
    // Финальный ответ
    $payload = [
        'success' => true,
        'restaurants' => $restaurantsArray,
        'total_restaurants' => $totalRestaurants,
        'total_dishes' => $totalDishes,
        'page' => $page,
        'per_page' => $perPage,
        'total_pages' => ceil($totalRestaurants / $perPage)
    ];
    if ($debug) {
        $payload['debug'] = [
            'mode' => 'ok',
            'useMenuFallback' => $useMenuFallback,
            'dishesFound' => count($dishIds),
            'restaurantsReturned' => count($restaurantsArray),
            'meta' => _debugMeta($pdo, $rdCols, $dishesCols, $hasLinkByDishId, $hasLinkByName),
        ];
    }
    echo json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    
} catch (PDOException $e) {
    error_log("Search dishes with restaurants error: " . $e->getMessage());
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Database query failed',
        'details' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    error_log("Search dishes with restaurants general error: " . $e->getMessage());
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'error' => 'Server error',
        'details' => $e->getMessage()
    ], JSON_UNESCAPED_UNICODE);
}
