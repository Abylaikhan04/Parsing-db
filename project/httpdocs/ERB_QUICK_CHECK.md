# 🔍 ERB - Быстрая проверка работы

## ⚡ Быстрый старт (3 минуты)

### 1. Настроить БД (1 минута)
```bash
# Откройте файл
nano /httpdocs/api/db.php

# Заполните строки 9-12:
$host = 'localhost';
$dbname = 'your_database_name';  # ← Ваша БД
$username = 'your_username';      # ← Ваш логин
$password = 'your_password';      # ← Ваш пароль
```

### 2. Проверить API (1 минута)
```bash
# Тест 1: Кухни
curl https://restor-one.com/api/get_cuisines.php
# Ожидаем: {"success":true,"cuisines":[...],"count":...}

# Тест 2: Блюда (замените "Итальянская" на реальную категорию)
curl "https://restor-one.com/api/get_dishes.php?category=Итальянская"
# Ожидаем: {"success":true,"dishes":[...],"count":...}

# Тест 3: Рестораны (замените 1 на реальный dish_id)
curl "https://restor-one.com/api/get_dish_restaurants.php?dish_id=1"
# Ожидаем: {"success":true,"restaurants":[...],"count":...}
```

### 3. Проверить Frontend (1 минута)
1. Открыть: https://restor-one.com/registr_login/Registr_login_profile_mainPage.html
2. Нажать "ERB" в меню
3. F12 → Console → Искать: `✅ Загружено кухонь:`
4. Кликнуть на кухню → должны появиться блюда
5. Кликнуть на блюдо → должны появиться рестораны

---

## 📋 Быстрый чек-лист

| Что проверить | Как проверить | Ожидается |
|--------------|--------------|-----------|
| **API: Кухни** | `curl /api/get_cuisines.php` | `{"success":true}` |
| **API: Блюда** | `curl /api/get_dishes.php?category=...` | `{"success":true}` |
| **API: Рестораны** | `curl /api/get_dish_restaurants.php?dish_id=1` | `{"success":true}` |
| **Цвет кнопок** | Открыть страницу | Синий `#3865f7` |
| **Кухни загрузились** | Console (F12) | `✅ Загружено кухонь: N` |
| **Блюда загрузились** | Кликнуть кухню | Карточки блюд с фото |
| **Цены загрузились** | Кликнуть блюдо | Карточки ресторанов |
| **Мобильная версия** | Resize < 768px | 1 колонка |
| **Placeholder** | Блюдо без фото | `/images/placeholder_dish.jpg` |

---

## 🐛 Быстрые исправления

### Ошибка: "Failed to fetch"
```bash
# Проверьте что API файлы доступны
ls -la /httpdocs/api/
# Должны быть: db.php, get_cuisines.php, get_dishes.php, get_dish_restaurants.php
```

### Ошибка: "Кухни не найдены"
```sql
-- Проверьте данные в БД
SELECT DISTINCT category FROM dishes WHERE category IS NOT NULL;
-- Должно вернуть список категорий
```

### Ошибка: "Блюда не найдены"
```sql
-- Проверьте блюда по категории
SELECT * FROM dishes WHERE category = 'Итальянская';
-- Должно вернуть список блюд
```

### Ошибка: "Рестораны не найдены"
```sql
-- Проверьте связи в restaurant_dishes
SELECT 
    rd.*, 
    d.name as dish_name, 
    r.name as restaurant_name
FROM restaurant_dishes rd
JOIN dishes d ON rd.dish_id = d.id
JOIN restaurants r ON rd.restaurant_id = r.id
WHERE rd.dish_id = 1;
```

---

## 🎨 Проверка цветовой схемы

### До (зелёная):
- ❌ `#00ff66` (яркий зелёный)
- ❌ `#00cc52` (тёмный зелёный)
- ❌ `#e8f5e9` (светло-зелёный фон)

