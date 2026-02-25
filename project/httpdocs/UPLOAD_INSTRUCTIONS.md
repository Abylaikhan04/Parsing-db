# 🚀 КОМАНДЫ ДЛЯ ЗАГРУЗКИ ФАЙЛОВ

## Через PowerShell (Windows)

### Вариант 1: Через SCP (Нужен SSH доступ)

```powershell
# Замените "ваш-домен.com" и "пользователь" на свои данные

# API файлы
scp "C:\Users\user\Downloads\08.12 05_34\httpdocs\api\config.php" пользователь@ваш-домен.com:/httpdocs/api/
scp "C:\Users\user\Downloads\08.12 05_34\httpdocs\api\cuisines.php" пользователь@ваш-домен.com:/httpdocs/api/
scp "C:\Users\user\Downloads\08.12 05_34\httpdocs\api\dishes.php" пользователь@ваш-домен.com:/httpdocs/api/
scp "C:\Users\user\Downloads\08.12 05_34\httpdocs\api\restaurant_types.php" пользователь@ваш-домен.com:/httpdocs/api/
scp "C:\Users\user\Downloads\08.12 05_34\httpdocs\api\restaurants_by_type.php" пользователь@ваш-домен.com:/httpdocs/api/

# Frontend файлы
scp "C:\Users\user\Downloads\08.12 05_34\httpdocs\registr_login\script.js" пользователь@ваш-домен.com:/httpdocs/registr_login/
scp "C:\Users\user\Downloads\08.12 05_34\httpdocs\registr_login\Registr_login_profile_mainPage.html" пользователь@ваш-домен.com:/httpdocs/registr_login/
```

---

## Через FileZilla

1. Откройте FileZilla
2. Подключитесь к вашему серверу
3. Перейдите в папку `/httpdocs/api/`
4. Загрузите файлы:
   - `config.php`
   - `cuisines.php`
   - `dishes.php`
   - `restaurant_types.php`
   - `restaurants_by_type.php`

5. Перейдите в папку `/httpdocs/registr_login/`
6. Загрузите файлы:
   - `script.js`
   - `Registr_login_profile_mainPage.html`

---

## Через Plesk File Manager

1. Войдите в Plesk
2. Перейдите в "Файлы" → "Диспетчер файлов"
3. Откройте папку `httpdocs/api/`
4. Нажмите "Загрузить файлы"
5. Загрузите 5 API файлов
6. Откройте папку `httpdocs/registr_login/`
7. Загрузите 2 frontend файла

---

## Проверка После Загрузки

### Шаг 1: Проверьте что файлы на месте
```powershell
# Через SSH
ssh пользователь@ваш-домен.com
ls -la /httpdocs/api/config.php
ls -la /httpdocs/api/cuisines.php
ls -la /httpdocs/api/dishes.php
ls -la /httpdocs/registr_login/script.js
```

### Шаг 2: Проверьте права доступа
```bash
# Должны быть 644 для PHP и 644 для JS
chmod 644 /httpdocs/api/*.php
chmod 644 /httpdocs/registr_login/script.js
```

### Шаг 3: Проверьте работу API
Откройте в браузере:
```
https://ваш-домен.com/api/cuisines.php
https://ваш-домен.com/api/restaurant_types.php
```

Должен вернуться JSON с данными.

### Шаг 4: Откройте сайт
```
https://ваш-домен.com/registr_login/Registr_login_profile_mainPage.html
```

---

## ⚡ Быстрый Скрипт (PowerShell)

Сохраните этот код в файл `upload.ps1`:

```powershell
# Настройки
$SERVER = "ваш-домен.com"
$USER = "пользователь"
$LOCAL_PATH = "C:\Users\user\Downloads\08.12 05_34\httpdocs"

# API файлы
$API_FILES = @(
    "api/config.php",
    "api/cuisines.php",
    "api/dishes.php",
    "api/restaurant_types.php",
    "api/restaurants_by_type.php"
)

# Frontend файлы
$FRONTEND_FILES = @(
    "registr_login/script.js",
    "registr_login/Registr_login_profile_mainPage.html"
)

Write-Host "Загрузка API файлов..." -ForegroundColor Green
foreach ($file in $API_FILES) {
    $source = Join-Path $LOCAL_PATH $file
    $dest = "${USER}@${SERVER}:/httpdocs/$file"
    Write-Host "  → $file"
    scp $source $dest
}

Write-Host "Загрузка Frontend файлов..." -ForegroundColor Green
foreach ($file in $FRONTEND_FILES) {
    $source = Join-Path $LOCAL_PATH $file
    $dest = "${USER}@${SERVER}:/httpdocs/$file"
    Write-Host "  → $file"
    scp $source $dest
}

Write-Host "✅ Все файлы загружены!" -ForegroundColor Green
Write-Host "Откройте: https://$SERVER/registr_login/Registr_login_profile_mainPage.html" -ForegroundColor Yellow
```

Запустите:
```powershell
.\upload.ps1
```

---

## 🔍 Диагностика Проблем

### Проблема: 404 Not Found для API
```powershell
# Проверьте что файлы на месте
ssh пользователь@ваш-домен.com
ls -la /httpdocs/api/
```

### Проблема: 500 Internal Server Error
```powershell
# Проверьте логи PHP
ssh пользователь@ваш-домен.com
tail -f /logs/error_log
```

### Проблема: Access Denied (БД)
Откройте `config.php` и проверьте:
```php
$user = 'p-353140_restor_one_user';
$pass = '23june1970';  // ← Проверьте этот пароль!
$db   = 'p-353140_restor_one_db';
```

---

## ✅ Чек-лист После Загрузки

- [ ] Файлы загружены на сервер
- [ ] Права доступа 644 для всех файлов
- [ ] API возвращает JSON (проверил в браузере)
- [ ] Сайт открывается без белого экрана
- [ ] В консоли нет ошибок от приложения (только Jam.dev)
- [ ] "Единый Реестр Блюд" показывает кухни
- [ ] "Заведения" показывает типы заведений
- [ ] Модальное окно ЕРБ открывается и показывает блюда

---

**Готово! Сайт работает!** 🎉
