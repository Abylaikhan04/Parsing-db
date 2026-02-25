# 🗺️ Модуль геокодирования RESTOR-ONE

## 📋 Описание

Полнофункциональный модуль для автоматического получения географических координат (latitude, longitude) по адресу ресторана. Использует Google Geocoding API и обеспечивает автоматическое заполнение координат при регистрации ресторанов.

---

## 🎯 Возможности

✅ **API Endpoint** для геокодирования адресов  
✅ **JavaScript модуль** с async/await  
✅ **Автозаполнение** координат в HTML-формах  
✅ **Автоматическое геокодирование** при регистрации ресторана  
✅ **Обработка ошибок** и валидация  
✅ **Пакетное геокодирование** нескольких адресов  
✅ **Тестовая страница** для проверки работы  

---

## 📁 Структура файлов

```
httpdocs/
├── api/
│   ├── geocode.php           ← API endpoint для геокодирования
│   └── register_restaurant.php ← Обновлён для авто-геокодинга
├── js/
│   └── geocode.js            ← JavaScript модуль
└── geocode_test.html         ← Тестовая страница
```

---

## 🚀 Быстрый старт

### 1. Тестирование

Откройте в браузере:
```
http://restor-one.com/geocode_test.html
```

**Тест 1:** Введите адрес и нажмите "Получить координаты"  
**Тест 2:** Введите адрес и нажмите Tab — координаты заполнятся автоматически

### 2. Примеры адресов для теста

- `проспект Абая, 143`
- `улица Фурманова, 100`
- `микрорайон Самал-2, 111`
- `улица Навои, 208`

---

## 🔧 API Endpoint

### **GET /api/geocode.php**

Получить координаты по адресу.

#### Параметры запроса:

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| `address` | string | ✅ Да | Адрес для геокодирования |

#### Пример GET запроса:

```bash
curl "http://restor-one.com/api/geocode.php?address=проспект%20Абая,%20143"
```

#### Пример POST запроса:

```bash
curl -X POST http://restor-one.com/api/geocode.php \
  -H "Content-Type: application/json" \
  -d '{"address":"проспект Абая, 143"}'
```

#### Успешный ответ (200 OK):

```json
{
  "success": true,
  "lat": 43.238949,
  "lng": 76.889709,
  "formatted_address": "проспект Абая 143, Алматы 050000, Казахстан",
  "place_id": "ChIJ..."
}
```

#### Ошибка - адрес не найден (404):

```json
{
  "success": false,
  "error": "Адрес не найден. Проверьте правильность написания."
}
```

#### Ошибка - превышен лимит (429):

```json
{
  "success": false,
  "error": "Превышен лимит запросов к API. Попробуйте позже."
}
```

---

## 💻 JavaScript API

### Подключение модуля:

```html
<script src="/js/geocode.js"></script>
```

### Основные функции:

#### 1. **geocodeAddress(address)**

Получить координаты по адресу.

```javascript
try {
  const result = await GeocodeModule.geocodeAddress('проспект Абая, 143');
  
  console.log('Широта:', result.lat);       // 43.238949
  console.log('Долгота:', result.lng);       // 76.889709
  console.log('Адрес:', result.formatted_address);
  
} catch (error) {
  console.error('Ошибка:', error.message);
}
```

**Возвращает:**
```javascript
{
  lat: 43.238949,
  lng: 76.889709,
  formatted_address: "проспект Абая 143, Алматы 050000, Казахстан",
  place_id: "ChIJ..."
}
```

#### 2. **setupAutofill(config)**

Автоматическое заполнение координат в форме при потере фокуса (blur).

```javascript
GeocodeModule.setupAutofill({
  addressInputId: 'addressInput',  // ID поля адреса
  latInputId: 'latInput',          // ID поля широты
  lngInputId: 'lngInput',          // ID поля долготы
  
  // Опциональные callbacks
  onSuccess: (result) => {
    console.log('Координаты получены:', result);
    alert('✓ Координаты заполнены!');
  },
  
  onError: (error) => {
    console.error('Ошибка:', error);
    alert('✗ ' + error.message);
  }
});
```

**HTML форма:**

```html
<input type="text" id="addressInput" placeholder="Введите адрес">
<input type="text" id="latInput" placeholder="Широта" disabled>
<input type="text" id="lngInput" placeholder="Долгота" disabled>

<script src="/js/geocode.js"></script>
<script>
  GeocodeModule.setupAutofill({
    addressInputId: 'addressInput',
    latInputId: 'latInput',
    lngInputId: 'lngInput'
  });
</script>
```

#### 3. **batchGeocode(addresses, delay)**

Пакетное геокодирование нескольких адресов.

