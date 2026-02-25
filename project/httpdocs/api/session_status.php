<?php
// session_status.php - debug endpoint to check PHP session for current request
header('Content-Type: application/json; charset=utf-8');

// CORS for credentialed requests (echo Origin when present)
// CORS for credentialed requests (echo Origin when present)
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin) {
    header('Access-Control-Allow-Origin: ' . $origin);
} else {
    header('Access-Control-Allow-Origin: *');
}
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
header('Vary: Origin');

// Align cookie params with other auth endpoints — avoid forcing domain
$isSecure = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (isset($_SERVER['SERVER_PORT']) && $_SERVER['SERVER_PORT'] == 443);
$samesite = $isSecure ? 'None' : 'Lax';
$current = session_get_cookie_params();
$cookieParams = [
    'lifetime' => $current['lifetime'] ?? 0,
    'path'     => $current['path'] ?? '/',
    'secure'   => $isSecure,
    'httponly' => true,
    'samesite' => $samesite,
];
session_set_cookie_params($cookieParams);

session_start();

// Don't leak sensitive data such as passwords; return minimal session summary
$response = [
    'has_session' => isset($_SESSION) && count($_SESSION) > 0,
    'session_keys' => array_keys($_SESSION ?? []),
    'session' => []
];

// Include only non-sensitive session fields if present
$allowed = ['user_id', 'user_type', 'restaurant_id'];
foreach ($allowed as $k) {
    if (isset($_SESSION[$k])) $response['session'][$k] = $_SESSION[$k];
}

echo json_encode($response, JSON_UNESCAPED_UNICODE);
