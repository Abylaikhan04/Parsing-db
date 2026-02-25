# Профильные страницы Restor-1

## Обзор

Система профилей для платформы Restor-1, включающая отдельные страницы для обычных пользователей и бизнес-аккаунтов (владельцев ресторанов).

---

## 📁 Структура файлов

### Frontend
- **`/registr_login/user_profile.html`** - Профиль обычного пользователя
- **`/registr_login/business_profile.html`** - Профиль владельца ресторана

### Backend API
- **`/api/user_profile.php`** - API для управления профилем пользователя
- **`/api/business_profile.php`** - API для управления профилем ресторана
- **`/api/manage_dish.php`** - API для управления блюдами (уже существующий)

---

## 👤 Профиль пользователя (`user_profile.html`)

### Функционал

#### 1. **Личная информация**
- Аватар с первой буквой имени
- Отображение: имя, email, телефон
- Бейдж типа пользователя

#### 2. **Статистика**
- Количество избранных ресторанов
- Количество отзывов (в разработке)

#### 3. **Вкладки**

**⭐ Избранное**
- Список избранных ресторанов в виде карточек
- Клик по карточке → переход на страницу ресторана на карте
- Пустое состояние с кнопкой перехода на карту

**💬 Мои отзывы**
- Пока показывает пустое состояние
- Готово для будущей интеграции с системой отзывов

**⚙️ Настройки**
- Редактирование имени, телефона
- Смена пароля (опционально)
- Email нельзя изменить (только чтение)

#### 4. **Навигация**
- 🏠 На главную → `/`
- 🗺️ Карта ресторанов → `/index.php`
- Кнопка выхода с подтверждением

### API Endpoints

#### GET профиля
```javascript
POST /api/user_profile.php
Body: { user_id: 123 }

Response: {
  success: true,
  user: {
    id: 123,
    email: "user@example.com",
    name: "Иван Иванов",
    phone: "+77001234567",
    type: "regular",
    favorites_count: 5,
    reviews_count: 0,
    created_at: "2024-01-15 10:30:00"
  }
}
```

#### UPDATE профиля
```javascript
POST /api/user_profile.php
Body: {
  update: true,
  user_id: 123,
  name: "Новое имя",
  phone: "+77009999999",
  password: "новый_пароль" // опционально
}

Response: {
  success: true,
  message: "Профиль успешно обновлён",
  user: { ... обновлённые данные ... }
}
```

---

## 🏢 Профиль бизнеса (`business_profile.html`)

### Функционал

#### 1. **Статистика** (4 карточки)
- 📋 Количество блюд в меню
- ⭐ Средний рейтинг
- 💰 Средний чек
- ❤️ Добавлений в избранное

#### 2. **Информация о ресторане** (Sidebar)
- Логотип ресторана
- Название
- Владелец
- Адрес
- Телефон
- БИН
- Типы кухни

#### 3. **Быстрые действия**
- 📋 Управление меню
- 📤 Загрузить меню (GPT) → переход на `/api/menu_import_form.php`
- ⚙️ Настройки ресторана
- 👁️ Просмотр на карте (открывается в новой вкладке)

#### 4. **Вкладки**

**📋 Меню**
- Сетка карточек блюд с информацией:
  - Категория
  - Название
  - Цена
  - Описание
  - Время приготовления
- Кнопки управления на каждой карточке:
  - ✏️ Редактировать
  - 🗑️ Удалить
- Кнопка "+ Добавить блюдо" (в разработке)
- Пустое состояние с кнопкой загрузки меню

**📊 Аналитика**
- Пока пустое состояние
- Планируется: статистика посещений, заказов, отзывов

**⚙️ Настройки**
- Редактирование:
  - Название ресторана
  - ФИО владельца
  - Адрес
  - Телефон
  - Типы кухни
  - Средний чек (вручную)

### API Endpoints

#### GET данных ресторана
```javascript
POST /api/business_profile.php
Body: { user_id: 456 }

Response: {
  success: true,
  restaurant: {
    id: 10,
    name: "Тенгри",
    owner_name: "Айдар Смагулов",
    address: "ул. Абая, 55",
    phone: "+77012345678",
    bin: "123456789012",
    type: "Restaurant",
    cuisines: "Казахская, Европейская",
    rating: 4.5,
    avg_price_auto: 3500,
    avg_price_manual: 4000,
    latitude: 43.2220,
    longitude: 76.8512,
    dishes_count: 25,
    favorites_count: 15,
    created_at: "2024-01-10 09:00:00"
  },
  user: {
    name: "Айдар Смагулов",
    email: "aidar@tengri.kz",
    phone: "+77012345678"
  }
}
```

#### UPDATE данных ресторана
```javascript
POST /api/business_profile.php
Body: {
  update: true,
  user_id: 456,
  restaurant_id: 10,
  name: "Новое название",
  owner_name: "Новый владелец",
  address: "Новый адрес",
  phone: "+77099999999",
  cuisines: "Казахская, Европейская, Азиатская",
  avg_price_manual: 5000
}

Response: {
  success: true,
  message: "Данные ресторана обновлены"
}
```