```javascript
const addresses = [
  'проспект Абая, 143',
  'улица Фурманова, 100',
  'микрорайон Самал-2, 111'
];

const results = await GeocodeModule.batchGeocode(addresses, 1000); // задержка 1 сек

results.forEach(result => {
  if (result.success) {
    console.log(`${result.address}: ${result.data.lat}, ${result.data.lng}`);
  } else {
    console.error(`${result.address}: ${result.error}`);
  }
});
```

#### 4. **checkApiAvailability()**

Проверка доступности API.

```javascript
const isAvailable = await GeocodeModule.checkApiAvailability();

if (isAvailable) {
  console.log('✅ API доступен');
} else {
  console.error('❌ API недоступен');
}
```

---

## 🏢 Интеграция с регистрацией ресторанов

### Автоматическое геокодирование при регистрации

Файл **`/api/register_restaurant.php`** теперь автоматически геокодирует адрес при создании ресторана.

#### Что происходит:

1. Пользователь заполняет форму регистрации ресторана
2. Указывает адрес (например: `улица Фурманова, 100`)
3. При сохранении в БД **автоматически:**
   - Добавляется ", Алматы, Казахстан" к адресу
   - Отправляется запрос к Google Geocoding API
   - Получаются координаты
   - Сохраняются в таблицу `restaurants` (latitude, longitude)

#### Пример запроса:

```javascript
const formData = {
  restaurant_name: 'Тенгри',
  restaurant_type: 'Ресторан',
  address: 'улица Фурманова, 100',
  phone: '+77012345678',
  owner_name: 'Иван Иванов',
  bin: '123456789012',
  email: 'ivan@tengri.kz'
};

const response = await fetch('/api/register_restaurant.php', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(formData)
});

const result = await response.json();
```

#### Ответ с координатами:

```json
{
  "success": true,
  "restaurant_id": 42,
  "message": "Restaurant saved successfully",
  "owner_name": "Иван Иванов",
  "bin": "123456789012",
  "email": "ivan@tengri.kz",
  "user_id": 123,
  "latitude": 43.2564,
  "longitude": 76.9286,
  "geocoded": true
}
```

**Поле `geocoded`:**
- `true` — координаты успешно получены
- `false` — геокодирование не удалось (ресторан сохранён без координат)

---

## 🗄️ Структура таблицы `restaurants`

```sql
CREATE TABLE `restaurants` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(255) NOT NULL,
  `address` VARCHAR(500),
  `phone` VARCHAR(50),
  `type` VARCHAR(100),
  `rating` DECIMAL(3,2) DEFAULT 0,
  `latitude` DECIMAL(10,8),      -- ← Координаты
  `longitude` DECIMAL(11,8),     -- ← Координаты
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🔒 Безопасность

### 1. Валидация входных данных
- Проверка наличия параметра `address`
- Trim пробелов
- Минимальная длина адреса

### 2. Обработка ошибок API
- `ZERO_RESULTS` → 404
- `OVER_QUERY_LIMIT` → 429
- `REQUEST_DENIED` → 403
- `INVALID_REQUEST` → 400

### 3. Timeout запросов
- HTTP timeout: 10 секунд
- Предотвращение зависания

### 4. Google API Key
- Хранится в переменной окружения `GOOGLE_MAPS_API_KEY`
- Fallback на жёстко прописанный ключ

---

## ⚙️ Настройка

### Google Maps API Key

#### Способ 1: Переменная окружения (рекомендуется)

```bash
export GOOGLE_MAPS_API_KEY="your_api_key_here"
```

#### Способ 2: В файле `geocode.php`

```php
$GOOGLE_API_KEY = 'your_api_key_here';
```

### Включение Geocoding API в Google Cloud Console

1. Перейдите: https://console.cloud.google.com/
2. Выберите проект
3. APIs & Services → Library
4. Найдите "Geocoding API"
5. Нажмите "Enable"

---

## 🧪 Тестирование

### Тест 1: Прямой API запрос

```bash
curl "http://restor-one.com/api/geocode.php?address=проспект%20Абая,%20143"
```

**Ожидаемый результат:** JSON с координатами

### Тест 2: Через браузер

```
http://restor-one.com/api/geocode.php?address=проспект Абая, 143
```

### Тест 3: JavaScript консоль

```javascript
const result = await GeocodeModule.geocodeAddress('проспект Абая, 143');
console.log(result);
```

### Тест 4: Автозаполнение формы

```
http://restor-one.com/geocode_test.html
```

1. Введите адрес в поле "Тест 2"
2. Нажмите Tab или кликните вне поля
3. Координаты заполнятся автоматически

---

## 📊 Пример использования в реальной форме

### HTML:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Регистрация ресторана</title>
    <script src="/js/geocode.js"></script>
</head>
<body>
    <form id="restaurantForm">
        <label>Название:</label>
        <input type="text" id="name" required>
        
        <label>Адрес:</label>
        <input type="text" id="address" required>
        
        <label>Широта:</label>
        <input type="text" id="latitude" readonly>
        
        <label>Долгота:</label>
        <input type="text" id="longitude" readonly>
        
        <button type="submit">Зарегистрировать</button>
    </form>
    
    <script>
        // Настройка автозаполнения
        GeocodeModule.setupAutofill({
            addressInputId: 'address',
            latInputId: 'latitude',
            lngInputId: 'longitude',
            onSuccess: (result) => {
                console.log('Координаты получены:', result);
            }
        });
        
        // Отправка формы
        document.getElementById('restaurantForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const formData = {
                restaurant_name: document.getElementById('name').value,
                address: document.getElementById('address').value,
                latitude: document.getElementById('latitude').value,
                longitude: document.getElementById('longitude').value
            };
            
            const response = await fetch('/api/register_restaurant.php', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            });
            
            const result = await response.json();
            
            if (result.success) {
                alert('✓ Ресторан зарегистрирован!');
            } else {
                alert('✗ Ошибка: ' + result.message);
            }
        });
    </script>
</body>
</html>
```

