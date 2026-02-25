# 📋 Примеры использования API маршрутов

## Прямой запрос к API

### Получить все автобусные маршруты
```bash
curl http://restor-one.com/api/bus_routes.php
```

**Ответ:**
```json
[
  {
    "route_id": "5",
    "directions": 2
  },
  {
    "route_id": "65",
    "directions": 2
  }
]
```

### Получить точки конкретного маршрута
```bash
curl "http://restor-one.com/api/bus_route_points.php?route_id=5&direction=0"
```

**Ответ:**
```json
[
  {
    "stop_index": 0,
    "stop_name": "Остановка 1",
    "latitude": 43.238949,
    "longitude": 76.889709
  },
  {
    "stop_index": 1,
    "stop_name": "Остановка 2",
    "latitude": 43.240123,
    "longitude": 76.891234
  }
]
```

### Рассчитать автобусный маршрут
```bash
curl "http://restor-one.com/api/bus_route_calculation.php?user_lat=43.238949&user_lng=76.889709&dest_lat=43.250000&dest_lng=76.900000"
```

**Ответ (прямой маршрут):**
```json
{
  "direct_routes": [
    {
      "route_id": "5",
      "direction": 0,
      "start_stop": {
        "lat": 43.239,
        "lng": 76.890,
        "stop_name": "Площадь Республики",
        "index": 2
      },
      "end_stop": {
        "lat": 43.249,
        "lng": 76.899,
        "stop_name": "Парк 28 панфиловцев",
        "index": 15
      },
      "walk_to_start": 0.2,
      "walk_from_end": 0.15,
      "start_index": 2,
      "end_index": 15,
      "stops_count": 14,
      "route_points": [...]
    }
  ],
  "routes_with_transfers": [],
  "user_location": {"lat": 43.238949, "lng": 76.889709},
  "destination": {"lat": 43.250000, "lng": 76.900000}
}
```

**Ответ (с пересадкой):**
```json
{
  "direct_routes": [],
  "routes_with_transfers": [
    {
      "type": "transfer",
      "segments": [
        {
          "route_id": "5",
          "direction": 0,
          "start_stop": {...},
          "end_stop": {...},
          "walk_to_start": 0.3,
          "start_index": 0,
          "end_index": 10,
          "route_points": [...]
        },
        {
          "route_id": "65",
          "direction": 1,
          "start_stop": {...},
          "end_stop": {...},
          "walk_from_end": 0.2,
          "start_index": 5,
          "end_index": 20,
          "route_points": [...]
        }
      ],
      "transfer_distance": 0.25,
      "total_stops": 26
    }
  ],
  "user_location": {"lat": 43.238949, "lng": 76.889709},
  "destination": {"lat": 43.270000, "lng": 76.920000}
}
```

## JavaScript примеры

### Построить маршрут программно
```javascript
// На машине
buildRoute(123, 'driving');

// Пешком
buildRoute(123, 'walking');

// На автобусе
buildRoute(123, 'transit');
```

### Получить данные маршрута вручную
```javascript
async function getRouteData(userLat, userLng, destLat, destLng) {
  const url = `/api/bus_route_calculation.php?user_lat=${userLat}&user_lng=${userLng}&dest_lat=${destLat}&dest_lng=${destLng}`;
  const response = await fetch(url);
  const data = await response.json();
  return data;
}

// Использование
const routeData = await getRouteData(43.24, 76.89, 43.26, 76.91);
console.log('Direct routes:', routeData.direct_routes);
console.log('Routes with transfers:', routeData.routes_with_transfers);
```

### Отрисовать маршрут вручную
```javascript
// Прямой маршрут
if (routeData.direct_routes.length > 0) {
  const route = routeData.direct_routes[0];
  drawDirectBusRoute(route, 
    {lat: userLat, lng: userLng}, 
    {lat: destLat, lng: destLng}
  );
}

// С пересадкой
if (routeData.routes_with_transfers.length > 0) {
  const route = routeData.routes_with_transfers[0];
  drawTransferBusRoute(route, 
    {lat: userLat, lng: userLng}, 
    {lat: destLat, lng: destLng}
  );
}
```

