# 📱 Bottom Sheet - Как это работает

## Визуальная схема

### Мобильный вид (<768px)

```
┌─────────────────────────────────────┐
│         HEADER (64px)               │
│  [Logo]  [Search]  [Profile]        │
└─────────────────────────────────────┘
┌─────────────────────────────────────┐
│                                     │
│                                     │
│           GOOGLE MAP                │
│         (Видна сверху)              │
│                                     │
│         [Toggle Button]             │
│                                     │
├─────────────────────────────────────┤ ← Collapsed (показано 80px)
│       ══════ (Drag Handle)          │
│  [Search] [Filters]                 │
├─────────────────────────────────────┤
│                                     │
│  ⬆️ СВАЙП ВВЕРХ - Открыть           │
│                                     │
│   [Ресторан 1]                      │
│   [Ресторан 2]                      │
│   [Ресторан 3]                      │
│         ...                         │
│                                     │
│  ⬇️ СВАЙП ВНИЗ - Закрыть            │
│                                     │
└─────────────────────────────────────┘
```

---

## Состояния Bottom Sheet

### 1️⃣ Collapsed (Свернут)
```css
transform: translateY(calc(100% - 80px));
```
**Что видно:**
- Drag handle (полоска сверху)
- Поиск и фильтры
- Карта почти на весь экран

**Как открыть:**
- Свайп вверх ⬆️
- Клик по header

---

### 2️⃣ Expanded (Развернут)
```css
transform: translateY(0);
```
**Что видно:**
- Весь список ресторанов
- Можно скроллить
- Карта видна сверху

**Как закрыть:**
- Свайп вниз ⬇️
- Клик по header
- Клик по карте

---

## Touch Events

### JavaScript логика:

```javascript
// 1. Начало касания (touchstart)
startY = e.touches[0].clientY;

// 2. Движение пальца (touchmove)
currentY = e.touches[0].clientY;
deltaY = currentY - startY;

// Обновляем position в реальном времени
sidebar.style.transform = `translateY(${deltaY}px)`;

// 3. Конец касания (touchend)
if (deltaY > 50) {
    // Свайп вниз - закрываем
    sidebar.classList.add('collapsed');
} else if (deltaY < -50) {
    // Свайп вверх - открываем
    sidebar.classList.remove('collapsed');
}
```

---

## Почему Bottom Sheet?

### ❌ Проблемы старого подхода:
- Sidebar закрывал карту полностью
- Приходилось переключаться между картой и списком
- Неудобно на маленьких экранах

### ✅ Преимущества Bottom Sheet:
- **Карта всегда видна** - можно видеть расположение
- **Нативные жесты** - свайп как в iOS/Android приложениях
- **Экономия места** - collapsed состояние показывает только нужное
- **Интуитивно** - пользователи привыкли к такому паттерну

---

## Популярные приложения с Bottom Sheet

- **Google Maps** - поиск мест
- **Uber** - выбор адреса
- **Spotify** - Now Playing
- **Instagram** - комментарии
- **YouTube** - описание видео

---

## CSS Ключевые моменты

```css
/* Фиксация внизу */
.sidebar {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
}

/* Высота с учетом header */
height: calc(100vh - var(--header-height) - 80px);

/* Скругление сверху */
border-radius: 16px 16px 0 0;

/* Тень сверху */
box-shadow: 0 -4px 20px rgba(15, 23, 42, 0.15);

/* Плавная анимация */
transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
```

---

## Drag Handle (визуальная подсказка)

```css
.sidebar::before {
    content: '';
    position: absolute;
    top: 12px;
    left: 50%;
    transform: translateX(-50%);
    width: 40px;
    height: 4px;
    background: rgba(148, 163, 184, 0.4);
    border-radius: 2px;
}
```

**Зачем нужен:**
- Показывает что панель можно двигать
- Стандартный UI паттерн iOS/Android
- Интуитивно понятен пользователям

---

## Desktop вид (>768px)

На desktop Bottom Sheet отключается:
```css
@media (min-width: 768px) {
    .sidebar {
        position: relative; /* не fixed */
        transform: none; /* не двигается */
        /* Обычный sidebar слева */
    }
}
```

---

## Резюме

**Bottom Sheet = Лучший UX для мобильных карт**

✅ Карта видна  
✅ Список доступен  
✅ Нативные жесты  
✅ Интуитивно  
✅ Экономит место  

**Реализовано в:** `httpdocs/script.js` (функция `initMobileBottomSheet()`)
