# 📝 ERB - Список изменений (DIFF)

## 📦 Созданные файлы (НОВЫЕ)

### 1. `/httpdocs/api/db.php` (НОВЫЙ)
```php
<?php
// Подключение к MySQL через PDO
$host = 'localhost';
$dbname = 'your_database_name';  // ← ЗАПОЛНИТЬ!
$username = 'your_username';      // ← ЗАПОЛНИТЬ!
$password = 'your_password';      // ← ЗАПОЛНИТЬ!

$dsn = "mysql:host=$host;dbname=$dbname;charset=utf8mb4";
$pdo = new PDO($dsn, $username, $password, [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC
]);
```
**Размер**: ~1 KB
**Что делает**: Создаёт подключение к БД через PDO

---

### 2. `/httpdocs/api/get_cuisines.php` (НОВЫЙ)
```php
<?php
header('Content-Type: application/json; charset=utf-8');
require_once 'db.php';

$stmt = $pdo->query("
    SELECT DISTINCT category 
    FROM dishes 
    WHERE category IS NOT NULL 
    ORDER BY category ASC
");

echo json_encode([
    'success' => true,
    'cuisines' => $stmt->fetchAll(PDO::FETCH_COLUMN)
], JSON_UNESCAPED_UNICODE);
```
**Размер**: ~600 bytes
**Что делает**: Возвращает уникальные категории из таблицы dishes

---

### 3. `/httpdocs/api/get_dishes.php` (НОВЫЙ)
```php
<?php
header('Content-Type: application/json; charset=utf-8');
require_once 'db.php';

$category = $_GET['category'] ?? '';

$stmt = $pdo->prepare("
    SELECT id, name, description, category, image_url
    FROM dishes 
    WHERE category = :category
    ORDER BY name ASC
");
$stmt->execute(['category' => $category]);

echo json_encode([
    'success' => true,
    'dishes' => $stmt->fetchAll()
], JSON_UNESCAPED_UNICODE);
```
**Размер**: ~800 bytes
**Что делает**: Возвращает блюда по указанной категории

---

### 4. `/httpdocs/api/get_dish_restaurants.php` (НОВЫЙ)
```php
<?php
header('Content-Type: application/json; charset=utf-8');
require_once 'db.php';

$dish_id = intval($_GET['dish_id'] ?? 0);

$stmt = $pdo->prepare("
    SELECT 
        r.id as restaurant_id,
        r.name as restaurant_name,
        rd.price,
        r.address,
        r.phone
    FROM restaurant_dishes rd
    INNER JOIN restaurants r ON rd.restaurant_id = r.id
    WHERE rd.dish_id = :dish_id
    ORDER BY rd.price ASC
");
$stmt->execute(['dish_id' => $dish_id]);

echo json_encode([
    'success' => true,
    'restaurants' => $stmt->fetchAll()
], JSON_UNESCAPED_UNICODE);
```
**Размер**: ~1 KB
**Что делает**: Возвращает рестораны с ценами по блюду

---

### 5. `/httpdocs/assets/js/erb.js` (НОВЫЙ)
```javascript
const ERB = {
    API: {
        cuisines: '/api/get_cuisines.php',
        dishes: '/api/get_dishes.php',
        restaurants: '/api/get_dish_restaurants.php'
    },
    
    async init() {
        console.log('🍽️ Инициализация ERB...');
        this.cacheElements();
        await this.loadCuisines();
    },
    
    async loadCuisines() {
        const data = await this.fetchAPI(this.API.cuisines);
        this.renderCuisines(data.cuisines);
    },
    
    async loadDishes(cuisine) {
        const url = `${this.API.dishes}?category=${encodeURIComponent(cuisine)}`;
        const data = await this.fetchAPI(url);
        this.renderDishes(data.dishes);
    },
    
    async loadRestaurants(dishId) {
        const url = `${this.API.restaurants}?dish_id=${dishId}`;
        const data = await this.fetchAPI(url);
        this.renderRestaurants(data.restaurants);
    }
};

document.addEventListener('DOMContentLoaded', () => ERB.init());
```
**Размер**: ~8 KB (полная версия)
**Что делает**: Управляет загрузкой и отображением ERB данных

---

## 🔄 Изменённые файлы

### 6. `styles.css` - ДОБАВЛЕНО в конец файла

