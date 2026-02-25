@echo off
chcp 65001 >nul
echo ========================================
echo ЗАПУСК ПАРСИНГА МЕНЮ АЛМАТЫ
echo ========================================
echo Ресторанов: 1631
echo Время: ~13-14 часов
echo Логи: almaty_parsing_log.txt
echo ========================================
echo.
py -3.11 parse_wolt_almaty_menus.py > almaty_parsing_log.txt 2>&1
echo.
echo ПАРСИНГ ЗАВЕРШЕН
pause
