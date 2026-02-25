<?php
// Скрипт для очистки PHP OpCache и проверки изменений
header('Content-Type: application/json; charset=utf-8');

$result = [
    'opcache_reset' => false,
    'opcache_enabled' => function_exists('opcache_reset'),
    'timestamp' => date('Y-m-d H:i:s'),
    'files_checked' => []
];

// Очищаем OpCache если доступен
if (function_exists('opcache_reset')) {
    $result['opcache_reset'] = opcache_reset();
}

// Проверяем ключевые файлы
$filesToCheck = [
    'config.php',
    '_texts.php',
    'dishes_list.php',
    'search_dishes_with_restaurants.php',
    'bus_route_calculation.php',
    'diagnostics_db.php',
    'erb_load_cuisines.php',
    'erb_load_dishes.php',
    'erb_load_restaurants.php',
    'erb_pdo_bootstrap.php'
];

foreach ($filesToCheck as $file) {
    $fullPath = __DIR__ . '/' . $file;
    if (file_exists($fullPath)) {
        $result['files_checked'][$file] = [
            'exists' => true,
            'modified' => date('Y-m-d H:i:s', filemtime($fullPath)),
            'size' => filesize($fullPath)
        ];
    } else {
        $result['files_checked'][$file] = ['exists' => false];
    }
}

// Проверяем подключение к БД
try {
    require __DIR__ . '/config.php';
    $result['db_connection'] = 'OK';
    $result['db_host'] = $host ?? 'unknown';
    $result['db_name'] = $db ?? 'unknown';
    $result['db_user'] = $user ?? 'unknown';
} catch (Exception $e) {
    $result['db_connection'] = 'ERROR';
    $result['db_error'] = $e->getMessage();
}

echo json_encode($result, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
