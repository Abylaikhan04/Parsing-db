# 🚀 Быстрые команды для проверки геокодирования

## 🌐 Тестирование через браузер

### 1. Тестовая страница (ГЛАВНЫЙ ТЕСТ)
```
http://restor-one.com/geocode_test.html
```

### 2. Прямой API запрос
```
http://restor-one.com/api/geocode.php?address=проспект Абая, 143
```

### 3. Другие тестовые адреса
```
http://restor-one.com/api/geocode.php?address=улица Фурманова, 100
http://restor-one.com/api/geocode.php?address=микрорайон Самал-2, 111
http://restor-one.com/api/geocode.php?address=улица Навои, 208
```

---

## 💻 cURL команды (PowerShell)

### GET запрос
```powershell
curl "http://restor-one.com/api/geocode.php?address=проспект%20Абая,%20143"
```

### POST запрос
```powershell
$body = @{address="проспект Абая, 143"} | ConvertTo-Json
curl -Method POST -Uri "http://restor-one.com/api/geocode.php" -ContentType "application/json" -Body $body
```

---

## 🔍 JavaScript консоль (F12 в браузере)

### Откройте geocode_test.html, затем консоль (F12) и выполните:

```javascript
// Тест 1: Простое получение координат
const result = await GeocodeModule.geocodeAddress('проспект Абая, 143');
console.log(result);

// Тест 2: Проверка доступности API
const isAvailable = await GeocodeModule.checkApiAvailability();
console.log('API доступен:', isAvailable);

// Тест 3: Пакетное геокодирование
const results = await GeocodeModule.batchGeocode([
  'проспект Абая, 143',
  'улица Фурманова, 100',
  'микрорайон Самал-2, 111'
], 1000);
console.table(results);
```

---

## 📊 Проверка результата

### ✅ Правильный ответ выглядит так:
```json
{
  "success": true,
  "lat": 43.238949,
  "lng": 76.889709,
  "formatted_address": "проспект Абая 143, Алматы 050000, Казахстан",
  "place_id": "ChIJ..."
}
```

### ❌ Ошибка выглядит так:
```json
{
  "success": false,
  "error": "Адрес не найден. Проверьте правильность написания."
}
```

---

## 📁 Проверка файлов

```powershell
# Проверить что файлы созданы
Test-Path "C:\Users\777\OneDrive\Desktop\project\httpdocs\api\geocode.php"
Test-Path "C:\Users\777\OneDrive\Desktop\project\httpdocs\js\geocode.js"
Test-Path "C:\Users\777\OneDrive\Desktop\project\httpdocs\geocode_test.html"

# Просмотреть содержимое
Get-Content "C:\Users\777\OneDrive\Desktop\project\httpdocs\api\geocode.php" | Select-Object -First 20
```

---

## 🧪 Тестовые адреса Алматы

| Адрес | Ожидаемые координаты (примерно) |
|-------|----------------------------------|
| проспект Абая, 143 | 43.238949, 76.889709 |
| улица Фурманова, 100 | 43.2564, 76.9286 |
| микрорайон Самал-2, 111 | 43.2364, 76.9619 |
| улица Навои, 208 | 43.2531, 76.9461 |
| проспект Достык, 162 | 43.2277, 76.9433 |

---

## ✅ Контрольный список

- [ ] Открыл `http://restor-one.com/geocode_test.html`
- [ ] Тест 1 работает (прямой API запрос)
- [ ] Тест 2 работает (автозаполнение)
- [ ] API возвращает координаты
- [ ] Координаты выглядят правильно (Алматы: 43.xx, 76.xx)
- [ ] Ошибки обрабатываются корректно
- [ ] JavaScript консоль работает без ошибок

---

## 🎯 Быстрая интеграция в форму

```html
<script src="/js/geocode.js"></script>

<input type="text" id="address" placeholder="Адрес">
<input type="text" id="lat" disabled>
<input type="text" id="lng" disabled>

<script>
  GeocodeModule.setupAutofill({
    addressInputId: 'address',
    latInputId: 'lat',
    lngInputId: 'lng'
  });
</script>
```

---

## 📖 Полная документация

- **GEOCODE_MODULE.md** — полная документация (5000+ строк)
- **GEOCODE_QUICKSTART.md** — быстрый старт
- **GEOCODE_INSTALLATION_REPORT.md** — отчёт об установке

---

🎉 **Всё готово! Начните с тестовой страницы: http://restor-one.com/geocode_test.html**