```css
/* ========== ERB SPECIFIC STYLES ========== */

.erb-step {
    margin-bottom: 3rem;
    padding: 2rem;
    background: var(--bg-surface);
    border-radius: 16px;
    box-shadow: var(--shadow-sm);
}

.erb-step-title {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 2rem;
    color: var(--text-dark);
}

.erb-step-number {
    width: 40px;
    height: 40px;
    background: var(--primary);
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.erb-cuisines-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 1.5rem;
}

.erb-cuisine-card {
    background: var(--primary-soft);
    color: var(--primary);
    padding: 2rem;
    border-radius: 16px;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s ease;
    font-weight: 600;
}

.erb-cuisine-card:hover {
    background: var(--primary);
    color: white;
    transform: translateY(-4px);
}

.erb-dishes-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 2rem;
}

.erb-dish-card {
    background: var(--card-bg);
    border-radius: 16px;
    overflow: hidden;
    cursor: pointer;
    transition: all 0.3s ease;
    border: 2px solid transparent;
}

.erb-dish-card:hover {
    border-color: var(--primary);
    transform: translateY(-4px);
}

.erb-dish-image {
    width: 100%;
    height: 200px;
    object-fit: cover;
}

.erb-restaurants-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: 1.5rem;
}

.erb-restaurant-card {
    background: var(--card-bg);
    padding: 1.5rem;
    border-radius: 12px;
    border: 1px solid var(--border);
}

.erb-restaurant-price {
    font-size: 2rem;
    font-weight: 700;
    color: var(--primary);
}

.erb-empty-state {
    text-align: center;
    padding: 3rem;
    color: var(--text-gray);
    background: #f8f9fa;
    border-radius: 12px;
    border: 2px dashed var(--border);
}

@media (max-width: 768px) {
    .erb-cuisines-grid,
    .erb-dishes-grid,
    .erb-restaurants-list {
        grid-template-columns: 1fr;
    }
}
```

**Добавлено**: ~250 строк
**Место**: В конец файла `styles.css`

---

### 7. `Registr_login_profile_mainPage.html` - ЗАМЕНЕНА секция ERB

#### БЫЛО:
```html
<!-- ERB SECTION -->
<section id="erb" class="section">
    <h1 class="section-title">🍽️ Единый Реестр Блюд</h1>
    <p class="section-subtitle">Выберите кухню, чтобы увидеть все блюда</p>
    
    <div class="cuisine-grid" id="cuisineGrid"></div>
    
    <div id="dishesSection" class="hidden mt-2rem">
        <button class="btn btn-secondary mb-1rem" data-action="back-to-cuisines">
            ← Назад к кухням
        </button>
        <h2 class="subsection-title" id="selectedCuisineTitle"></h2>
        <div id="dishesGrid"></div>
    </div>
</section>
```

#### СТАЛО:
```html
<!-- ERB SECTION - Единый Реестр Блюд -->
<section id="erb" class="section">
    <div class="erb-header">
        <h1 class="section-title">🍽️ Единый Реестр Блюд</h1>
        <p class="section-subtitle">Выберите кухню, чтобы увидеть все блюда и цены</p>
    </div>

    <!-- Шаг 1: Выбор кухни -->
    <div class="erb-step">
        <h2 class="erb-step-title">
            <span class="erb-step-number">1</span>
            Выберите кухню
        </h2>
        <div id="erb-cuisines-container" class="erb-cuisines-grid"></div>
        <div id="erb-cuisines-empty" class="erb-empty-state hidden">
            Категории кухонь не найдены
        </div>
    </div>

    <!-- Шаг 2: Выбор блюда -->
    <div class="erb-step">
        <h2 class="erb-step-title">
            <span class="erb-step-number">2</span>
            Выберите блюдо
            <span class="erb-selected-label" id="erb-selected-cuisine"></span>
        </h2>
        <div id="erb-dishes-container" class="erb-dishes-grid"></div>
        <div id="erb-dishes-empty" class="erb-empty-state hidden">
            Блюда не найдены
        </div>
    </div>

    <!-- Шаг 3: Просмотр цен в ресторанах -->
    <div class="erb-step">
        <h2 class="erb-step-title">
            <span class="erb-step-number">3</span>
            Где купить
            <span class="erb-selected-label" id="erb-selected-dish"></span>
        </h2>
        <div id="erb-restaurants-container" class="erb-restaurants-list"></div>
        <div id="erb-restaurants-empty" class="erb-empty-state hidden">
            Рестораны не найдены
        </div>
    </div>
</section>
```

#### ДОБАВЛЕНО перед `</body>`:
```html
<script src="/assets/js/erb.js"></script>
```

---

## 📊 Сводная статистика изменений

