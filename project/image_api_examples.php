<?php
/**
 * image_api_examples.php
 * 
 * Примеры интеграции с различными API для поиска изображений
 * Используйте эти функции в fill_all_images.php
 */

// ============================================
// UNSPLASH API
// ============================================

/**
 * Поиск изображения через Unsplash
 * Регистрация: https://unsplash.com/developers
 * 
 * @param string $query Поисковый запрос
 * @param string $accessKey API ключ
 * @return string|null URL изображения
 */
function getImageFromUnsplash($query, $accessKey) {
    $searchQuery = urlencode($query . ' food');
    $apiUrl = "https://api.unsplash.com/search/photos?query={$searchQuery}&per_page=1&client_id={$accessKey}";
    
    $response = @file_get_contents($apiUrl);
    if (!$response) {
        return null;
    }
    
    $data = json_decode($response, true);
    if (isset($data['results'][0]['urls']['regular'])) {
        return $data['results'][0]['urls']['regular'];
    }
    
    return null;
}

// Пример использования:
// $imageUrl = getImageFromUnsplash('Плов', 'YOUR_UNSPLASH_ACCESS_KEY');

// ============================================
// PEXELS API
// ============================================

/**
 * Поиск изображения через Pexels
 * Регистрация: https://www.pexels.com/api/
 * 
 * @param string $query Поисковый запрос
 * @param string $apiKey API ключ
 * @return string|null URL изображения
 */
function getImageFromPexels($query, $apiKey) {
    $searchQuery = urlencode($query . ' food');
    $apiUrl = "https://api.pexels.com/v1/search?query={$searchQuery}&per_page=1";
    
    $context = stream_context_create([
        'http' => [
            'header' => "Authorization: {$apiKey}\r\n"
        ]
    ]);
    
    $response = @file_get_contents($apiUrl, false, $context);
    if (!$response) {
        return null;
    }
    
    $data = json_decode($response, true);
    if (isset($data['photos'][0]['src']['large'])) {
        return $data['photos'][0]['src']['large'];
    }
    
    return null;
}

// Пример использования:
// $imageUrl = getImageFromPexels('Лагман', 'YOUR_PEXELS_API_KEY');

// ============================================
// PIXABAY API
// ============================================

/**
 * Поиск изображения через Pixabay
 * Регистрация: https://pixabay.com/api/docs/
 * 
 * @param string $query Поисковый запрос
 * @param string $apiKey API ключ
 * @return string|null URL изображения
 */
function getImageFromPixabay($query, $apiKey) {
    $searchQuery = urlencode($query . ' food');
    $apiUrl = "https://pixabay.com/api/?key={$apiKey}&q={$searchQuery}&image_type=photo&per_page=3";
    
    $response = @file_get_contents($apiUrl);
    if (!$response) {
        return null;
    }
    
    $data = json_decode($response, true);
    if (isset($data['hits'][0]['largeImageURL'])) {
        return $data['hits'][0]['largeImageURL'];
    }
    
    return null;
}

// Пример использования:
// $imageUrl = getImageFromPixabay('Манты', 'YOUR_PIXABAY_API_KEY');

// ============================================
// PLACEHOLDER IMAGES
// ============================================

/**
 * Генерация placeholder изображения
 * Не требует регистрации, для тестирования
 * 
 * @param string $text Текст на изображении
 * @param int $width Ширина
 * @param int $height Высота
 * @return string URL изображения
 */
function getPlaceholderImage($text, $width = 400, $height = 300) {
    $text = urlencode($text);
    return "https://via.placeholder.com/{$width}x{$height}/4A90E2/FFFFFF?text={$text}";
}

// Пример использования:
// $imageUrl = getPlaceholderImage('Плов', 400, 300);

// ============================================
// GOOGLE CUSTOM SEARCH (требует настройки)
// ============================================

/**
 * Поиск изображения через Google Custom Search
 * Настройка:
 * 1. https://console.developers.google.com/ - создать проект
 * 2. Включить Custom Search API
 * 3. https://cse.google.com/cse/ - создать поисковую систему
 * 
 * @param string $query Поисковый запрос
 * @param string $apiKey API ключ Google
 * @param string $searchEngineId ID поисковой системы
 * @return string|null URL изображения
 */
