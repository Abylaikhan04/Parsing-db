<?php
/**
 * fill_all_images.php
 * 
 * Скрипт для автоматического заполнения изображений блюд в базе данных.
 * Проходит по всем блюдам из таблицы dishes, у которых image_url пустой или NULL,
 * и пытается найти подходящее изображение через внешний API.
 * 
 * ИСПОЛЬЗОВАНИЕ:
 * 1. Настройте константы подключения к БД (DB_HOST, DB_NAME, DB_USER, DB_PASS)
 * 2. Запустите в терминале: php fill_all_images.php
 * 3. Следите за логами в консоли и в файле image_fill.log
 * 
 * ЭТАПЫ РАБОТЫ:
 * Этап 1 (тестовый): функция findImageUrlForDish возвращает null, проверяем логику без изменений БД
 * Этап 2 (продакшн): подключаем реальный API для поиска картинок (Unsplash, Pexels, Bing и т.д.)
 */

// ============================================
// НАСТРОЙКИ ПОДКЛЮЧЕНИЯ К БАЗЕ ДАННЫХ
// ============================================

const DB_HOST = 'localhost';
const DB_NAME = 'p-353140_restor_one_db';
const DB_USER = 'p-353140_restor_one_user';
const DB_PASS = '23june1970';

// ============================================
// НАСТРОЙКИ СКРИПТА
// ============================================

const LOG_FILE = __DIR__ . '/image_fill.log';
const BATCH_SIZE = 10; // Сколько блюд обрабатывать за один раз
const DELAY_BETWEEN_REQUESTS = 1; // Задержка между запросами к API (в секундах)

// ============================================
// ПОДКЛЮЧЕНИЕ К БАЗЕ ДАННЫХ
// ============================================

function connectToDatabase() {
    try {
        $dsn = sprintf('mysql:host=%s;dbname=%s;charset=utf8mb4', DB_HOST, DB_NAME);
        $pdo = new PDO($dsn, DB_USER, DB_PASS, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]);
        
        logMessage("✅ Успешное подключение к базе данных: " . DB_NAME);
        return $pdo;
        
    } catch (PDOException $e) {
        logMessage("❌ ОШИБКА подключения к БД: " . $e->getMessage());
        die("Не удалось подключиться к базе данных.\n");
    }
}

// ============================================
// ЛОГИРОВАНИЕ
// ============================================

function logMessage($message) {
    $timestamp = date('Y-m-d H:i:s');
    $logLine = "[{$timestamp}] {$message}\n";
    
    // Выводим в консоль
    echo $logLine;
    
    // Записываем в файл
    file_put_contents(LOG_FILE, $logLine, FILE_APPEND);
}

// ============================================
// ПОЛУЧЕНИЕ БЛЮД БЕЗ ИЗОБРАЖЕНИЙ
// ============================================

function getDishesWithoutImages($pdo, $limit = BATCH_SIZE) {
    try {
        $sql = "SELECT id, name, description, cuisine, category 
                FROM dishes 
                WHERE image_url IS NULL OR image_url = '' 
                ORDER BY id ASC 
                LIMIT :limit";
        
        $stmt = $pdo->prepare($sql);
        $stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
        $stmt->execute();
        
        $dishes = $stmt->fetchAll();
        
        logMessage("📊 Найдено блюд без изображений: " . count($dishes));
        
        return $dishes;
        
    } catch (PDOException $e) {
        logMessage("❌ ОШИБКА при получении блюд: " . $e->getMessage());
        return [];
    }
}

// ============================================
// ПОИСК ИЗОБРАЖЕНИЯ ДЛЯ БЛЮДА
// ============================================

/**
 * Функция для поиска подходящего изображения блюда
 * 
 * ЭТАП 1 (текущий): Возвращает null для тестирования логики
 * ЭТАП 2: Здесь будет запрос к API картинок (Unsplash, Pexels, Bing Image Search и т.д.)
 * 
 * @param array $dish Данные блюда из БД
 * @return string|null URL изображения или null если не найдено
 */
function findImageUrlForDish($dish) {
    logMessage("   🔍 Поиск изображения для: {$dish['name']} (ID: {$dish['id']})");
    
    // ========================================
    // ЭТАП 1: ТЕСТОВЫЙ РЕЖИМ
    // ========================================
    // Временно возвращаем null, чтобы проверить логику без реальных запросов к API
    logMessage("   ⚠️  Картинка не найдена (тестовый режим)");
    return null;
    
    // ========================================
    // ЭТАП 2: РЕАЛЬНЫЙ ПОИСК (РАСКОММЕНТИРОВАТЬ КОГДА БУДЕТ ГОТОВ API)
    // ========================================
    
    /*
    // Вариант 1: Unsplash API (требует регистрации и API ключа)
    // https://unsplash.com/developers
    
    $unsplashAccessKey = 'YOUR_UNSPLASH_ACCESS_KEY';
    $searchQuery = urlencode($dish['name'] . ' food');
    $apiUrl = "https://api.unsplash.com/search/photos?query={$searchQuery}&per_page=1&client_id={$unsplashAccessKey}";
    
    $response = @file_get_contents($apiUrl);
    if ($response) {
        $data = json_decode($response, true);
        if (isset($data['results'][0]['urls']['regular'])) {
            $imageUrl = $data['results'][0]['urls']['regular'];
            logMessage("   ✅ Найдено изображение: {$imageUrl}");
            return $imageUrl;
        }
    }
    */
    
    /*
    // Вариант 2: Pexels API (бесплатный, требует API ключа)
    // https://www.pexels.com/api/
    
    $pexelsApiKey = 'YOUR_PEXELS_API_KEY';
    $searchQuery = urlencode($dish['name'] . ' food');
    $apiUrl = "https://api.pexels.com/v1/search?query={$searchQuery}&per_page=1";
    
    $context = stream_context_create([
        'http' => [
            'header' => "Authorization: {$pexelsApiKey}"
        ]
    ]);
    
    $response = @file_get_contents($apiUrl, false, $context);
    if ($response) {
        $data = json_decode($response, true);
        if (isset($data['photos'][0]['src']['large'])) {
            $imageUrl = $data['photos'][0]['src']['large'];
            logMessage("   ✅ Найдено изображение: {$imageUrl}");
            return $imageUrl;
        }
    }
    */
    
    /*
    // Вариант 3: Использовать заглушку (placeholder)
    // Можно использовать сервис placeholder изображений
    
    $placeholderUrl = "https://via.placeholder.com/400x300?text=" . urlencode($dish['name']);
    logMessage("   📷 Используется placeholder: {$placeholderUrl}");
    return $placeholderUrl;
    */
    
    // Если ничего не найдено
    logMessage("   ⚠️  Картинка не найдена");
    return null;
}