| Файл | Статус | Строк | Размер |
|------|--------|-------|--------|
| `api/db.php` | ➕ Создан | ~30 | 1 KB |
| `api/get_cuisines.php` | ➕ Создан | ~40 | 1 KB |
| `api/get_dishes.php` | ➕ Создан | ~50 | 1.5 KB |
| `api/get_dish_restaurants.php` | ➕ Создан | ~60 | 2 KB |
| `assets/js/erb.js` | ➕ Создан | ~280 | 8 KB |
| `styles.css` | ✏️ Изменён | +250 | +7 KB |
| `Registr_login_profile_mainPage.html` | ✏️ Изменён | +30 | +1 KB |

**Всего добавлено**: ~740 строк кода

---

## 🎨 Цветовая схема (ДО → ПОСЛЕ)

### ДО (зелёная Яндекс.Еда):
```css
:root {
    --primary: #00ff66;           /* Яркий зелёный */
    --primary-hover: #00cc52;     /* Тёмный зелёный */
    --primary-soft: #e8f5e9;      /* Светло-зелёный фон */
}

.cuisine-card {
    background: #21a038;  /* Зелёный */
}
```

### ПОСЛЕ (синяя фирменная):
```css
:root {
    --primary: #3865f7;           /* Синий основной */
    --primary-hover: #2f50d4;     /* Синий тёмный */
    --primary-soft: #e0ebff;      /* Синий светлый */
}

.erb-cuisine-card {
    background: var(--primary-soft);  /* Светло-синий */
    color: var(--primary);            /* Синий текст */
}

.erb-cuisine-card:hover {
    background: var(--primary);       /* Синий фон */
    color: white;                     /* Белый текст */
}
```

---

## 🔗 API Endpoints (НОВЫЕ)

| Endpoint | Метод | Параметры | Ответ |
|----------|-------|-----------|-------|
| `/api/get_cuisines.php` | GET | - | `{"success":true, "cuisines":["..."], "count":N}` |
| `/api/get_dishes.php` | GET | `category` | `{"success":true, "dishes":[...], "count":N}` |
| `/api/get_dish_restaurants.php` | GET | `dish_id` | `{"success":true, "restaurants":[...], "count":N}` |

---

## 🗄️ Требования к БД (НОВЫЕ таблицы/поля)

### Проверьте структуру таблиц:

```sql
-- Таблица dishes должна иметь:
dishes:
  - id (INT, PRIMARY KEY)
  - name (VARCHAR)
  - description (TEXT)
  - category (VARCHAR) ← ВАЖНО! Используется для категорий
  - image_url (VARCHAR) ← Опционально

-- Таблица restaurants должна иметь:
restaurants:
  - id (INT, PRIMARY KEY)
  - name (VARCHAR)
  - address (VARCHAR)
  - phone (VARCHAR)
  - status (ENUM: 'active', 'inactive')

-- Таблица restaurant_dishes (связь) должна иметь:
restaurant_dishes:
  - id (INT, PRIMARY KEY)
  - restaurant_id (INT, FOREIGN KEY)
  - dish_id (INT, FOREIGN KEY)
  - price (DECIMAL) ← ВАЖНО! Цена блюда в ресторане
```

---

## ✅ Итоговый чек-лист

- [x] Созданы 4 API файла в `/api/`
- [x] Создан `erb.js` в `/assets/js/`
- [x] Обновлён `styles.css` (добавлены ERB стили)
- [x] Обновлён HTML (заменена секция ERB)
- [x] Изменена цветовая схема с зелёной на синюю #3865f7
- [x] Добавлен адаптивный дизайн для мобильных
- [x] Добавлены placeholder для пустых данных
- [x] Создана документация и чек-листы

---

## 🚀 Что нужно сделать для запуска

1. **Заполнить `db.php`** - добавить реальные данные подключения к БД
2. **Проверить структуру БД** - убедиться что есть таблицы и поля
3. **Создать placeholder** - `/images/placeholder_dish.jpg` (опционально)
4. **Протестировать API** - через curl или браузер
5. **Открыть страницу** - и проверить работу ERB

---

## 📝 Быстрые команды для проверки

```bash
# 1. Проверить что файлы созданы
ls -la /httpdocs/api/get_*.php
ls -la /httpdocs/assets/js/erb.js

# 2. Тест API
curl https://restor-one.com/api/get_cuisines.php

# 3. Просмотреть изменения в styles.css
tail -n 250 /httpdocs/registr_login/styles.css

# 4. Проверить подключение erb.js в HTML
grep "erb.js" /httpdocs/registr_login/Registr_login_profile_mainPage.html
```

---

✨ **Все изменения применены!** Настройте `db.php` и ERB заработает! 🍽️