function getImageFromGoogle($query, $apiKey, $searchEngineId) {
    $searchQuery = urlencode($query . ' food');
    $apiUrl = "https://www.googleapis.com/customsearch/v1?key={$apiKey}&cx={$searchEngineId}&q={$searchQuery}&searchType=image&num=1";
    
    $response = @file_get_contents($apiUrl);
    if (!$response) {
        return null;
    }
    
    $data = json_decode($response, true);
    if (isset($data['items'][0]['link'])) {
        return $data['items'][0]['link'];
    }
    
    return null;
}

// Пример использования:
// $imageUrl = getImageFromGoogle('Бешбармак', 'YOUR_GOOGLE_API_KEY', 'YOUR_SEARCH_ENGINE_ID');

// ============================================
// КОМБИНИРОВАННАЯ ФУНКЦИЯ (с fallback)
// ============================================

/**
 * Умная функция поиска изображения с fallback
 * Пробует несколько сервисов по очереди
 * 
 * @param string $dishName Название блюда
 * @param array $apiKeys Массив с API ключами
 * @return string|null URL изображения
 */
function findImageSmart($dishName, $apiKeys = []) {
    // 1. Пробуем Unsplash (качественные фото)
    if (isset($apiKeys['unsplash'])) {
        $url = getImageFromUnsplash($dishName, $apiKeys['unsplash']);
        if ($url) {
            return $url;
        }
    }
    
    // 2. Пробуем Pexels (бесплатный)
    if (isset($apiKeys['pexels'])) {
        $url = getImageFromPexels($dishName, $apiKeys['pexels']);
        if ($url) {
            return $url;
        }
    }
    
    // 3. Пробуем Pixabay (бесплатный)
    if (isset($apiKeys['pixabay'])) {
        $url = getImageFromPixabay($dishName, $apiKeys['pixabay']);
        if ($url) {
            return $url;
        }
    }
    
    // 4. Fallback: placeholder
    return getPlaceholderImage($dishName);
}

// Пример использования:
/*
$apiKeys = [
    'unsplash' => 'YOUR_UNSPLASH_KEY',
    'pexels' => 'YOUR_PEXELS_KEY',
    'pixabay' => 'YOUR_PIXABAY_KEY'
];

$imageUrl = findImageSmart('Плов', $apiKeys);
*/

// ============================================
// ИНТЕГРАЦИЯ С fill_all_images.php
// ============================================

/**
 * Замените функцию findImageUrlForDish в fill_all_images.php на:
 * 
 * function findImageUrlForDish($dish) {
 *     require_once __DIR__ . '/image_api_examples.php';
 *     
 *     $apiKeys = [
 *         'unsplash' => 'YOUR_UNSPLASH_KEY',
 *         'pexels' => 'YOUR_PEXELS_KEY',
 *         'pixabay' => 'YOUR_PIXABAY_KEY'
 *     ];
 *     
 *     logMessage("   🔍 Поиск изображения для: {$dish['name']} (ID: {$dish['id']})");
 *     
 *     $imageUrl = findImageSmart($dish['name'], $apiKeys);
 *     
 *     if ($imageUrl) {
 *         logMessage("   ✅ Найдено изображение: {$imageUrl}");
 *     } else {
 *         logMessage("   ⚠️  Картинка не найдена");
 *     }
 *     
 *     return $imageUrl;
 * }
 */

// ============================================
// СОВЕТЫ ПО ИСПОЛЬЗОВАНИЮ
// ============================================

/*
1. UNSPLASH - лучший вариант для красивых фотографий еды
   - Бесплатно: 50 запросов/час
   - Платно: больше лимиты
   - Качество: отличное
   
2. PEXELS - хороший бесплатный вариант
   - Бесплатно: без ограничений
   - Качество: хорошее
   - Нужна регистрация
   
3. PIXABAY - простой и бесплатный
   - Бесплатно: без ограничений
   - Качество: среднее-хорошее
   - Простая регистрация
   
4. PLACEHOLDER - только для тестирования
   - Бесплатно: безлимит
   - Качество: заглушка
   - Не требует регистрации

РЕКОМЕНДАЦИЯ:
Используйте комбинированный подход (findImageSmart) с fallback.
Сначала пробуйте качественные сервисы, потом более простые.
*/
