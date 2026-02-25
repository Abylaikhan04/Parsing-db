<?php
// Ключи берём из окружения или из фиксированного значения
function getOpenAiApiKey(): string {
    // Сначала проверяем переменные окружения
    $key = getenv('OPENROUTER_API_KEY');
    if (!$key || trim($key) === '') {
        $key = getenv('OPENAI_API_KEY') ?: '';
    }
    
    // Если не нашли в окружении - используем фиксированный ключ
    // ⚠️ ВСТАВЬТЕ ВАПЛЮЧ ОТ OPENROUTER.AI СЮДА:
    if (!$key || trim($key) === '') {
        $key = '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';
    }
    
    return $key;
}

/**
 * Вызов GPT через OpenRouter для парсинга меню
 * 
 * @param string $input Путь к файлу ИЛИ уже извлечённый текст
 * @param string $restaurantName Название ресторана
 * @param string $model Модель OpenRouter
 * @param string $extraPrompt Дополнительные инструкции
 * @param bool $isFilePath True если $input это путь к файлу, False если это текст
 */
function callOpenAiMenuParser(
    string $input,
    string $restaurantName = '',
    string $model = 'tngtech/deepseek-r1t2-chimera:free',
    string $extraPrompt = '',
    bool $isFilePath = true
): array {

    // Определяем, работаем с файлом или текстом
    if ($isFilePath) {
        if (!is_readable($input)) {
            return ['success' => false, 'error' => 'Файл не читается'];
        }
        $fileContent = file_get_contents($input);
        $base64      = base64_encode($fileContent);
        $mime        = mime_content_type($input) ?: 'application/octet-stream';
    }

    // SYSTEM PROMPT — сразу задаём формат
    $systemMessage = <<<PROMPT
You are a highly robust restaurant menu parser.

Your job:
- Extract ALL dishes from the attached file.
- For each dish detect:
  - name
  - category (create if missing: Горячее, Супы, Салаты, Напитки, Десерты, Другое)
  - price (NUMBER ONLY, no currency symbols)
  - description (short)
  - ingredients (if possible)
  - time_to_prepare (optional, may be empty)
  - image_url (empty)

Rules:
- Ignore phone numbers, addresses, delivery info, ads.
- Ignore non-food items.
- Output ONLY valid JSON, no extra text, no comments.

JSON format STRICTLY:

{
  "dishes": [
    {
      "name": "string",
      "category": "string",
      "price": 0,
      "description": "string",
      "ingredients": "string",
      "time_to_prepare": "string",
      "image_url": "string"
    }
  ]
}
PROMPT;

    // USER message для OpenRouter (content — массив)
    if ($isFilePath) {
        // Отправляем файл (PDF)
        $userMessage = [
            [
                "type" => "text",
                "text" =>
                    "Restaurant: {$restaurantName}\n".
                    "Parse the attached file and extract all dishes, categories and prices."
            ],
            [
                "type" => "input_file",
                "input_file" => [
                    "mime_type" => $mime,
                    "data"      => $base64
                ]
            ]
        ];
    } else {
        // Отправляем извлечённый текст
        $userMessage = [
            [
                "type" => "text",
                "text" =>
                    "Restaurant: {$restaurantName}\n".
                    "Parse the following menu text and extract all dishes, categories and prices.\n\n".
                    "MENU TEXT:\n{$input}"
            ]
        ];
    }

    if ($extraPrompt !== '') {
        $userMessage[0]['text'] .= "\nAdditional instructions:\n{$extraPrompt}";
    }

    // ВАЖНО: маленький max_tokens, чтобы не было ошибки кредитов
    $payload = [
        "model"      => $model,          // например: openai/gpt-5 или openai/gpt-4.1-mini
        "messages"   => [
            ["role" => "system", "content" => $systemMessage],
            ["role" => "user",   "content" => $userMessage],
        ],
        "temperature" => 0.0,
        "max_tokens"  => 2000,           // 🔥 снизили, чтобы гарантированно влезать в лимит
    ];

    $ch = curl_init("https://openrouter.ai/api/v1/chat/completions");

    curl_setopt_array($ch, [
        CURLOPT_POST           => true,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_HTTPHEADER     => [
            "Content-Type: application/json",
            "Authorization: Bearer " . getOpenAiApiKey(),
            "HTTP-Referer: https://restor-one.com",
            "X-Title: RestorOneGPT"
        ],
        CURLOPT_POSTFIELDS     => json_encode($payload, JSON_UNESCAPED_UNICODE),
        CURLOPT_TIMEOUT        => 200,
    ]);

    $response = curl_exec($ch);

    if ($response === false) {
        return ["success" => false, "error" => curl_error($ch)];
    }

    $code    = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $decoded = json_decode($response, true);
    curl_close($ch);

    if ($code >= 400 || !$decoded) {
        return [
            "success" => false,
            "error"   => $decoded['error']['message'] ?? "HTTP $code",
        ];
    }

    return [
        "success"      => true,
        "content"      => $decoded['choices'][0]['message']['content'] ?? '',
        "raw_response" => $decoded,
    ];
}
