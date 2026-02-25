<?php
/**
 * fix_invisible_chars.php
 * 
 * Скрипт для очистки невидимых символов (Zero Width Space и др.) из базы данных
 * Запустите один раз для исправления данных
 * 
 * Использование: /api/fix_invisible_chars.php
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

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
        'error' => 'Database not available'
    ], JSON_UNESCAPED_UNICODE);
    exit;
}

$results = [];

try {
    // Невидимые символы для удаления в UTF-8:
    // U+200B Zero Width Space = 0xE2 0x80 0x8B
    // U+200C Zero Width Non-Joiner = 0xE2 0x80 0x8C  
    // U+200D Zero Width Joiner = 0xE2 0x80 0x8D
    // U+FEFF BOM = 0xEF 0xBB 0xBF
    // U+00AD Soft Hyphen = 0xC2 0xAD
    
    // Проверяем сколько записей содержат невидимые символы
    $checkSql = "SELECT COUNT(*) as cnt FROM dishes WHERE 
        name LIKE CONCAT('%', CHAR(0xE2, 0x80, 0x8B USING utf8mb4), '%') OR
        name LIKE CONCAT('%', CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), '%') OR
        name LIKE CONCAT('%', CHAR(0xC2, 0xAD USING utf8mb4), '%')";
    $stmt = $pdo->query($checkSql);
    $affectedBefore = (int)$stmt->fetchColumn();
    
    $results['dishes_with_invisible_chars_before'] = $affectedBefore;
    
    if ($affectedBefore > 0) {
        // Находим примеры проблемных записей
        $exampleSql = "SELECT id, name, HEX(name) as hex_name FROM dishes WHERE 
            name LIKE CONCAT('%', CHAR(0xE2, 0x80, 0x8B USING utf8mb4), '%') OR
            name LIKE CONCAT('%', CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), '%') OR
            name LIKE CONCAT('%', CHAR(0xC2, 0xAD USING utf8mb4), '%')
            LIMIT 10";
        $stmt = $pdo->query($exampleSql);
        $examples = $stmt->fetchAll(PDO::FETCH_ASSOC);
        $results['examples_before_fix'] = $examples;
        
        // Исправляем таблицу dishes
        $updateDishes = "UPDATE dishes SET 
            name = REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(name, 
                CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''),
                CHAR(0xE2, 0x80, 0x8C USING utf8mb4), ''),
                CHAR(0xE2, 0x80, 0x8D USING utf8mb4), ''),
                CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''),
                CHAR(0xC2, 0xAD USING utf8mb4), '')
            WHERE 
                name LIKE CONCAT('%', CHAR(0xE2, 0x80, 0x8B USING utf8mb4), '%') OR
                name LIKE CONCAT('%', CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), '%') OR
                name LIKE CONCAT('%', CHAR(0xC2, 0xAD USING utf8mb4), '%')";
        
        $stmt = $pdo->prepare($updateDishes);
        $stmt->execute();
        $results['dishes_fixed'] = $stmt->rowCount();
    }
    
    // Проверяем restaurant_dishes
    $checkRdSql = "SELECT COUNT(*) as cnt FROM restaurant_dishes WHERE 
        name LIKE CONCAT('%', CHAR(0xE2, 0x80, 0x8B USING utf8mb4), '%') OR
        name LIKE CONCAT('%', CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), '%') OR
        name LIKE CONCAT('%', CHAR(0xC2, 0xAD USING utf8mb4), '%')";
    
    try {
        $stmt = $pdo->query($checkRdSql);
        $rdAffectedBefore = (int)$stmt->fetchColumn();
        $results['restaurant_dishes_with_invisible_chars_before'] = $rdAffectedBefore;
        
        if ($rdAffectedBefore > 0) {
            $updateRd = "UPDATE restaurant_dishes SET 
                name = REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(name, 
                    CHAR(0xE2, 0x80, 0x8B USING utf8mb4), ''),
                    CHAR(0xE2, 0x80, 0x8C USING utf8mb4), ''),
                    CHAR(0xE2, 0x80, 0x8D USING utf8mb4), ''),
                    CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), ''),
                    CHAR(0xC2, 0xAD USING utf8mb4), '')
                WHERE 
                    name LIKE CONCAT('%', CHAR(0xE2, 0x80, 0x8B USING utf8mb4), '%') OR
                    name LIKE CONCAT('%', CHAR(0xEF, 0xBB, 0xBF USING utf8mb4), '%') OR
                    name LIKE CONCAT('%', CHAR(0xC2, 0xAD USING utf8mb4), '%')";
            
            $stmt = $pdo->prepare($updateRd);
            $stmt->execute();
            $results['restaurant_dishes_fixed'] = $stmt->rowCount();
        }
    } catch (Exception $e) {
        $results['restaurant_dishes_note'] = 'Table may not have name column: ' . $e->getMessage();
    }
    
    // Проверяем после исправления
    $stmt = $pdo->query($checkSql);
    $affectedAfter = (int)$stmt->fetchColumn();
    $results['dishes_with_invisible_chars_after'] = $affectedAfter;
    
    $results['success'] = true;
    $results['message'] = $affectedBefore > 0 
        ? "Fixed {$results['dishes_fixed']} records in dishes table"
        : "No invisible characters found in database";
    
} catch (PDOException $e) {
    $results['success'] = false;
    $results['error'] = $e->getMessage();
}

echo json_encode($results, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