### Очистить все маршруты
```javascript
clearCurrentRoutes();
```

### Показать/скрыть легенду вручную
```javascript
// Показать
showRouteLegend([
  {routeId: '5', color: '#FF6B6B', stops: 12},
  {routeId: '65', color: '#4ECDC4', stops: 8}
], 0.3, 0.2);

// Скрыть
const legend = document.getElementById('routeLegend');
if (legend) legend.remove();
```

## PHP примеры

### Получить все маршруты
```php
<?php
require 'api/config.php';

$sql = "SELECT route_id, COUNT(DISTINCT direction_index) AS directions
        FROM route_data
        GROUP BY route_id
        ORDER BY route_id";
        
$stmt = $pdo->query($sql);
$routes = $stmt->fetchAll(PDO::FETCH_ASSOC);

echo json_encode($routes, JSON_UNESCAPED_UNICODE);
```

### Найти ближайшую остановку
```php
<?php
require 'api/config.php';

function findNearestStop($lat, $lng, $pdo) {
    $sql = "SELECT *, 
            (6371 * acos(cos(radians(?)) * cos(radians(latitude)) * 
            cos(radians(longitude) - radians(?)) + 
            sin(radians(?)) * sin(radians(latitude)))) AS distance
            FROM route_data
            WHERE latitude IS NOT NULL AND longitude IS NOT NULL
            HAVING distance < 1
            ORDER BY distance
            LIMIT 1";
            
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$lat, $lng, $lat]);
    return $stmt->fetch(PDO::FETCH_ASSOC);
}

$nearestStop = findNearestStop(43.24, 76.89, $pdo);
echo json_encode($nearestStop, JSON_UNESCAPED_UNICODE);
```

### Получить маршруты через остановку
```php
<?php
require 'api/config.php';

function getRoutesNearPoint($lat, $lng, $maxDistance, $pdo) {
    $sql = "SELECT DISTINCT route_id, direction_index,
            (6371 * acos(cos(radians(?)) * cos(radians(latitude)) * 
            cos(radians(longitude) - radians(?)) + 
            sin(radians(?)) * sin(radians(latitude)))) AS distance
            FROM route_data
            WHERE latitude IS NOT NULL AND longitude IS NOT NULL
            HAVING distance < ?
            ORDER BY distance";
            
    $stmt = $pdo->prepare($sql);
    $stmt->execute([$lat, $lng, $lat, $maxDistance]);
    return $stmt->fetchAll(PDO::FETCH_ASSOC);
}

$routes = getRoutesNearPoint(43.24, 76.89, 0.5, $pdo);
echo json_encode($routes, JSON_UNESCAPED_UNICODE);
```

## SQL примеры

### Добавить новый маршрут
```sql
-- Маршрут №100, направление 0
INSERT INTO route_data (route_id, direction_index, stop_index, stop_name, latitude, longitude)
VALUES 
('100', 0, 0, 'Начальная остановка', 43.238949, 76.889709),
('100', 0, 1, 'Вторая остановка', 43.240123, 76.891234),
('100', 0, 2, 'Третья остановка', 43.242456, 76.893567);
```

### Найти маршруты между двумя точками
```sql
-- Маршруты в радиусе 500м от точки А
SELECT DISTINCT route_id, direction_index
FROM route_data
WHERE (6371000 * acos(cos(radians(43.24)) * cos(radians(latitude)) * 
       cos(radians(longitude) - radians(76.89)) + 
       sin(radians(43.24)) * sin(radians(latitude)))) < 500;

-- Пересечение с маршрутами у точки Б
SELECT DISTINCT r1.route_id, r1.direction_index
FROM route_data r1
WHERE r1.route_id IN (
    SELECT DISTINCT route_id FROM route_data
    WHERE (6371000 * acos(cos(radians(43.26)) * cos(radians(latitude)) * 
           cos(radians(longitude) - radians(76.91)) + 
           sin(radians(43.26)) * sin(radians(latitude)))) < 500
);
```

