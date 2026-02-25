# Инструкция по установке системы пользователей

## Шаг 1: Исправление базы данных (обязательно!)

Сначала нужно исправить проблемы с AUTO_INCREMENT, иначе импорт меню не будет работать.

### В phpMyAdmin:

1. Откройте phpMyAdmin на вашем хостинге
2. Выберите базу данных `p-353140_restor_one_db`
3. Перейдите на вкладку **SQL**
4. Скопируйте и выполните содержимое файла `api/fix_database.sql`:

```sql
-- Исправление AUTO_INCREMENT для restaurant_dishes
ALTER TABLE restaurant_dishes 
MODIFY COLUMN id INT NOT NULL AUTO_INCREMENT;

-- Исправление неправильного restaurant_id (1000001 -> 47)
UPDATE restaurant_dishes 
SET restaurant_id = 47 
WHERE restaurant_id = 1000001;

UPDATE restaurants 
SET id = 47 
WHERE id = 1000001;

-- Проверка: показать текущие AUTO_INCREMENT
SELECT 
    TABLE_NAME, 
    AUTO_INCREMENT 
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'p-353140_restor_one_db' 
AND TABLE_NAME IN ('restaurants', 'dishes', 'restaurant_dishes');
```

5. Нажмите **Выполнить** (Go)
6. Проверьте, что не появилось ошибок

---

## Шаг 2: Создание таблицы users

После исправления базы создайте таблицу пользователей.

### В phpMyAdmin:

1. На той же вкладке **SQL**
2. Скопируйте и выполните содержимое файла `api/create_users_table.sql`:

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(100) DEFAULT NULL,
    type ENUM('business', 'regular') NOT NULL DEFAULT 'regular',
    restaurant_id INT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_users_restaurant 
        FOREIGN KEY (restaurant_id) 
        REFERENCES restaurants(id) 
        ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Индексы для быстрого поиска
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_type ON users(type);
CREATE INDEX idx_users_restaurant ON users(restaurant_id);
```

3. Нажмите **Выполнить**
4. Проверьте, что таблица `users` появилась в списке таблиц слева

---

## Шаг 3: Проверка работы

1. Откройте ваш сайт: `https://restor-one.com/registr_login/Registr_login_profile_mainPage.html`
2. Попробуйте зарегистрироваться как владелец бизнеса
3. Попробуйте войти с созданной учетной записью
4. Проверьте, что в таблице `users` появилась запись:
   - В phpMyAdmin: откройте таблицу `users` → вкладка **Обзор** (Browse)

---

## Что изменилось?

### До (старая система):

- Email и пароли хранились в **localStorage браузера**
- Данные терялись при очистке браузера
- Не было защиты паролей
- Не было связи с рестораном в БД

### После (новая система):

- Email и пароли хранятся в **базе данных**
- Пароли хешируются (password_hash в PHP)
- При регистрации владельца бизнеса автоматически создается ресторан
- Связь пользователя с рестораном через `restaurant_id`

---

## Файлы, которые были изменены:

1. **api/auth.php** - новый файл API для регистрации и входа
2. **api/create_users_table.sql** - SQL для создания таблицы users
3. **api/fix_database.sql** - SQL для исправления AUTO_INCREMENT
4. **registr_login/script.js** - обновлены функции handleLogin, handleBusinessRegister, handleUserRegister

---

## Важно!

- Старые пользователи из localStorage **не переносятся** автоматически
- Нужно заново зарегистрироваться
- После выполнения SQL можно удалить файлы:
  - `api/create_users_table.sql`
  - `api/fix_database.sql`
  (или оставить для истории)

---

## Если возникли проблемы:

1. **Ошибка "Duplicate entry '0'"** при импорте меню:
   - Убедитесь, что выполнили SQL из `api/fix_database.sql`

2. **Ошибка "Table 'users' doesn't exist"**:
   - Убедитесь, что выполнили SQL из `api/create_users_table.sql`

3. **"Неверный email или пароль"** при попытке войти:
   - Попробуйте заново зарегистрироваться
   - Проверьте в phpMyAdmin, что запись в таблице `users` создана

4. **Ошибка при регистрации владельца бизнеса**:
   - Проверьте, что таблица `restaurants` существует
   - Убедитесь, что внешний ключ `fk_users_restaurant` создан корректно
