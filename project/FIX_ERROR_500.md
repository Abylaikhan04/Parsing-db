# 🔧 Устранение ошибки 500 в API автобусных маршрутов

## Ошибка
```
/api/bus_route_calculation.php
Failed to load resource: the server responded with a status of 500 (Internal Server Error)
```

## Причина
Таблица `route_data` не существует или пуста в базе данных.

## Решение

### Шаг 1: Создать таблицу
1. Откройте phpMyAdmin: `https://pkz9.hoster.kz:8443/phpMyAdmin/`
2. Выберите базу данных: `p-353140_restor_one_db`
3. Перейдите на вкладку **SQL**
4. Скопируйте и выполните SQL из файла `/api/create_route_data_table.sql`:

```sql
CREATE TABLE IF NOT EXISTS `route_data` (
  `id` INT(11) NOT NULL AUTO_INCREMENT,
  `route_id` VARCHAR(50) NOT NULL,
  `direction_index` INT(11) NOT NULL DEFAULT 0,
  `stop_index` INT(11) NOT NULL,
  `stop_name` VARCHAR(255) DEFAULT NULL,
  `latitude` DECIMAL(10,8) DEFAULT NULL,
  `longitude` DECIMAL(11,8) DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_route` (`route_id`, `direction_index`),
  INDEX `idx_coords` (`latitude`, `longitude`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### Шаг 2: Загрузить данные автобусных маршрутов

У вас должны быть данные автобусных маршрутов Алматы в формате:

```sql
INSERT INTO route_data (route_id, direction_index, stop_index, stop_name, latitude, longitude) VALUES
('5', 0, 0, 'Площадь Республики', 43.238949, 76.889709),
('5', 0, 1, 'Парк 28 панфиловцев', 43.240123, 76.891234),
('5', 0, 2, 'Зенков', 43.242456, 76.893567),
('5', 0, 3, 'ЦУМ', 43.244789, 76.895890),
('5', 0, 4, 'Алмалы', 43.247012, 76.898123);
```

#### Откуда взять данные?

**Вариант 1: Экспорт из существующей базы**
Если у вас уже есть данные в другой БД - экспортируйте их:
```sql
-- На старом сервере
SELECT * FROM route_data 
INTO OUTFILE '/tmp/route_data.csv'
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n';
```

**Вариант 2: API общественного транспорта**
- Используйте open data API Алматы
- Или парсите данные с сайтов общественного транспорта

**Вариант 3: Тестовые данные**
Для тестирования можно использовать минимальный набор:

```sql
-- Маршрут 5 (направление 0)
INSERT INTO route_data (route_id, direction_index, stop_index, stop_name, latitude, longitude) VALUES
('5', 0, 0, 'Остановка А', 43.238949, 76.889709),
('5', 0, 1, 'Остановка Б', 43.240123, 76.891234),
('5', 0, 2, 'Остановка В', 43.242456, 76.893567),
('5', 0, 3, 'Остановка Г', 43.244789, 76.895890),
('5', 0, 4, 'Остановка Д', 43.247012, 76.898123);

-- Маршрут 5 (направление 1 - обратный)
INSERT INTO route_data (route_id, direction_index, stop_index, stop_name, latitude, longitude) VALUES
('5', 1, 0, 'Остановка Д', 43.247012, 76.898123),
('5', 1, 1, 'Остановка Г', 43.244789, 76.895890),
('5', 1, 2, 'Остановка В', 43.242456, 76.893567),
('5', 1, 3, 'Остановка Б', 43.240123, 76.891234),
('5', 1, 4, 'Остановка А', 43.238949, 76.889709);

-- Маршрут 65 (направление 0)
INSERT INTO route_data (route_id, direction_index, stop_index, stop_name, latitude, longitude) VALUES
('65', 0, 0, 'Остановка X', 43.250000, 76.900000),
('65', 0, 1, 'Остановка Y', 43.252345, 76.902345),
('65', 0, 2, 'Остановка Z', 43.254678, 76.904678);
```

### Шаг 3: Проверить данные

```sql
-- Проверить количество записей
SELECT COUNT(*) as total_records FROM route_data;

-- Проверить количество маршрутов
SELECT COUNT(DISTINCT route_id) as total_routes FROM route_data;

-- Посмотреть первые записи
SELECT * FROM route_data LIMIT 10;

-- Проверить маршруты с координатами
SELECT route_id, COUNT(*) as stops 
FROM route_data 
WHERE latitude IS NOT NULL AND longitude IS NOT NULL
GROUP BY route_id;
```

### Шаг 4: Протестировать API

После загрузки данных проверьте API:

**Тест 1: Список маршрутов**
```
http://restor-one.com/api/bus_routes.php
```
Должен вернуть JSON со списком маршрутов.

**Тест 2: Точки маршрута**
```
http://restor-one.com/api/bus_route_points.php?route_id=5&direction=0
```
Должен вернуть точки маршрута 5.

**Тест 3: Расчёт маршрута**
```
http://restor-one.com/api/bus_route_calculation.php?user_lat=43.24&user_lng=76.89&dest_lat=43.25&dest_lng=76.90
```
Должен вернуть рассчитанные маршруты.

### Шаг 5: Проверить на сайте

1. Откройте `http://restor-one.com`
2. Определите местоположение (📍 кнопка)
3. Выберите ресторан
4. Нажмите "Маршрут"
5. Выберите "🚌 На автобусе"
6. Должен построиться маршрут!

## Временное решение (если нет данных)

Если у вас пока нет данных автобусных маршрутов, используйте только маршруты на машине и пешком:
- 🚗 На машине - работает (Google Directions API)
- 🚶 Пешком - работает (Google Directions API)
- 🚌 На автобусе - будет показывать сообщение "Нет данных"

## Другие ошибки в консоли

### ✅ Можно игнорировать:
- `runtime.lastError` - ошибка расширения Chrome
- `mobx-state-tree` - ошибка service worker расширения
- `google.maps.Marker is deprecated` - предупреждение (пока работает)
- `API loaded without loading=async` - предупреждение о производительности
- `favicon.ico 404` - отсутствует иконка сайта (не критично)

## Проверка результата

После выполнения всех шагов:

```bash
# Проверить таблицу
mysql -u p-353140_restor_one_user -p p-353140_restor_one_db -e "SELECT COUNT(*) FROM route_data;"

# Проверить API
curl "http://restor-one.com/api/bus_routes.php"

# Проверить расчёт
curl "http://restor-one.com/api/bus_route_calculation.php?user_lat=43.24&user_lng=76.89&dest_lat=43.25&dest_lng=76.90"
```

## Если проблема не решилась

1. **Проверьте логи PHP:**
   ```bash
   tail -f /home/p-353140/logs/error_log
   ```

2. **Проверьте подключение к БД:**
   Откройте в браузере: `http://restor-one.com/api/config.php`

3. **Проверьте права доступа:**
   ```sql
   SHOW GRANTS FOR 'p-353140_restor_one_user'@'localhost';
   ```

4. **Включите отображение ошибок:**
   В `/api/bus_route_calculation.php` добавьте в начало:
   ```php
   ini_set('display_errors', 1);
   error_reporting(E_ALL);
   ```

---

**После загрузки данных всё будет работать!** 🚀
