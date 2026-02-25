
<?php
// restaurants.php — БЕЗ онлайн-геокодирования
header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/config.php'; // здесь должен создаваться $pdo (PDO)

if (!isset($pdo) || !($pdo instanceof PDO)) {
    // На текущем проде nginx отдаёт пустое тело на 500, поэтому возвращаем 200 с понятным JSON.
    // Так фронт сможет корректно обработать ситуацию (например, показать пустой список).
    $fallbackPage = isset($_GET['page']) ? max(1, (int)$_GET['page']) : 1;
    $fallbackPerPage = isset($_GET['per_page']) ? max(1, min(100, (int)$_GET['per_page'])) : 20;
    http_response_code(200);
    echo json_encode([
        'data' => [],
        'pagination' => [
            'page' => $fallbackPage,
            'per_page' => $fallbackPerPage,
            'total' => 0,
            'total_pages' => 0,
            'has_more' => false,
        ],
        'warning' => 'DB unavailable',
        'details' => isset($DB_CONNECT_ERROR) ? $DB_CONNECT_ERROR : null,
    ], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

// на всякий случай включаем выброс исключений
try {
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
} catch (Exception $e) {
    // если не получилось — просто продолжаем, это не критично
}

// Параметры для будущего (фильтрация по границам карты)
$minLat = filter_input(INPUT_GET, 'minLat', FILTER_VALIDATE_FLOAT);
$maxLat = filter_input(INPUT_GET, 'maxLat', FILTER_VALIDATE_FLOAT);
$minLng = filter_input(INPUT_GET, 'minLng', FILTER_VALIDATE_FLOAT);
$maxLng = filter_input(INPUT_GET, 'maxLng', FILTER_VALIDATE_FLOAT);

// Пагинация
$page = isset($_GET['page']) ? max(1, (int)$_GET['page']) : 1;
$perPage = isset($_GET['per_page']) ? max(1, min(100, (int)$_GET['per_page'])) : 20;
$offset = ($page - 1) * $perPage;

// Получение одного ресторана по ID (для догрузки деталей на фронте)
$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT);
if ($id !== false && $id !== null && $id > 0) {
    try {
        $stmt = $pdo->prepare('SELECT * FROM restaurants WHERE id = :id LIMIT 1');
        $stmt->bindValue(':id', $id, PDO::PARAM_INT);
        $stmt->execute();
        $row = $stmt->fetch(PDO::FETCH_ASSOC);

        if (!$row) {
            http_response_code(404);
            echo json_encode(['error' => 'Restaurant not found'], JSON_UNESCAPED_UNICODE);
            exit;
        }

        // Парсим поле working_hours из JSON
        if (isset($row['working_hours']) && $row['working_hours'] !== null) {
            $decoded = json_decode($row['working_hours'], true);
            if (json_last_error() === JSON_ERROR_NONE && is_array($decoded)) {
                $row['working_hours'] = $decoded;
            } else {
                $row['working_hours'] = null;
            }
        } else {
            $row['working_hours'] = null;
        }
        
        // Добавляем алиас image_url для совместимости с фронтендом
        if (isset($row['img_url'])) {
            $row['image_url'] = $row['img_url'];
        }

        echo json_encode($row, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        exit;
    } catch (PDOException $e) {
        http_response_code(500);
        error_log("Restaurant by id query error: " . $e->getMessage());
        echo json_encode([
            'error' => 'DB query failed',
            'message' => $e->getMessage()
        ], JSON_UNESCAPED_UNICODE);
        exit;
    }
}

// Поиск
$search = isset($_GET['search']) ? trim($_GET['search']) : '';

$sql    = "SELECT * FROM restaurants"; // Public fields only; adjust if sensitive columns added later
$where  = [];
$params = [];

// Поиск по имени, адресу или типу кухни
if ($search !== '') {
    $where[] = "(name LIKE :search1 OR address LIKE :search2 OR type LIKE :search3)";
    $params[':search1'] = '%' . $search . '%';
    $params[':search2'] = '%' . $search . '%';
    $params[':search3'] = '%' . $search . '%';
}

// Если все четыре параметра корректны — фильтруем по прямоугольнику
if ($minLat !== false && $maxLat !== false && $minLng !== false && $maxLng !== false &&
    $minLat !== null && $maxLat !== null && $minLng !== null && $maxLng !== null) {

    $where[] = "latitude IS NOT NULL AND longitude IS NOT NULL
                AND latitude BETWEEN :minLat AND :maxLat
                AND longitude BETWEEN :minLng AND :maxLng";

    $params[':minLat'] = $minLat;
    $params[':maxLat'] = $maxLat;
    $params[':minLng'] = $minLng;
    $params[':maxLng'] = $maxLng;
}
// УБРАЛИ фильтр "latitude IS NOT NULL" - теперь показываем ВСЕ рестораны
// Рестораны без координат будут в списке, но без маркеров на карте

if ($where) {
    $sql .= ' WHERE ' . implode(' AND ', $where);
}

// Сначала получаем общее количество
$countSql = "SELECT COUNT(*) as total FROM restaurants";
if ($where) {
    $countSql .= ' WHERE ' . implode(' AND ', $where);
}

try {
    $countStmt = $pdo->prepare($countSql);
    // Bind только параметры поиска/фильтров (без limit/offset)
    foreach ($params as $key => $value) {
        $countStmt->bindValue($key, $value);
    }
    $countStmt->execute();
    $totalCount = (int)$countStmt->fetchColumn();
} catch (PDOException $e) {
    http_response_code(500);
    error_log("COUNT query error: " . $e->getMessage() . " | SQL: " . $countSql . " | Params: " . json_encode($params));
    echo json_encode([
        'error' => 'Count query failed',
        'message' => $e->getMessage(),
        'sql' => $countSql,
        'params' => $params
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

// Сортировка и пагинация
$sql .= ' ORDER BY id DESC LIMIT :limit OFFSET :offset';

try {
    $stmt = $pdo->prepare($sql);
    
    // Bind параметры фильтра (search, coordinates)
    foreach ($params as $key => $value) {
        $stmt->bindValue($key, $value);
    }
    
    // Bind параметры пагинации отдельно
    $stmt->bindValue(':limit', $perPage, PDO::PARAM_INT);
    $stmt->bindValue(':offset', $offset, PDO::PARAM_INT);
    
    $stmt->execute();
    $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);

    // Парсим поле working_hours из JSON для каждого ресторана
    foreach ($rows as &$row) {
        if (isset($row['working_hours']) && $row['working_hours'] !== null) {
            // Пытаемся декодировать JSON
            $decoded = json_decode($row['working_hours'], true);
            if (json_last_error() === JSON_ERROR_NONE && is_array($decoded)) {
                $row['working_hours'] = $decoded;
            } else {
                // Если не валидный JSON, оставляем null
                $row['working_hours'] = null;
            }
        } else {
            $row['working_hours'] = null;
        }
        
        // Добавляем алиас image_url для совместимости с фронтендом
        if (isset($row['img_url'])) {
            $row['image_url'] = $row['img_url'];
        }
    }
    unset($row); // Разрываем ссылку

    // Возвращаем данные с метаинформацией о пагинации
    echo json_encode([
        'data' => $rows,
        'pagination' => [
            'page' => $page,
            'per_page' => $perPage,
            'total' => $totalCount,
            'total_pages' => ceil($totalCount / $perPage),
            'has_more' => ($page * $perPage) < $totalCount
        ]
    ], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
} catch (PDOException $e) {
    http_response_code(500);
    error_log("SELECT query error: " . $e->getMessage() . " | SQL: " . $sql . " | Params: " . json_encode($params));
    echo json_encode([
        'error'   => 'DB query failed',
        'message' => $e->getMessage(),
        'sql' => $sql,
        'params' => $params
    ], JSON_UNESCAPED_UNICODE);
}
