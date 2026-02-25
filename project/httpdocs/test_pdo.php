<?php
header('Content-Type: text/plain; charset=utf-8');

echo "PHP version: " . PHP_VERSION . PHP_EOL;
echo "PDO class exists: " . (class_exists('PDO') ? 'YES' : 'NO') . PHP_EOL;
echo "PDO drivers: " . implode(', ', PDO::getAvailableDrivers()) . PHP_EOL;
