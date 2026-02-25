<?php
// /api/_texts.php

$texts = [

    'bus_route' => [
        'ru' => 'Автобус',
        'kk' => 'Автобус',
        'en' => 'Bus',
    ],

    'stops_count' => [
        'ru' => 'остановок',
        'kk' => 'аялдама',
        'en' => 'stops',
    ],

    'walk_to_stop' => [
        'ru' => 'Пешком до остановки',
        'kk' => 'Аялдамаға дейін жаяу',
        'en' => 'Walk to stop',
    ],

    'no_bus_routes' => [
        'ru' => 'Подходящие автобусные маршруты не найдены',
        'kk' => 'Сәйкес автобус маршруттары табылмады',
        'en' => 'No suitable bus routes found',
    ],
];

if (!function_exists('getText')) {
    function getText(string $key, string $lang = 'ru'): string {
        global $texts;
        return $texts[$key][$lang] ?? $texts[$key]['ru'] ?? $key;
    }
}
