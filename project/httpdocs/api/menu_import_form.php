<?php
// menu_import_form.php — форма импорта меню через GPT без PHP-сессий

require __DIR__ . '/config.php';

// Переопределяем тип ответа: это HTML-страница, а не JSON
header('Content-Type: text/html; charset=utf-8');

// Пытаемся получить restaurant_id из GET
$restaurantId = isset($_GET['restaurant_id'])
    ? (int)$_GET['restaurant_id']
    : (int)($_GET['rid'] ?? 0);

if ($restaurantId <= 0) {
    http_response_code(400);
    echo 'Не передан идентификатор ресторана (restaurant_id). Откройте форму из личного кабинета.';
    exit;
}

// Читаем название ресторана из базы
$restaurantName = '';
try {
    $stmt = $pdo->prepare('SELECT name FROM restaurants WHERE id = :id');
    $stmt->execute([':id' => $restaurantId]);
    $row = $stmt->fetch(PDO::FETCH_ASSOC);
    if ($row) {
        $restaurantName = $row['name'];
    }
} catch (PDOException $e) { /* можно игнорировать */ }

?>
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Импорт меню через GPT</title>
    <style>
        body { font-family: Arial, sans-serif; background:#f6f6f6; margin:0; padding:20px; }
        .container { max-width: 900px; margin:0 auto; background:#fff; padding:24px; border-radius:10px; box-shadow:0 4px 16px rgba(0,0,0,0.08); }
        h1 { margin-top:0; }
        .field { margin-bottom:16px; }
        label { display:block; font-weight:600; margin-bottom:6px; }
        input[type="file"], textarea {
            width:100%; padding:10px; border:1px solid #ccc;
            border-radius:6px; box-sizing:border-box;
        }
        textarea { min-height:90px; resize:vertical; }
        .btn {
            display:inline-block; padding:12px 18px;
            background:#2563eb; color:#fff; border:none;
            border-radius:8px; cursor:pointer; font-size:15px;
        }
        .note { color:#555; font-size:14px; margin-top:8px; }
        .restaurant-box {
            padding:12px 14px; background:#f0f4ff;
            border:1px solid #d9e2ff; border-radius:8px;
            margin-bottom:16px;
        }
        .format-info {
            background:#e8f5e9; border:1px solid #4caf50;
            padding:12px; border-radius:6px; margin-bottom:16px;
        }
        .format-info strong { color:#2e7d32; }
        .format-list { margin:8px 0 0 20px; font-size:14px; }
        
        /* Индикатор загрузки */
        .loading-overlay {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            z-index: 9999;
            justify-content: center;
            align-items: center;
        }
        .loading-overlay.active { display: flex; }
        .loading-content {
            background: #fff;
            padding: 40px 50px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #2563eb;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .loading-text {
            font-size: 18px;
            font-weight: 600;
            color: #333;
            margin-bottom: 10px;
        }
        .loading-subtext {
            font-size: 14px;
            color: #666;
        }
    </style>
    <script>
        document.addEventListener('DOMContentLoaded', function() {
            const form = document.querySelector('form');
            const loadingOverlay = document.getElementById('loadingOverlay');
            
            form.addEventListener('submit', function(e) {
                // Проверяем, что файл выбран
                const fileInput = document.getElementById('menu_file');
                if (!fileInput.files || !fileInput.files.length) {
                    alert('Пожалуйста, выберите файл меню');
                    e.preventDefault();
                    return;
                }
                
                // Показываем индикатор загрузки
                loadingOverlay.classList.add('active');
            });
        });
    </script>
</head>
<body>

<!-- Индикатор загрузки -->
<div id="loadingOverlay" class="loading-overlay">
    <div class="loading-content">
        <div class="spinner"></div>
        <div class="loading-text">⏳ Обработка файла...</div>
        <div class="loading-subtext">GPT анализирует меню. Это может занять 10-30 секунд</div>
    </div>
</div>

<div class="container">

    <h1>Импорт меню через GPT</h1>
    
    <div class="format-info">
        <strong>⭐ Рекомендуется: DOCX (Word 2007+)</strong>
        <ul class="format-list">
            <li><strong>DOCX</strong> — лучший вариант, работает идеально</li>
            <li><strong>TXT</strong> — простой текст, отлично работает</li>
            <li><strong>PDF</strong> — хорошо для текстовых PDF (не сканов)</li>
            <li><strong>DOC/RTF</strong> — старые форматы, лучше пересохранить в DOCX</li>
        </ul>
    </div>

    <p class="note">Загрузите файл меню. GPT распознает блюда, покажет предпросмотр и предложит добавить их в базу.</p>

    <div class="restaurant-box">
        <strong>Ресторан:</strong>
        <?= htmlspecialchars($restaurantName !== '' ? $restaurantName : ('ID ' . $restaurantId)); ?>
    </div>

    <form action="/api/menu_import_process.php" method="POST" enctype="multipart/form-data">
        <input type="hidden" name="restaurant_id" value="<?= $restaurantId; ?>">

        <div class="field">
            <label for="menu_file">Файл меню (doc, docx, pdf, txt, rtf)</label>
            <input type="file" id="menu_file" name="menu_file"
                   accept=".doc,.docx,.pdf,.txt,.rtf" required>
        </div>

        <div class="field">
            <label for="extra_prompt">Дополнительные подсказки (опционально)</label>
            <textarea id="extra_prompt" name="extra_prompt"
                      placeholder="Например: перевести цены в тенге, не создавать напитки и т.п."></textarea>
        </div>

        <button type="submit" class="btn">Отправить в GPT и показать предпросмотр</button>
    </form>

</div>
</body>
</html>
