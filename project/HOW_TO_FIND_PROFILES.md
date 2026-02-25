# 🚀 Где найти профильные страницы?

## Способ 1: Через карту ресторанов (главная страница)

1. Откройте **`http://localhost/index.php`** (карта ресторанов)
2. В шапке сайта справа от статистики появятся кнопки:
   - **"Войти"** (синяя кнопка) - если вы не авторизованы
   - **"👤 [Ваше имя]"** (фиолетовая кнопка) - если вы уже вошли

### Если вы НЕ авторизованы:
- Нажмите **"Войти"** → откроется страница авторизации
- Войдите или зарегистрируйтесь
- После входа вернитесь на карту

### Если вы УЖЕ авторизованы:
- Нажмите на кнопку **"👤 [Ваше имя]"**
- Вы автоматически попадёте:
  - **Обычный пользователь** → `/registr_login/user_profile.html`
  - **Бизнес-аккаунт** → `/registr_login/business_profile.html`

---

## Способ 2: Прямые ссылки

### Профиль обычного пользователя:
```
http://localhost/registr_login/user_profile.html
```

### Профиль бизнеса (владелец ресторана):
```
http://localhost/registr_login/business_profile.html
```

⚠️ **Важно:** Если вы не авторизованы, страница перенаправит вас на страницу входа.

---

## Способ 3: Через главную страницу платформы

1. Откройте **`http://localhost/registr_login/Registr_login_profile_mainPage.html`**
2. Нажмите **"Вход"** в шапке
3. Введите данные
4. После входа нажмите:
   - **"Бизнес-кабинет"** (для владельцев ресторанов)
   - **"👤 Профиль"** (для обычных пользователей)

---

## 📍 Расположение файлов в проекте

```
Project/
└── httpdocs/
    ├── index.php                    ← Карта (главная страница с кнопкой профиля)
    ├── script.js                    ← JavaScript с функцией goToProfile()
    ├── styles.css                   ← Стили для кнопок профиля
    │
    ├── registr_login/
    │   ├── Registr_login_profile_mainPage.html  ← Страница авторизации
    │   ├── user_profile.html        ← ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ
    │   └── business_profile.html    ← ПРОФИЛЬ БИЗНЕСА
    │
    └── api/
        ├── user_profile.php         ← API для пользователя
        ├── business_profile.php     ← API для бизнеса
        └── manage_dish.php          ← API для управления блюдами
```

---

## 🎯 Как выглядит кнопка?

### На карте (index.php):

**Не авторизован:**
```
[Статистика] | 🔐 Войти | [RU EN KZ]
```

**Авторизован:**
```
[Статистика] | 👤 Иван Иванов | [RU EN KZ]
```

---

## 🔍 Как проверить, что всё работает?

### 1. Откройте консоль браузера (F12)
### 2. Введите команду:
```javascript
localStorage.getItem('restor1_currentUser')
```

**Результат:**
- `null` → вы не авторизованы
- `{"userId":1,"email":"user@test.com",...}` → вы авторизованы

### 3. Проверьте кнопку:
```javascript
document.getElementById('profileBtn')
document.getElementById('loginBtn')
```

Одна из кнопок должна быть видна (`display: flex`), другая скрыта (`display: none`).

---

## 🛠️ Что было добавлено?

### В `index.php` (главная карта):
```html
<div class="header-actions">
    <button class="profile-btn" onclick="goToProfile()">
        <svg>...</svg>
        <span id="profileUserName"></span>
    </button>
    <button class="login-btn" onclick="...">Войти</button>
</div>
```

### В `script.js`:
```javascript
function checkAuthAndShowProfile() {
    // Проверяет localStorage и показывает нужную кнопку
}

function goToProfile() {
    // Перенаправляет на user_profile.html или business_profile.html
}
```

### В `styles.css`:
```css
.profile-btn { /* Фиолетовая кнопка с градиентом */ }
.login-btn { /* Синяя кнопка с анимацией */ }
```

---

## ✅ Готово!

Теперь на **КАЖДОЙ СТРАНИЦЕ** карты (`index.php`) есть кнопка для входа в профиль!

**Нажмите на неё** → автоматически попадёте на нужную страницу профиля 🎉
