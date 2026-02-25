<?php
/**
 * Проверка изображений блюд
 * Показывает первые 10 блюд с изображениями
 */

require __DIR__ . '/api/config.php';

?>
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Проверка изображений блюд</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 2rem;
            font-size: 2.5rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .stats {
            background: white;
            padding: 1.5rem;
            border-radius: 12px;
            margin-bottom: 2rem;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .stats h2 {
            color: #667eea;
            margin-bottom: 1rem;
        }
        
        .stat-row {
            display: flex;
            justify-content: space-between;
            padding: 0.5rem 0;
            border-bottom: 1px solid #eee;
        }
        
        .stat-row:last-child {
            border-bottom: none;
        }
        
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 1.5rem;
        }
        
        .card {
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            transition: transform 0.3s;
        }
        
        .card:hover {
            transform: translateY(-5px);
        }
        
        .card-image {
            width: 100%;
            height: 200px;
            object-fit: cover;
            background: #f0f0f0;
        }
        
        .card-content {
            padding: 1rem;
        }
        
        .card-id {
            color: #999;
            font-size: 0.875rem;
            margin-bottom: 0.5rem;
        }
        
        .card-name {
            font-size: 1.125rem;
            font-weight: 600;
            color: #333;
            margin-bottom: 0.5rem;
        }
        
        .card-category {
            color: #667eea;
            font-size: 0.875rem;
            margin-bottom: 0.75rem;
        }
        
        .card-url {
            font-size: 0.75rem;
            color: #666;
            word-break: break-all;
            background: #f5f5f5;
            padding: 0.5rem;
            border-radius: 4px;
            max-height: 60px;
            overflow: hidden;
        }
        
        .error {
            background: #fee;
            color: #c33;
            padding: 1rem;
            border-radius: 8px;
            margin-bottom: 1rem;
        }
        
        .success {
            background: #efe;
            color: #3c3;
            padding: 1rem;
            border-radius: 8px;
            margin-bottom: 1rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🖼️ Проверка изображений блюд</h1>
        
        <?php
        try {
            // Статистика
            $stmt = $pdo->query("
                SELECT 
                    COUNT(*) as total,
                    COUNT(image_url) as with_images,
                    COUNT(*) - COUNT(image_url) as without_images
                FROM dishes
            ");
            $stats = $stmt->fetch(PDO::FETCH_ASSOC);
            
            echo '<div class="stats">';
            echo '<h2>📊 Статистика</h2>';
            echo '<div class="stat-row"><span>Всего блюд:</span><strong>' . $stats['total'] . '</strong></div>';
            echo '<div class="stat-row"><span>С изображениями:</span><strong>' . $stats['with_images'] . '</strong></div>';
            echo '<div class="stat-row"><span>Без изображений:</span><strong>' . $stats['without_images'] . '</strong></div>';
            echo '</div>';
            
            // Получаем блюда с изображениями
            $stmt = $pdo->query("
                SELECT id, name, category, image_url 
                FROM dishes 
                WHERE image_url IS NOT NULL 
                ORDER BY id ASC 
                LIMIT 20
            ");
            $dishes = $stmt->fetchAll(PDO::FETCH_ASSOC);
            
            if (count($dishes) > 0) {
                echo '<div class="success">✅ Найдено ' . count($dishes) . ' блюд с изображениями (показаны первые 20)</div>';
                echo '<div class="grid">';
                
                foreach ($dishes as $dish) {
                    echo '<div class="card">';
                    echo '<img src="' . htmlspecialchars($dish['image_url']) . '" 
                              alt="' . htmlspecialchars($dish['name']) . '" 
                              class="card-image"
                              onerror="this.src=\'https://via.placeholder.com/300x200?text=Image+Not+Found\'">';
                    echo '<div class="card-content">';
                    echo '<div class="card-id">ID: ' . $dish['id'] . '</div>';
                    echo '<div class="card-name">' . htmlspecialchars($dish['name']) . '</div>';
                    echo '<div class="card-category">' . htmlspecialchars($dish['category'] ?? 'Не указана') . '</div>';
                    echo '<div class="card-url">' . htmlspecialchars($dish['image_url']) . '</div>';
                    echo '</div>';
                    echo '</div>';
                }
                
                echo '</div>';
            } else {
                echo '<div class="error">❌ Блюд с изображениями не найдено</div>';
            }
            
        } catch (PDOException $e) {
            echo '<div class="error">❌ Ошибка базы данных: ' . htmlspecialchars($e->getMessage()) . '</div>';
        }
        ?>
    </div>
</body>
</html>