### После (синяя):
- ✅ `#3865f7` (основной синий)
- ✅ `#2f50d4` (тёмный синий при hover)
- ✅ `#e0ebff` (светло-синий фон)

### Где проверить:
```css
/* Откройте styles.css и найдите: */
:root {
    --primary: #3865f7;           /* ← Должно быть синим */
    --primary-hover: #2f50d4;     /* ← Должно быть синим */
    --primary-soft: #e0ebff;      /* ← Должно быть синим */
}
```

---

## 📁 Структура созданных файлов

```
httpdocs/
├── api/
│   ├── db.php                          # ← НОВЫЙ (настроить!)
│   ├── get_cuisines.php                # ← НОВЫЙ
│   ├── get_dishes.php                  # ← НОВЫЙ
│   └── get_dish_restaurants.php        # ← НОВЫЙ
├── assets/
│   └── js/
│       └── erb.js                      # ← НОВЫЙ
└── registr_login/
    ├── styles.css                      # ← ОБНОВЛЁН (+ ERB стили)
    └── Registr_login_profile_mainPage.html  # ← ОБНОВЛЁН (+ ERB секция)
```

---

## 🔬 Отладка в консоли

```javascript
// Откройте Console (F12) и выполните:

// 1. Проверить состояние ERB
window.ERB.state
// → {currentCuisine: "Итальянская", currentDish: {...}}

// 2. Вручную загрузить кухни
await window.ERB.loadCuisines()
// → Должны появиться карточки

// 3. Вручную загрузить блюда
await window.ERB.loadDishes('Итальянская')
// → Должны появиться блюда

// 4. Проверить API endpoints
window.ERB.API
// → {cuisines: "/api/get_cuisines.php", ...}
```

---

## 📊 Ожидаемые результаты

### Успешная загрузка:
```
Console:
🍽️ Инициализация ERB...
✅ ERB инициализирован
📥 Загрузка кухонь...
✅ Загружено кухонь: 5
👉 Выбрана кухня: Итальянская
📥 Загрузка блюд для кухни: Итальянская
✅ Загружено блюд: 12
👉 Выбрано блюдо: Пицца Маргарита (ID: 5)
📥 Загрузка ресторанов для блюда ID: 5
✅ Загружено ресторанов: 8
```

### Если что-то пошло не так:
```
Console:
❌ Ошибка загрузки кухонь: Failed to fetch
⚠️ Пустое состояние: cuisines - Категории кухонь не найдены
```

→ Проверьте `db.php` и доступность API

---

## 🎯 Контрольные точки

| # | Задача | Статус | Время |
|---|--------|--------|-------|
| 1 | Настроить db.php | ⏳ | 1 мин |
| 2 | Проверить API кухни | ⏳ | 30 сек |
| 3 | Проверить API блюда | ⏳ | 30 сек |
| 4 | Проверить API рестораны | ⏳ | 30 сек |
| 5 | Открыть страницу ERB | ⏳ | 10 сек |
| 6 | Проверить загрузку кухонь | ⏳ | 10 сек |
| 7 | Кликнуть на кухню | ⏳ | 10 сек |
| 8 | Кликнуть на блюдо | ⏳ | 10 сек |
| 9 | Проверить мобильную версию | ⏳ | 30 сек |
| 10 | Проверить цвет кнопок | ⏳ | 10 сек |

**Итого**: ~4 минуты

---

## 💡 Полезные команды

```bash
# Проверить размер файлов
ls -lh /httpdocs/assets/js/erb.js
ls -lh /httpdocs/api/*.php

# Проверить права доступа
chmod 644 /httpdocs/api/*.php
chmod 755 /httpdocs/assets/js/

# Просмотреть логи PHP
tail -f /logs/error_log

# Проверить что БД доступна
mysql -u username -p -e "SHOW TABLES;"
```

---

## ✅ Готово!

Если все чек-боксы выполнены → **ERB работает!** 🎉

Если есть проблемы → смотрите полную документацию в `ERB_IMPLEMENTATION_GUIDE.md`
