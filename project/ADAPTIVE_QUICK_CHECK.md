# 📱 Быстрая проверка адаптива

## 🔥 Главные изменения

### 1. Bottom Sheet (Главная страница)
**Мобильные (<768px):**
- Sidebar теперь **снизу** как панель
- Свайп **вверх** ⬆️ - открыть полностью
- Свайп **вниз** ⬇️ - закрыть (показать 80px)
- Клик по header - toggle
- Клик по карте - закрыть sidebar

**Код:** `httpdocs/script.js` - функция `initMobileBottomSheet()`

---

### 2. Touch-Friendly кнопки
**Все кнопки минимум 44x44px:**
```css
--touch-target-min: 44px;
```

---

### 3. iOS Zoom Fix
**Все input поля font-size: 16px:**
```css
input, textarea, select {
    font-size: 16px !important;
}
```

---

## ⚡ Быстрое тестирование

### Chrome DevTools
```
F12 -> Ctrl+Shift+M -> Выбрать iPhone SE
```

### ngrok (для реального телефона)
```bash
ngrok http 80
# Откройте URL на телефоне
```

---

## ✅ Что проверить (1 минута)

1. **Откройте на мобильном** (или DevTools iPhone SE)
2. **Sidebar внизу?** ✅
3. **Свайп вверх/вниз работает?** ✅
4. **Кнопки легко нажимаются?** ✅
5. **Поля не зумятся на iOS?** ✅
6. **Формы влезают на экран?** ✅

---

## 🎯 Breakpoints

| Устройство | Ширина | Sidebar |
|------------|--------|---------|
| Мобильные | < 768px | Bottom Sheet снизу |
| Планшеты | 768-1024px | Слева 340px |
| Desktop | > 1024px | Слева 400px |

---

## 📁 Измененные файлы

```
✅ httpdocs/styles.css (Bottom Sheet CSS)
✅ httpdocs/script.js (Touch events)
✅ httpdocs/registr_login/styles.css (Формы адаптивные)
```

---

**Готово! Сайт теперь полностью адаптивный.** 🚀