#### DELETE блюда
```javascript
POST /api/manage_dish.php?action=delete
Body: {
  dish_id: 123,
  restaurant_id: 10
}

Response: {
  success: true,
  message: "Блюдо удалено из меню"
}
```

---

## 🔐 Авторизация

### localStorage ключ: `restor1_currentUser`

Структура данных:
```javascript
{
  userId: 123,
  email: "user@example.com",
  name: "Имя Пользователя",
  phone: "+77001234567",
  type: "regular" | "business",
  restaurant_id: 10 // только для business
}
```

### Проверки доступа

**User Profile:**
```javascript
if (!currentUser.userId) {
  // Перенаправление на страницу авторизации
  window.location.href = '/registr_login/Registr_login_profile_mainPage.html';
}
```

**Business Profile:**
```javascript
if (!currentUser.userId || currentUser.type !== 'business') {
  alert('Доступ только для бизнес-аккаунтов');
  window.location.href = '/registr_login/Registr_login_profile_mainPage.html';
}
```

---

## 🎨 Дизайн

### User Profile
- **Цветовая схема**: Фиолетовый градиент (#667eea → #764ba2)
- **Макет**: 2-колоночная сетка (sidebar + основной контент)
- **Адаптивность**: На мобильных устройствах → 1 колонка

### Business Profile
- **Цветовая схема**: Розовый градиент (#f093fb → #f5576c)
- **Макет**: Статистика сверху + 2-колоночная сетка
- **Карточки**: Hover-эффекты, тени, плавные анимации

### Общие элементы
- **Шрифт**: -apple-system, BlinkMacSystemFont, 'Segoe UI'
- **Радиус скругления**: 8-16px
- **Тени**: 0 4px 20px rgba(0,0,0,0.1)
- **Transitions**: 0.3s cubic-bezier

---

## 🔄 Навигация между страницами

### Главная страница → Профили

**В `Registr_login_profile_mainPage.html`:**

```html
<!-- Для бизнеса -->
<div id="businessButtons">
  <button onclick="window.location.href='business_profile.html'">
    Бизнес-кабинет
  </button>
</div>

<!-- Для пользователей -->
<div id="userButtons">
  <button onclick="window.location.href='user_profile.html'">
    👤 Профиль
  </button>
</div>
```

### Из профилей → Другие страницы

```html
<a href="/" class="btn">🏠 На главную</a>
<a href="/index.php" class="btn">🗺️ Карта ресторанов</a>
```

---

## 📱 Адаптивность

### Точки перелома (breakpoints)

```css
/* Планшеты и маленькие ноутбуки */
@media (max-width: 1024px) {
  .content-grid { grid-template-columns: 1fr; }
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
}

/* Мобильные устройства */
@media (max-width: 640px) {
  .stats-grid { grid-template-columns: 1fr; }
  .menu-grid { grid-template-columns: 1fr; }
  .header { flex-direction: column; }
}
```

---

## 🚀 Будущие улучшения

### User Profile
- [ ] Система отзывов с рейтингом
- [ ] История заказов
- [ ] Бонусная программа
- [ ] Загрузка аватара пользователя
- [ ] Уведомления о скидках

### Business Profile
- [ ] Аналитика:
  - Графики посещаемости
  - Популярные блюда
  - Статистика по времени суток
- [ ] Форма добавления блюда вручную
- [ ] Форма редактирования блюда (модальное окно)
- [ ] Загрузка фотографий блюд
- [ ] Управление акциями и скидками
- [ ] Онлайн-меню с QR-кодом
- [ ] Интеграция с системой доставки

---

## 🛠️ Техническая информация

### Требования
- **PHP**: 8.0+
- **Database**: MariaDB/MySQL
- **Browser support**: Современные браузеры (Chrome, Firefox, Safari, Edge)

### Таблицы БД
- `users` - пользователи и владельцы
- `restaurants` - информация о ресторанах
- `dishes` - все блюда в системе
- `restaurant_dishes` - связь ресторанов и блюд
- `user_favorites` - избранные рестораны пользователей

### Безопасность
- Проверка прав доступа на backend
- Prepared statements (защита от SQL injection)
- Password hashing (PASSWORD_DEFAULT)
- Валидация входных данных
- CORS настройки

---

## 📞 Контакты и поддержка

При возникновении проблем:
1. Проверьте консоль браузера (F12)
2. Проверьте error_log PHP
3. Убедитесь, что API endpoints доступны
4. Проверьте данные в localStorage

---

## 📄 Changelog

### v1.0.0 (2024-01-15)
- ✅ Создана страница профиля пользователя
- ✅ Создана страница профиля бизнеса
- ✅ API для получения и обновления данных пользователя
- ✅ API для получения и обновления данных ресторана
- ✅ Интеграция с manage_dish.php для удаления блюд
- ✅ Навигация между страницами
- ✅ Адаптивный дизайн
- ✅ Загрузка избранных ресторанов
- ✅ Отображение меню ресторана

---

**Примечание**: Все пустые состояния (Reviews, Analytics, Add Dish) подготовлены для будущей разработки и содержат placeholder-сообщения.
