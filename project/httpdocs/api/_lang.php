<?php
// /api/_lang.php

function getLang(): string {
    $allowed = ['ru', 'kk', 'en'];

    // 1. Из GET ?lang=
    if (!empty($_GET['lang']) && in_array($_GET['lang'], $allowed)) {
        return $_GET['lang'];
    }

    // 2. Из заголовка Accept-Language
    if (!empty($_SERVER['HTTP_ACCEPT_LANGUAGE'])) {
        $lang = substr($_SERVER['HTTP_ACCEPT_LANGUAGE'], 0, 2);
        if (in_array($lang, $allowed)) {
            return $lang;
        }
    }

    // 3. По умолчанию
    return 'ru';
}
