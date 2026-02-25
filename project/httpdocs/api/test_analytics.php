<?php
/**
 * ═══════════════════════════════════════════════════════════════
 * 🧪 ТЕСТ АНАЛИТИКИ API
 * ═══════════════════════════════════════════════════════════════
 *
 * Использование: откройте в браузере
 * http://localhost/api/test_analytics.php?user_id=YOUR_BUSINESS_USER_ID
 */

require_once __DIR__ . '/config.php';

// Получаем user_id из GET параметра
$userId = $_GET['user_id'] ?? null;

if (!$userId) {
    die('❌ Укажите user_id в URL: ?user_id=123');
}

// Симулируем авторизацию
$_SERVER['HTTP_AUTHORIZATION'] = "Bearer $userId";

// Тестируем все периоды
$periods = ['day', 'week', 'month'];
$results = [];

echo "<h1>🧪 Тест Аналитики API</h1>";
echo "<p><strong>User ID:</strong> $userId</p>";
echo "<hr>";

foreach ($periods as $period) {
    echo "<h2>📊 Период: $period</h2>";

    // Вызываем API
    $_GET['period'] = $period;

    ob_start();
    include __DIR__ . '/business_analytics.php';
    $output = ob_get_clean();

    $data = json_decode($output, true);

    if ($data && $data['success']) {
        echo "<pre style='background: #f0f0f0; padding: 15px; border-radius: 8px;'>";
        echo "✅ Успешно\n\n";
        echo "📈 Выручка: " . number_format($data['summary']['revenue'], 0, ',', ' ') . " ₸\n";
        echo "💰 Средний чек: " . number_format($data['summary']['avg_check'], 0, ',', ' ') . " ₸\n";
        echo "📦 Заказов: " . $data['summary']['orders_count'] . "\n";
        echo "📊 Рост: " . ($data['summary']['growth_percent'] ?? 'N/A') . "%\n\n";

        echo "📊 График (" . count($data['chart']) . " точек):\n";
        foreach (array_slice($data['chart'], 0, 5) as $point) {
            echo "  • {$point['label']}: " . number_format($point['value'], 0, ',', ' ') . " ₸\n";
        }

        echo "\n🏆 Топ блюд:\n";
        foreach ($data['top_dishes'] as $dish) {
            echo "  • {$dish['name']}: {$dish['quantity']} шт\n";
        }

        echo "</pre>";
    } else {
        echo "<pre style='background: #ffe0e0; padding: 15px; border-radius: 8px; color: red;'>";
        echo "❌ Ошибка\n\n";
        echo json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
        echo "</pre>";
    }

    echo "<hr>";
}

echo "<h2>✅ Тест завершён</h2>";
echo "<p><a href='?user_id=$userId'>🔄 Повторить тест</a></p>";

