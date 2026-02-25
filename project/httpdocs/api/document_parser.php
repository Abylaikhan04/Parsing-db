<?php
/**
 * Извлечение текста из различных форматов документов
 */

/**
 * Извлекает текст из DOCX файла
 */
function extractTextFromDocx(string $filePath): string {
    if (!class_exists('ZipArchive')) {
        throw new Exception('ZipArchive не доступен для обработки DOCX');
    }

    $zip = new ZipArchive();
    if ($zip->open($filePath) !== true) {
        throw new Exception('Не удалось открыть DOCX как ZIP архив');
    }

    // Извлекаем основной документ
    $xml = $zip->getFromName('word/document.xml');
    $zip->close();

    if ($xml === false) {
        throw new Exception('Не найден word/document.xml внутри DOCX');
    }

    // Удаляем XML теги и извлекаем текст
    $xml = preg_replace('/<w:tab[^>]*>/i', "\t", $xml);
    $xml = preg_replace('/<w:br[^>]*>/i', "\n", $xml);
    $xml = preg_replace('/<w:p[^>]*>/i', "\n", $xml);
    
    // Убираем все XML теги
    $text = strip_tags($xml);
    
    // Декодируем HTML entities
    $text = html_entity_decode($text, ENT_QUOTES | ENT_XML1, 'UTF-8');
    
    // Убираем лишние пробелы и переносы
    $text = preg_replace('/\n{3,}/', "\n\n", $text);
    $text = preg_replace('/[ \t]+/', ' ', $text);
    
    return trim($text);
}

/**
 * Извлекает текст из DOC файла (старый формат)
 * Работает без внешних утилит на shared-hosting
 */
function extractTextFromDoc(string $filePath): string {
    $content = file_get_contents($filePath);
    
    if (!$content) {
        return '';
    }
    
    // Убираем бинарный мусор, извлекаем только текст
    // Оставляем латиницу, кириллицу, цифры, знаки препинания
    $text = preg_replace('/[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F-\x9F]/u', ' ', $content);
    
    // Оставляем читаемые символы: латиница, кириллица, цифры, пробелы, знаки
    $text = preg_replace('/[^\x20-\x7E\x{0400}-\x{04FF}\x{0080}-\x{00FF}\s\n\r]/u', '', $text);
    
    // Убираем множественные пробелы
    $text = preg_replace('/[ \t]+/', ' ', $text);
    $text = preg_replace('/\n{3,}/', "\n\n", $text);
    
    return trim($text);
}

/**
 * Извлекает текст из RTF файла
 */
function extractTextFromRtf(string $filePath): string {
    $content = file_get_contents($filePath);
    
    if ($content === false) {
        throw new Exception('Не удалось прочитать RTF файл');
    }
    
    // Убираем RTF команды
    $text = preg_replace('/\{\\\\.*?\}/', '', $content);
    $text = preg_replace('/\\\\./', '', $text);
    $text = preg_replace('/[{}]/', '', $text);
    
    // Убираем управляющие символы
    $text = preg_replace('/[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F-\x9F]/', ' ', $text);
    
    // Декодируем спецсимволы
    $text = html_entity_decode($text, ENT_QUOTES, 'UTF-8');
    
    // Чистим пробелы
    $text = preg_replace('/\s+/', ' ', $text);
    
    return trim($text);
}

/**
 * Извлекает текст из PDF
 * На shared-hosting отправляем PDF напрямую в GPT
 */
function extractTextFromPdf(string $filePath): string {
    // На shared-hosting обычно нет pdftotext
    // Возвращаем null — PDF будет отправлен в GPT как бинарный файл
    return null;
}

/**
 * Универсальная функция извлечения текста из документа
 * Оптимизирована для shared-hosting без root-доступа
 * 
 * @param string $filePath Путь к файлу
 * @param string $extension Расширение файла (doc, docx, rtf, pdf, txt)
 * @return array ['text' => string|null, 'useOriginalFile' => bool, 'warning' => string|null]
 */
function extractTextFromDocument(string $filePath, string $extension): array {
    $extension = strtolower($extension);
    
    try {
        switch ($extension) {
            case 'docx':
                $text = extractTextFromDocx($filePath);
                if (strlen($text) < 20) {
                    return [
                        'text' => $text, 
                        'useOriginalFile' => false,
                        'warning' => 'DOCX файл кажется пустым. Проверьте содержимое.'
                    ];
                }
                return ['text' => $text, 'useOriginalFile' => false, 'warning' => null];
                
            case 'doc':
                $text = extractTextFromDoc($filePath);
                $warning = null;
                if (strlen($text) < 20) {
                    $warning = 'DOC файл старого формата. Рекомендуется пересохранить в DOCX для лучшего качества.';
                }
                return ['text' => $text, 'useOriginalFile' => false, 'warning' => $warning];
                
            case 'rtf':
                $text = extractTextFromRtf($filePath);
                $warning = null;
                if (strlen($text) < 20) {
                    $warning = 'RTF файл кажется пустым или содержит много форматирования. Попробуйте DOCX.';
                }
                return ['text' => $text, 'useOriginalFile' => false, 'warning' => $warning];
                
            case 'pdf':
                $text = extractTextFromPdf($filePath);
                if ($text === null) {
                    // PDF отправим как есть в GPT
                    return [
                        'text' => null, 
                        'useOriginalFile' => true,
                        'warning' => 'PDF отправлен в GPT как бинарный файл. Для лучшего качества конвертируйте в DOCX.'
                    ];
                }
                return ['text' => $text, 'useOriginalFile' => false, 'warning' => null];
                
            case 'txt':
                $text = file_get_contents($filePath);
                return ['text' => $text, 'useOriginalFile' => false, 'warning' => null];
                
            default:
                throw new Exception("Неподдерживаемый формат: $extension");
        }
    } catch (Exception $e) {
        throw new Exception("Ошибка обработки $extension файла: " . $e->getMessage());
    }
}
