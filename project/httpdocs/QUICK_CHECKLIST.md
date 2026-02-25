# 📋 Быстрая проверка - все файлы готовы к загрузке

## ✅ Список файлов для загрузки на продакшн

### API файлы (папка `/api/`):
- [x] `config.php` - конфигурация БД (ПРОВЕРЬТЕ ПАРОЛЬ!)
- [x] `restaurant_types.php` - API для типов заведений
- [x] `restaurants_by_type.php` - API для списка заведений по типу
- [x] `restaurant_menu.php` - API для меню заведения
- [x] `test_db_connection.php` - диагностика (удалить после проверки!)

### Frontend файлы:
- [x] `registr_login/script.js` - основная логика приложения

---

## 🚀 Команды для загрузки (если используете SSH/SCP)

```bash
# Загрузка API файлов
scp httpdocs/api/config.php user@server:/path/to/httpdocs/api/
scp httpdocs/api/restaurant_types.php user@server:/path/to/httpdocs/api/
scp httpdocs/api/restaurants_by_type.php user@server:/path/to/httpdocs/api/
scp httpdocs/api/restaurant_menu.php user@server:/path/to/httpdocs/api/
scp httpdocs/api/test_db_connection.php user@server:/path/to/httpdocs/api/

# Загрузка frontend файла
scp httpdocs/registr_login/script.js user@server:/path/to/httpdocs/registr_login/
```

---

## ⚠️ ВАЖНО ПЕРЕД ЗАГРУЗКОЙ

### 1. Проверьте пароль БД в `config.php`:
Откройте файл `httpdocs/api/config.php`, строка 23:
```php
$pass = getenv('DB_PASS') ?: '23june1970';  // <-- Замените на актуальный пароль!
```

**Как узнать пароль:**
- Панель Plesk → Базы данных → p-353140_restor_one_db → Пользователи
- Скопируйте или сбросьте пароль
- Вставьте в `config.php`

### 2. Установите права на файлы (если через SSH):
```bash
chmod 644 /path/to/httpdocs/api/*.php
chmod 644 /path/to/httpdocs/registr_login/script.js
```

---

## 🧪 Тестирование после загрузки

### 1. Проверка подключения к БД:
```
https://www.restor-one.com/api/test_db_connection.php
```
Должно показать:
- ✅ PDO доступен
- ✅ Подключение успешно
- ✅ Список таблиц
- ✅ Данные в таблицах

### 2. Проверка API endpoints:
```
https://www.restor-one.com/api/cuisines.php
https://www.restor-one.com/api/restaurant_types.php
https://www.restor-one.com/api/restaurants_by_type.php?type=Ресторан
```
Должны вернуть JSON с данными

### 3. Проверка frontend:
```
https://www.restor-one.com/registr_login/Registr_login_profile_mainPage.html
```
Должны загрузиться:
- Карточки кухонь в разделе "ЕРБ"
- Карточки типов заведений в разделе "Заведения"

---

## 🗑️ После успешной проверки

**Удалите файл с сервера:**
```
httpdocs/api/test_db_connection.php
```

Этот файл нужен только для диагностики и не должен быть публично доступен!

---

## 📊 Статус проверки

- [ ] Файлы загружены на сервер
- [ ] test_db_connection.php показывает успешное подключение
- [ ] API endpoints возвращают данные
- [ ] Frontend загружает и отображает данные
- [ ] test_db_connection.php удалён с сервера

**Готово к работе:** ☐ ДА / ☐ НЕТ

---

Все файлы готовы! Следуйте инструкциям в `DEPLOY_INSTRUCTIONS.md` для подробной информации.
