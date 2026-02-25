<?php
/**
 * API: Получение списка уникальных категорий (кухонь) из таблицы dishes
 * 
 * Возвращает все уникальные значения из колонки dishes.category
 * Используется для отображения карточек кухонь в разделе ERB
 * 
 * Метод: GET
 * URL: /api/get_cuisines.php
 * 
 * Ответ (JSON):
 * {
 *   "success": true,
 *   "cuisines": ["Итальянская", "Японская", "Русская", ...]
 * }
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

require_once 'db.php';

try {
    // Получаем DISTINCT категории из таблицы dishes, исключая NULL и пустые строки
    $stmt = $pdo->query("
        SELECT DISTINCT category 
        FROM dishes 
        WHERE category IS NOT NULL 
        AND category != '' 
        ORDER BY category ASC
    ");
    
    $cuisines = $stmt->fetchAll(PDO::FETCH_COLUMN);
    
    // Возвращаем успешный ответ (даже если массив пустой - это не ошибка!)
    echo json_encode([
        'success' => true,
        'cuisines' => $cuisines,
        'count' => count($cuisines)
    ], JSON_UNESCAPED_UNICODE);
    
} catch (PDOException $e) {
    // Логируем детальную ошибку для разработчика
    error_log('get_cuisines.php Error: ' . $e->getMessage());
    
    // Возвращаем безопасное сообщение с HTTP 200 (не 500!)
    // Это позволяет фронтенду корректно обработать ошибку
    http_response_code(200);
    echo json_encode([
        'success' => false,
        'error' => 'Не удалось загрузить список кухонь. Попробуйте позже.'
    ], JSON_UNESCAPED_UNICODE);
} catch (Exception $e) {
    // Ловим любые другие непредвиденные ошибки
    error_log('get_cuisines.php Unexpected Error: ' . $e->getMessage());
    
    http_response_code(200);
    echo json_encode([
        'success' => false,
        'error' => 'Произошла непредвиденная ошибка'
    ], JSON_UNESCAPED_UNICODE);
}