// ============================================
// ОБНОВЛЕНИЕ ИЗОБРАЖЕНИЯ В БАЗЕ ДАННЫХ
// ============================================

function updateDishImage($pdo, $dishId, $imageUrl) {
    try {
        $sql = "UPDATE dishes SET image_url = :image_url WHERE id = :id";
        $stmt = $pdo->prepare($sql);
        $stmt->execute([
            ':image_url' => $imageUrl,
            ':id' => $dishId
        ]);
        
        logMessage("   ✅ Изображение сохранено в БД для ID: {$dishId}");
        return true;
        
    } catch (PDOException $e) {
        logMessage("   ❌ ОШИБКА при обновлении БД для ID {$dishId}: " . $e->getMessage());
        return false;
    }
}

// ============================================
// ОСНОВНАЯ ЛОГИКА
// ============================================

function processAllDishes($pdo) {
    $totalProcessed = 0;
    $totalUpdated = 0;
    $totalFailed = 0;
    
    logMessage("🚀 Начало обработки блюд...");
    logMessage("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
    
    while (true) {
        // Получаем следующую порцию блюд без изображений
        $dishes = getDishesWithoutImages($pdo, BATCH_SIZE);
        
        if (empty($dishes)) {
            logMessage("✨ Все блюда обработаны!");
            break;
        }
        
        foreach ($dishes as $dish) {
            $totalProcessed++;
            
            logMessage("\n📌 Обрабатываю блюдо #{$totalProcessed}:");
            logMessage("   ID: {$dish['id']}");
            logMessage("   Название: {$dish['name']}");
            logMessage("   Кухня: " . ($dish['cuisine'] ?? 'не указана'));
            logMessage("   Категория: " . ($dish['category'] ?? 'не указана'));
            
            // Ищем изображение
            $imageUrl = findImageUrlForDish($dish);
            
            if ($imageUrl !== null) {
                // Сохраняем в базу
                if (updateDishImage($pdo, $dish['id'], $imageUrl)) {
                    $totalUpdated++;
                } else {
                    $totalFailed++;
                }
            } else {
                logMessage("   ⏭️  Пропускаю блюдо (изображение не найдено)");
                $totalFailed++;
            }
            
            // Задержка между запросами, чтобы не нагружать API
            if (DELAY_BETWEEN_REQUESTS > 0) {
                sleep(DELAY_BETWEEN_REQUESTS);
            }
        }
        
        logMessage("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
        logMessage("📊 Промежуточная статистика:");
        logMessage("   Обработано: {$totalProcessed}");
        logMessage("   Обновлено: {$totalUpdated}");
        logMessage("   Не найдено/ошибки: {$totalFailed}");
        logMessage("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n");
    }
    
    // Финальная статистика
    logMessage("\n");
    logMessage("╔════════════════════════════════════════╗");
    logMessage("║     ФИНАЛЬНАЯ СТАТИСТИКА               ║");
    logMessage("╠════════════════════════════════════════╣");
    logMessage("║ Всего обработано блюд: " . str_pad($totalProcessed, 15) . "║");
    logMessage("║ Успешно обновлено:     " . str_pad($totalUpdated, 15) . "║");
    logMessage("║ Не найдено/ошибки:     " . str_pad($totalFailed, 15) . "║");
    logMessage("╚════════════════════════════════════════╝");
    logMessage("\n");
}

// ============================================
// ТОЧКА ВХОДА
// ============================================

function main() {
    echo "\n";
    echo "╔════════════════════════════════════════════════════════╗\n";
    echo "║   СКРИПТ ЗАПОЛНЕНИЯ ИЗОБРАЖЕНИЙ БЛЮД                  ║\n";
    echo "║   Restor-One Image Filler v1.0                        ║\n";
    echo "╚════════════════════════════════════════════════════════╝\n";
    echo "\n";
    
    logMessage("🎬 Запуск скрипта...");
    logMessage("📁 Файл логов: " . LOG_FILE);
    logMessage("");
    
    // Подключаемся к БД
    $pdo = connectToDatabase();
    
    // Обрабатываем все блюда
    processAllDishes($pdo);
    
    logMessage("🏁 Скрипт завершён.");
    echo "\n";
}

// Запуск скрипта
main();
