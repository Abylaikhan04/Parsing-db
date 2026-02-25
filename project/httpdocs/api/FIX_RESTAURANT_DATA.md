# Инструкция: Исправление отображения данных ресторана

## Проблема
На странице показывались `undefined` вместо данных владельца, типа заведения, БИН и адреса.

## Причина
В таблице `restaurants` отсутствовали поля: `bin`, `cuisines`, `owner_name`.

## Решение

### 1. Выполните SQL в phpMyAdmin:

Откройте файл `api/update_restaurants_table.sql` и выполните его содержимое:

```sql
-- Добавить поле bin (БИН заведения)
ALTER TABLE `restaurants` 
ADD COLUMN `bin` VARCHAR(12) DEFAULT NULL AFTER `phone`;

-- Добавить поле cuisines (кухни)
ALTER TABLE `restaurants` 
ADD COLUMN `cuisines` TEXT DEFAULT NULL AFTER `type`;

-- Добавить поле owner_name (владелец)
ALTER TABLE `restaurants` 
ADD COLUMN `owner_name` VARCHAR(255) DEFAULT NULL AFTER `name`;

-- Добавить индексы для поиска
CREATE INDEX `idx_restaurants_bin` ON `restaurants`(`bin`);
CREATE INDEX `idx_restaurants_type` ON `restaurants`(`type`);
```

### 2. Очистите localStorage и перерегистрируйтесь:

В консоли браузера (F12):
```javascript
localStorage.clear();
location.reload();
```

### 3. Зарегистрируйтесь заново через форму

Теперь при регистрации сохраняются все поля:
- БИН заведения
- Кухни (массив)
- Владелец/доверенное лицо
- Тип заведения
- Адрес
- Телефон

### 4. Войдите в систему

После входа все данные будут отображаться корректно.

## Что изменено:

### В базе данных:
- Добавлены поля `bin`, `cuisines`, `owner_name` в таблицу `restaurants`

### В API (`api/auth.php`):
- Регистрация сохраняет все поля ресторана
- Логин возвращает полные данные ресторана с преобразованием cuisines в массив

### В JavaScript (`registr_login/script.js`):
- Регистрация отправляет `bin` и `cuisines`
- Отображение работает с полной структурой данных из API
- Обработка массива кухонь для отображения

## Структура данных после входа:

```javascript
currentUser = {
  id: 1,
  email: "owner@example.com",
  name: "Иван Иванов",
  phone: "87001234567",
  type: "business",
  restaurant_id: 48,
  restaurantId: 48,  // для совместимости
  restaurant: {
    id: 48,
    name: "Ресторан ABC",
    owner_name: "Иван Иванов",
    address: "Алматы, ул. Абая 1",
    phone: "87001234567",
    bin: "123456789012",
    type: "restaurant",
    cuisines: ["Казахская", "Европейская"],  // массив
    rating: 0,
    created_at: "2025-11-25 12:00:00",
    updated_at: "2025-11-25 12:00:00"
  }
}
```

## Проверка

После входа на странице "Моё заведение" должны отображаться:
- ✅ Название ресторана
- ✅ Владелец (ФИО)
- ✅ Тип заведения
- ✅ Кухни (через запятую)
- ✅ Адрес
- ✅ Телефон
- ✅ Email
- ✅ БИН
- ✅ Рейтинг
