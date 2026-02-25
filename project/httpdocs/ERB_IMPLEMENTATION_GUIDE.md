# 🍽️ ERB (Единый Реестр Блюд) - Документация внедрения

## ✅ Что было сделано

### 1️⃣ Backend API (PHP + MySQL)

Созданы 4 файла в `/httpdocs/api/`:

#### `db.php` - Подключение к базе данных
```php
// Настройки подключения через PDO
// ⚠️ ВАЖНО: Заполните реальные данные вашей БД
$host = 'localhost';
$dbname = 'your_database_name';  // ← Заполните
$username = 'your_username';      // ← Заполните
$password = 'your_password';      // ← Заполните
```

#### `get_cuisines.php` - Получение категорий кухонь
- **URL**: `/api/get_cuisines.php`
- **Метод**: GET
- **Ответ**: JSON список категорий из `dishes.category`

```json
{
  "success": true,
  "cuisines": ["Итальянская", "Японская", "Русская"],
  "count": 3
}
```

#### `get_dishes.php` - Получение блюд по категории
- **URL**: `/api/get_dishes.php?category=Итальянская`
- **Метод**: GET
- **Параметры**: `category` (обязательный)
- **Ответ**: JSON список блюд

```json
{
  "success": true,
  "category": "Итальянская",
  "dishes": [
    {
      "id": 1,
      "name": "Пицца Маргарита",
      "description": "Классическая итальянская пицца",
      "category": "Итальянская",
      "image_url": "/images/pizza.jpg"
    }
  ],
  "count": 1
}
```

#### `get_dish_restaurants.php` - Получение ресторанов с ценами
- **URL**: `/api/get_dish_restaurants.php?dish_id=5`
- **Метод**: GET
- **Параметры**: `dish_id` (обязательный)
- **Ответ**: JSON список ресторанов с ценами

```json
{
  "success": true,
  "dish_id": 5,
  "dish_name": "Пицца Маргарита",
  "restaurants": [
    {
      "restaurant_id": 12,
      "restaurant_name": "Траттория Иль Патио",
      "price": 450.00,
      "address": "ул. Ленина, 10",
      "phone": "+7 (495) 123-45-67",
      "cuisine_types": "Итальянская, Средиземноморская"
    }
  ],
  "count": 1
}
```

---

### 2️⃣ Frontend Logic (`/httpdocs/assets/js/erb.js`)

Создан модульный JavaScript файл с:
- ✅ Загрузка кухонь через API
- ✅ Загрузка блюд по выбранной кухне
- ✅ Загрузка ресторанов с ценами по блюду
- ✅ Обработка кликов и состояний
- ✅ Плейсхолдеры для пустых данных
- ✅ Fallback для отсутствующих изображений
- ✅ Console логирование для отладки

**Структура модуля**:
```javascript
const ERB = {
    API: { /* endpoints */ },
    state: { /* текущее состояние */ },
    elements: { /* DOM элементы */ },
    init() { /* инициализация */ },
    loadCuisines() { /* загрузка кухонь */ },
    loadDishes(cuisine) { /* загрузка блюд */ },
    loadRestaurants(dishId) { /* загрузка ресторанов */ }
};
```

---

### 3️⃣ HTML Structure

Обновлена секция ERB в `Registr_login_profile_mainPage.html`:

```html
<section id="erb" class="section">
    <!-- Шаг 1: Выбор кухни -->
    <div class="erb-step">
        <h2>① Выберите кухню</h2>
        <div id="erb-cuisines-container"></div>
    </div>
    
    <!-- Шаг 2: Выбор блюда -->
    <div class="erb-step">
        <h2>② Выберите блюдо</h2>
        <div id="erb-dishes-container"></div>
    </div>
    
    <!-- Шаг 3: Просмотр цен -->
    <div class="erb-step">
        <h2>③ Где купить</h2>
        <div id="erb-restaurants-container"></div>
    </div>
</section>

<!-- Подключение скрипта -->
<script src="/assets/js/erb.js"></script>
```

---

### 4️⃣ CSS Styling

Добавлены стили в `styles.css`:
- ✅ Цветовая схема обновлена на синий `#3865f7`
- ✅ Удалены все зелёные цвета (`--yandex-green` теперь синий)
- ✅ Адаптивный дизайн для мобильных устройств
- ✅ Анимации hover для карточек
- ✅ Стили для пустых состояний