### Статистика по маршрутам
```sql
-- Количество остановок на каждом маршруте
SELECT route_id, direction_index, COUNT(*) as stops
FROM route_data
GROUP BY route_id, direction_index
ORDER BY route_id, direction_index;

-- Самые длинные маршруты
SELECT route_id, COUNT(*) as total_stops
FROM route_data
GROUP BY route_id
ORDER BY total_stops DESC
LIMIT 10;

-- Маршруты без координат
SELECT route_id, direction_index, stop_index, stop_name
FROM route_data
WHERE latitude IS NULL OR longitude IS NULL;
```

## HTML примеры

### Кнопка маршрута в карточке ресторана
```html
<button class="action-btn secondary" 
        onclick="showRoute(123)">
    🚌 Маршрут
</button>
```

### Модальное окно (создаётся динамически)
```html
<div class="route-modal" id="routeModal">
    <div class="route-modal-content">
        <div class="route-modal-header">
            <h3>Выберите способ передвижения</h3>
            <button class="close-modal" onclick="closeRouteModal()">&times;</button>
        </div>
        <div class="route-modal-body">
            <button class="route-type-btn" onclick="buildRoute(123, 'driving')">
                <span class="route-icon">🚗</span>
                <span class="route-label">На машине</span>
            </button>
            <button class="route-type-btn" onclick="buildRoute(123, 'walking')">
                <span class="route-icon">🚶</span>
                <span class="route-label">Пешком</span>
            </button>
            <button class="route-type-btn" onclick="buildRoute(123, 'transit')">
                <span class="route-icon">🚌</span>
                <span class="route-label">На автобусе</span>
            </button>
        </div>
    </div>
</div>
```

### Легенда маршрута
```html
<div class="route-legend" id="routeLegend">
    <div class="route-legend-title">🚌 Маршрут:</div>
    
    <div class="route-legend-item">
        <span class="route-legend-line" style="background: #666; opacity: 0.5;"></span>
        <span>🚶 300м до остановки</span>
    </div>
    
    <div class="route-legend-item">
        <span class="route-legend-line" style="background: #FF6B6B;"></span>
        <span>Автобус 5 (12 ост.)</span>
    </div>
    
    <div class="route-legend-item">
        <span class="route-legend-line" style="background: #4ECDC4;"></span>
        <span>Автобус 65 (8 ост.)</span>
    </div>
    
    <div class="route-legend-item">
        <span class="route-legend-line" style="background: #666; opacity: 0.5;"></span>
        <span>🚶 200м от остановки</span>
    </div>
</div>
```

## Интеграция с другими системами

### Получить маршрут из внешнего приложения
```javascript
// Использование Fetch API
fetch('http://restor-one.com/api/bus_route_calculation.php', {
  method: 'GET',
  headers: {
    'Content-Type': 'application/json',
  },
  params: new URLSearchParams({
    user_lat: 43.24,
    user_lng: 76.89,
    dest_lat: 43.26,
    dest_lng: 76.91
  })
})
.then(response => response.json())
.then(data => {
  console.log('Routes:', data);
})
.catch(error => {
  console.error('Error:', error);
});
```

### Использование в React
```jsx
import { useState, useEffect } from 'react';

function RouteSelector({ restaurantId }) {
  const [routes, setRoutes] = useState(null);
  
  const fetchRoutes = async () => {
    const userLat = 43.24;
    const userLng = 76.89;
    const destLat = 43.26;
    const destLng = 76.91;
    
    const url = `/api/bus_route_calculation.php?user_lat=${userLat}&user_lng=${userLng}&dest_lat=${destLat}&dest_lng=${destLng}`;
    const response = await fetch(url);
    const data = await response.json();
    setRoutes(data);
  };
  
  return (
    <div>
      <button onClick={fetchRoutes}>Построить маршрут</button>
      {routes && (
        <div>
          {routes.direct_routes.map(route => (
            <div key={route.route_id}>
              Автобус {route.route_id}: {route.stops_count} остановок
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

---

**Больше примеров в [ROUTE_SYSTEM_README.md](ROUTE_SYSTEM_README.md)**