---

## 🐛 Решение проблем

### ❌ "Google Maps API key not configured"

**Проблема:** API ключ не настроен

**Решение:**
```bash
export GOOGLE_MAPS_API_KEY="your_key"
```

### ❌ "REQUEST_DENIED"

**Проблема:** API key неверный или Geocoding API не включён

**Решение:**
1. Проверьте правильность ключа
2. Включите Geocoding API в Google Console

### ❌ "OVER_QUERY_LIMIT"

**Проблема:** Превышен дневной лимит запросов

**Решение:**
1. Подождите до следующего дня
2. Увеличьте квоту в Google Console
3. Используйте биллинг для неограниченных запросов

### ❌ "Адрес не найден"

**Проблема:** Google не может найти адрес

**Решение:**
- Проверьте правильность написания
- Добавьте город: "улица Фурманова, 100, Алматы"
- Попробуйте другой формат адреса

### ❌ "Ошибка сети"

**Проблема:** Нет подключения к интернету или серверу

**Решение:**
- Проверьте подключение к интернету
- Проверьте CORS заголовки
- Проверьте firewall настройки

---

## 📈 Производительность

- **Время запроса:** 200-500 мс
- **Timeout:** 10 секунд
- **Лимит Google API:** 40,000 запросов/день (бесплатно)
- **Рекомендуемая задержка между запросами:** 1 секунда

---

## 🔄 Будущие улучшения

- [ ] Кэширование результатов геокодирования
- [ ] Интеграция с 2GIS API (альтернатива Google)
- [ ] Обратное геокодирование (координаты → адрес)
- [ ] Автокомплит адресов при вводе
- [ ] Поддержка нескольких провайдеров
- [ ] Rate limiting на стороне сервера
- [ ] Логирование запросов

---

## 📞 API Reference

### GeocodeModule API

| Метод | Параметры | Возвращает | Описание |
|-------|-----------|------------|----------|
| `geocodeAddress()` | `address: string` | `Promise<Object>` | Геокодирование адреса |
| `geocodeAddressPost()` | `address: string` | `Promise<Object>` | Геокодирование через POST |
| `setupAutofill()` | `config: Object` | `void` | Настройка автозаполнения |
| `checkApiAvailability()` | - | `Promise<boolean>` | Проверка доступности API |
| `batchGeocode()` | `addresses: string[], delay: number` | `Promise<Object[]>` | Пакетное геокодирование |

---

## 📝 Changelog

### v1.0.0 (2024-12-03)
- ✅ Создан API endpoint `/api/geocode.php`
- ✅ Создан JavaScript модуль `/js/geocode.js`
- ✅ Автозаполнение координат в формах
- ✅ Интеграция с `register_restaurant.php`
- ✅ Тестовая страница `geocode_test.html`
- ✅ Обработка всех типов ошибок
- ✅ Поддержка GET и POST запросов
- ✅ Пакетное геокодирование
- ✅ Полная документация

---

## 📄 Лицензия

Модуль разработан для проекта RESTOR-ONE.

---

## 🎉 Готово к использованию!

Модуль геокодирования полностью готов и протестирован.

**Следующие шаги:**
1. Откройте `http://restor-one.com/geocode_test.html`
2. Протестируйте оба режима работы
3. Интегрируйте в свои формы регистрации

Для вопросов и поддержки обращайтесь к документации выше.