**Ключевые классы**:
- `.erb-cuisine-card` - карточки кухонь
- `.erb-dish-card` - карточки блюд с изображениями
- `.erb-restaurant-card` - карточки ресторанов с ценами
- `.erb-empty-state` - пустые состояния

---

## 🗄️ Требования к базе данных

### Таблица `dishes`
```sql
CREATE TABLE dishes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Таблица `restaurants`
```sql
CREATE TABLE restaurants (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500),
    phone VARCHAR(50),
    cuisine_types VARCHAR(255),
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Таблица `restaurant_dishes` (связь многие-ко-многим)
```sql
CREATE TABLE restaurant_dishes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    restaurant_id INT NOT NULL,
    dish_id INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(id),
    FOREIGN KEY (dish_id) REFERENCES dishes(id)
);
```

---

## 🔧 Настройка

### Шаг 1: Настроить подключение к БД
Откройте `/httpdocs/api/db.php` и заполните:
```php
$host = 'localhost';           // Хост БД
$dbname = 'restor_one_db';     // Название БД
$username = 'root';             // Логин
$password = 'your_password';    // Пароль
```

### Шаг 2: Создать placeholder изображение
Создайте файл `/httpdocs/images/placeholder_dish.jpg` (800x600px)
Или используйте заглушку: https://placehold.co/800x600/3865f7/white?text=Dish

### Шаг 3: Проверить права доступа
```bash
chmod 644 /httpdocs/api/*.php
chmod 755 /httpdocs/assets/js/erb.js
```

---

## ✅ Чек-лист проверки

### API проверка
```bash
# 1. Проверить кухни
curl https://restor-one.com/api/get_cuisines.php

# 2. Проверить блюда
curl "https://restor-one.com/api/get_dishes.php?category=Итальянская"

# 3. Проверить рестораны
curl "https://restor-one.com/api/get_dish_restaurants.php?dish_id=1"
```

### Frontend проверка
1. Открыть: `https://restor-one.com/registr_login/Registr_login_profile_mainPage.html`
2. Нажать на раздел "ERB" в меню
3. Открыть DevTools Console (F12)
4. Проверить лог: `🍽️ Инициализация ERB...`
5. Проверить отображение карточек кухонь
6. Кликнуть на кухню → должны загрузиться блюда
7. Кликнуть на блюдо → должны загрузиться рестораны с ценами

### CSS проверка
- ✅ Все кнопки синие `#3865f7`
- ✅ Hover эффекты работают
- ✅ На мобильном (< 768px) отображается 1 колонка
- ✅ Нет красных ошибок в консоли

---

## 🐛 Troubleshooting

### Проблема: API возвращает ошибку 500
**Решение**: Проверьте `db.php` - правильные ли данные подключения к БД

### Проблема: "Кухни не найдены"
**Решение**: Убедитесь что в таблице `dishes` есть записи с заполненным полем `category`

### Проблема: Изображения не показываются
**Решение**: 
1. Проверьте что `dishes.image_url` содержит правильные пути
2. Создайте файл `/images/placeholder_dish.jpg`

### Проблема: Рестораны не показываются
**Решение**: Проверьте что в таблице `restaurant_dishes` есть связи между ресторанами и блюдами

---

## 📊 Технические детали

### Размер файлов
- `erb.js` → ~8 KB
- Новые CSS стили → ~5 KB
- API файлы → ~12 KB (все вместе)

### Зависимости
- PHP 7.0+
- MySQL 5.7+ / MariaDB 10.2+
- PDO extension (обычно включён по умолчанию)

### Браузерная поддержка
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

---

## 🚀 Следующие шаги (опционально)

1. **Добавить фильтры** - по цене, рейтингу, расстоянию
2. **Интеграция с картой** - показывать рестораны на карте
3. **Избранное** - сохранять любимые блюда
4. **Сравнение цен** - графики и таблицы сравнения
5. **Push-уведомления** - об акциях и скидках

---

## 📞 Поддержка

Если возникли проблемы:
1. Проверьте консоль браузера (F12)
2. Проверьте логи PHP (`/logs/error_log`)
3. Проверьте данные в БД через phpMyAdmin

**Логи ERB модуля**:
```javascript
// В консоли браузера:
window.ERB.state  // текущее состояние
window.ERB.API    // endpoints
```

---

✨ **ERB готов к работе!** Загрузите данные в БД и наслаждайтесь работающим реестром блюд! 🍽️
