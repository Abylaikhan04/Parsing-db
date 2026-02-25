<?php
// menu_import_process.php — отправка файла в GPT, предпросмотр и вставка в БД

// ВАЖНО: устанавливаем заголовок ДО любых require
header('Content-Type: text/html; charset=utf-8');

require __DIR__ . '/config.php';
require __DIR__ . '/openai_client.php';
require __DIR__ . '/document_parser.php';


function renderError(string $message, int $restaurantId = 0): void {
    ?>
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Ошибка импорта меню</title>
        <style>
            body { font-family: Arial, sans-serif; background:#f6f6f6; padding:20px; }
            .container {
                max-width:800px; margin:0 auto;
                background:#fff; padding:20px;
                border-radius:8px; box-shadow:0 4px 12px rgba(0,0,0,0.1);
            }
            a { color:#007bff; text-decoration:none; }
            a:hover { text-decoration:underline; }
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Ошибка</h2>
            <p style="color:#c00;"><?= htmlspecialchars($message, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></p>
            <p>
                <?php if ($restaurantId > 0): ?>
                    <a href="menu_import_form.php?restaurant_id=<?= (int)$restaurantId ?>">Вернуться к форме</a>
                <?php else: ?>
                    <a href="/registr_login/menu_import_form.php">Вернуться к форме</a>
                <?php endif; ?>
            </p>
        </div>
    </body>
    </html>
    <?php
    exit;
}

// Удаляет ```json ... ```
function cleanupJsonString(string $content): string {
    // убираем пробелы и переносы
    $trimmed = trim($content);

    // 1. Если ответ в ```json ... ``` или ``` ... ```
    if (preg_match('/```json(.*)```/is', $trimmed, $m) ||
        preg_match('/```(.*)```/is', $trimmed, $m)) {
        $trimmed = trim($m[1]);
    }

    // 2. Убираем BOM, если вдруг есть
    $trimmed = preg_replace('/^\xEF\xBB\xBF/', '', $trimmed);

    // 3. Вытащим "сердцевину" между первым { и последней }
    $start = strpos($trimmed, '{');
    $end   = strrpos($trimmed, '}');

    if ($start !== false && $end !== false && $end > $start) {
        $trimmed = substr($trimmed, $start, $end - $start + 1);
    }

    return trim($trimmed);
}


function normalizeDish(array $dish): array {
    $normalized = [
        'name'             => trim($dish['name'] ?? ''),
        'category'         => trim($dish['category'] ?? ''),
        'price'            => $dish['price'] ?? null,
        'cuisines'         => trim($dish['cuisines'] ?? ''),
        'ingredients'      => $dish['ingredients'] ?? '',
        'image_url'        => trim($dish['image_url'] ?? ''),
    ];

    if ($normalized['price'] === '' || $normalized['price'] === null) {
        $normalized['price'] = null;
    } else {
        $normalized['price'] = (float)$normalized['price'];
    }

    return $normalized;
}



if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: menu_import_form.php');
    exit;
}

/* ================================
   ЭТАП 2 — ПОДТВЕРЖДЕНИЕ СОХРАНЕНИЯ
================================ */
if (!empty($_POST['confirm']) && $_POST['confirm'] === '1') {

    $restaurantId = (int)($_POST['restaurant_id'] ?? 0);
    $payloadJson  = $_POST['parsed_json'] ?? '';

    if ($restaurantId <= 0 || $payloadJson === '') {
        renderError('Не переданы данные для сохранения.', $restaurantId);
    }

    $decoded = json_decode($payloadJson, true);

    if (!is_array($decoded) || !isset($decoded['dishes'])) {
        renderError('Неверный JSON для сохранения.', $restaurantId);
    }

    try {
        $stmt = $pdo->prepare("SELECT id, name FROM restaurants WHERE id = :id");
        $stmt->execute([':id' => $restaurantId]);
        $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);

        if (!$restaurant) {
            renderError('Ресторан не найден.', $restaurantId);
        }
    } catch (PDOException $e) {
        renderError('Ошибка БД: ' . $e->getMessage(), $restaurantId);
    }

    $dishes = array_map('normalizeDish', $decoded['dishes']);

    try {
        // Read dishes table columns to avoid crashes on schema differences
        $dishCols = [];
        $stmtCols = $pdo->query("SHOW COLUMNS FROM dishes");
        foreach ($stmtCols->fetchAll(PDO::FETCH_ASSOC) as $r) {
            $dishCols[$r['Field']] = true;
        }

        $pdo->beginTransaction();

        // Build INSERT dynamically (current DB: name, category, cuisines, price, ingredients, image_url)
        $insertFields = [];
        $insertParams = [];
        foreach (['name','category','cuisines','price','ingredients','image_url'] as $f) {
            if (isset($dishCols[$f])) {
                $insertFields[] = $f;
                $insertParams[] = ':' . $f;
            }
        }
        if (!in_array('name', $insertFields, true)) {
            throw new RuntimeException('DB schema error: dishes.name column not found');
        }

        $insertDish = $pdo->prepare(
            "INSERT INTO dishes (" . implode(', ', $insertFields) . ") VALUES (" . implode(', ', $insertParams) . ")"
        );

        $checkExist = $pdo->prepare("
            SELECT d.id FROM dishes d
            JOIN restaurant_dishes rd ON rd.dish_id = d.id
            WHERE rd.restaurant_id = :rid AND d.name = :name
            LIMIT 1
        ");

        $linkDish = $pdo->prepare("
            INSERT IGNORE INTO restaurant_dishes (restaurant_id, dish_id)
            VALUES (:rid, :did)
        ");

        foreach ($dishes as $dish) {

            if ($dish['name'] === '') continue;

            $checkExist->execute([
                ':rid'  => $restaurantId,
                ':name' => $dish['name']
            ]);

            $existingId = $checkExist->fetchColumn();

            if ($existingId) {
                // Блюдо уже существует и привязано к ресторану - пропускаем
                $dishId = (int)$existingId;
                // Пытаемся привязать (IGNORE пропустит, если уже есть)
                $linkDish->execute([
                    ':rid' => $restaurantId,
                    ':did' => $dishId
                ]);
            } else {
                // Создаём новое блюдо
                $payload = [];
                foreach ($insertFields as $field) {
                    if ($field === 'name') {
                        $payload[':name'] = $dish['name'];
                        continue;
                    }

                    if ($field === 'price') {
                        $payload[':price'] = $dish['price'];
                        continue;
                    }

                    if ($field === 'ingredients') {
                        $ing = $dish['ingredients'];
                        if (is_array($ing)) {
                            $payload[':ingredients'] = json_encode($ing, JSON_UNESCAPED_UNICODE);
                        } else {
                            $payload[':ingredients'] = trim((string)$ing) !== '' ? (string)$ing : null;
                        }
                        continue;
                    }

                    $val = trim((string)($dish[$field] ?? ''));
                    $payload[':' . $field] = $val !== '' ? $val : null;
                }

                $insertDish->execute($payload);
                $dishId = (int)$pdo->lastInsertId();
                
                // Привязываем к ресторану
                $linkDish->execute([
                    ':rid' => $restaurantId,
                    ':did' => $dishId
                ]);
            }
        }

        $pdo->commit();

    } catch (PDOException $e) {

        $pdo->rollBack();
        renderError('Ошибка сохранения: ' . $e->getMessage(), $restaurantId);
    }

    // Успешное сохранение - перенаправляем в личный кабинет
    ?>
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Импорт завершён</title>
        <style>
            body { font-family: Arial, sans-serif; background:#f6f6f6; padding:20px; }
            .success-container {
                max-width:800px; margin:50px auto;
                background:#fff; padding:40px;
                border-radius:12px; box-shadow:0 4px 20px rgba(0,0,0,0.1);
                text-align:center;
            }
            .success-icon { font-size: 4rem; color: #00ff66; margin-bottom: 1rem; }
            h2 { color: #2d3748; margin-bottom: 1rem; }
            p { color: #718096; font-size: 1.1rem; margin-bottom: 2rem; }
            .btn-group { display: flex; gap: 1rem; justify-content: center; margin-top: 2rem; }
            .btn {
                padding: 12px 24px; border-radius: 8px;
                text-decoration: none; font-weight: 600;
                transition: all 0.3s;
            }
            .btn-primary {
                background: #00ff66; color: #2d3748;
            }
            .btn-primary:hover { background: #00cc52; }
            .btn-secondary {
                background: #e2e8f0; color: #2d3748;
            }
            .btn-secondary:hover { background: #cbd5e0; }
        </style>
        <script>
            // Уведомляем родительское окно об успешном импорте
            if (window.parent && window.parent !== window) {
                window.parent.postMessage({ type: 'menuImported', restaurantId: <?= $restaurantId ?> }, '*');
            }
            
            // Перенаправляем через 3 секунды
            setTimeout(function() {
                if (window.parent && window.parent !== window) {
                    // Если внутри iframe - просто уведомляем родителя
                    window.parent.postMessage({ type: 'menuImported', restaurantId: <?= $restaurantId ?> }, '*');
                } else {
                    // Если открыто в новой вкладке - редиректим
                    window.location.href = '/registr_login/Registr_login_profile_mainPage.html#my-menu';
                }
            }, 3000);
        </script>
    </head>
    <body>
        <div class="success-container">
            <div class="success-icon">✅</div>
            <h2>Импорт завершён успешно!</h2>
            <p>Блюда добавлены в меню вашего ресторана.</p>
            <p style="font-size: 0.9rem; color: #a0aec0;">Через 3 секунды вы будете перенаправлены в личный кабинет...</p>
            <div class="btn-group">
                <a href="/registr_login/Registr_login_profile_mainPage.html#my-menu" class="btn btn-primary">
                    🏠 Перейти в личный кабинет
                </a>
                <a href="menu_import_form.php?restaurant_id=<?= $restaurantId ?>" class="btn btn-secondary">
                    ➕ Импортировать ещё
                </a>
            </div>
        </div>
    </body>
    </html>
    <?php
    exit;
}

/* ================================
   ЭТАП 1 — ОТПРАВКА ФАЙЛА В GPT
================================ */

$restaurantId = (int)($_POST['restaurant_id'] ?? 0);
$extraPrompt  = trim($_POST['extra_prompt'] ?? '');

if ($restaurantId <= 0) {
    renderError('Не выбран ресторан.', 0);
}

try {
    $stmt = $pdo->prepare("SELECT id, name FROM restaurants WHERE id = :id");
    $stmt->execute([':id' => $restaurantId]);
    $restaurant = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$restaurant) {
        renderError('Ресторан не найден.', $restaurantId);
    }

} catch(PDOException $e) {
    renderError('Ошибка БД: ' . $e->getMessage(), $restaurantId);
}

if (!isset($_FILES['menu_file']) || $_FILES['menu_file']['error'] !== UPLOAD_ERR_OK) {
    renderError('Файл меню не загружен.', $restaurantId);
}

$allowedExt = ['pdf', 'txt', 'doc', 'docx', 'rtf'];


$ext = strtolower(pathinfo($_FILES['menu_file']['name'], PATHINFO_EXTENSION));

if (!in_array($ext, $allowedExt)) {
    renderError("Недопустимый формат файла: $ext", $restaurantId);
}

$uploadDir = __DIR__ . "/tmp";

if (!is_dir($uploadDir)) {
    mkdir($uploadDir, 0755, true);
} else {
    @chmod($uploadDir, 0755);
}

// Ограничение размера файла (10 МБ)
if (!empty($_FILES['menu_file']['size']) && (int)$_FILES['menu_file']['size'] > 10 * 1024 * 1024) {
    renderError('Файл слишком большой. Максимум 10 МБ.', $restaurantId);
}

$tmpPath = $uploadDir . "/" . uniqid("menu_", true) . "." . $ext;

if (!move_uploaded_file($_FILES['menu_file']['tmp_name'], $tmpPath)) {
    renderError('Не удалось сохранить файл.', $restaurantId);
}

// Очистка старых файлов (>24ч)
$now = time();
foreach (glob($uploadDir . '/*') as $file) {
    if (is_file($file) && ($now - @filemtime($file)) > 86400) {
        @unlink($file);
    }
}

// Извлекаем текст из документа
try {
    $extracted = extractTextFromDocument($tmpPath, $ext);
    $warning = $extracted['warning'] ?? null;
    
    if ($extracted['useOriginalFile']) {
        // PDF отправляем как есть
        $result = callOpenAiMenuParser($tmpPath, $restaurant['name'], 'tngtech/deepseek-r1t2-chimera:free', $extraPrompt, true);
    } else {
        // Отправляем извлечённый текст
        $result = callOpenAiMenuParser($extracted['text'], $restaurant['name'], 'tngtech/deepseek-r1t2-chimera:free', $extraPrompt, false);
    }
} catch (Exception $e) {
    @unlink($tmpPath);
    renderError('Ошибка обработки документа: ' . $e->getMessage(), $restaurantId);
}

@unlink($tmpPath);

if (!$result['success']) {
    renderError("GPT ошибка: " . $result['error'], $restaurantId);
}

$cleanJson = cleanupJsonString($result['content']);
$decoded   = json_decode($cleanJson, true);

if (!is_array($decoded) || !isset($decoded['dishes'])) {
    renderError('Не удалось распознать JSON от GPT.', $restaurantId);
}

$preview = [];

foreach ($decoded['dishes'] as $dish) {
    $n = normalizeDish($dish);
    if ($n['name'] !== '') $preview[] = $n;
}

if (!$preview) {
    renderError('GPT не нашёл блюда.', $restaurantId);
}

$payloadForSave = ['dishes' => $preview];
?>
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>Предпросмотр</title>
<style>
    body { font-family:Arial; background:#f6f6f6; padding:20px; }
    .container { max-width:1100px; margin:auto; background:#fff; padding:20px; border-radius:8px; }
    table { width:100%; border-collapse:collapse; margin-top:15px; }
    th,td{ padding:8px; border:1px solid #ddd; vertical-align:top; }
    th{ background:#efefef; }
</style>
</head>
<body>
<div class="container">

<h2>Предпросмотр блюд для: <?= htmlspecialchars($restaurant['name']) ?></h2>

<?php if (isset($warning) && $warning): ?>
<div style="background:#fff3cd;border:1px solid #ffc107;padding:12px;border-radius:6px;margin-bottom:16px;">
    ⚠️ <?= htmlspecialchars($warning) ?>
</div>
<?php endif; ?>

<table>
<thead>
<tr>
<th>#</th><th>Название</th><th>Категория</th><th>Цена</th>
<th>Описание</th><th>Ингредиенты</th><th>Время</th><th>Картинка</th>
</tr>
</thead>
<tbody>

<?php foreach ($preview as $i => $d): ?>
<tr>
<td><?= $i+1 ?></td>
<td><?= htmlspecialchars($d['name']) ?></td>
<td><?= htmlspecialchars($d['category']) ?></td>
<td><?= $d['price'] !== null ? $d['price'] : '—' ?></td>
<td><?= nl2br(htmlspecialchars($d['description'])) ?></td>
<td><?= nl2br(htmlspecialchars($d['ingredients'])) ?></td>
<td><?= htmlspecialchars($d['time_to_prepare']) ?></td>
<td><?= htmlspecialchars($d['image_url']) ?></td>
</tr>
<?php endforeach; ?>

</tbody>
</table>

<form method="POST" action="menu_import_process.php" style="margin-top:20px;">
    <input type="hidden" name="confirm" value="1">
    <input type="hidden" name="restaurant_id" value="<?= $restaurantId ?>">
    <input type="hidden" name="parsed_json"
           value='<?= json_encode($payloadForSave, JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_APOS | JSON_HEX_AMP | JSON_HEX_QUOT); ?>'>
    <button style="padding:10px 20px;">Подтвердить импорт</button>
</form>

<p style="margin-top:10px;">
    <a href="menu_import_form.php?restaurant_id=<?= $restaurantId ?>">Назад</a>
</p>

<h3>Ответ GPT (сырой JSON)</h3>
<pre><?= htmlspecialchars($cleanJson) ?></pre>

</div>
</body>
</html>