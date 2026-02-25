let map;
let currentPolyline = null;

function initBusMap() {
  map = new google.maps.Map(document.getElementById("map"), {
    center: { lat: 43.238949, lng: 76.889709 },
    zoom: 12,
  });
  loadRoutesList();
}

async function loadRoutesList() {
  try {
    const res = await fetch("/api/bus_routes.php");
    const routes = await res.json();

    const select = document.getElementById("bus-route-select");
    routes.forEach(r => {
      const opt = document.createElement("option");
      opt.value = r.route_id;
      opt.textContent = `${r.route_id} (направлений: ${r.directions})`;
      select.appendChild(opt);
    });

    select.addEventListener("change", onRouteChange);
  } catch (e) {
    console.error("Ошибка загрузки маршрутов:", e);
  }
}

function onRouteChange() {
  const routeId = document.getElementById("bus-route-select").value;
  if (!routeId) return;

  const direction = parseInt(document.getElementById("bus-direction-select").value || "0", 10);
  showRouteOnMap(routeId, direction);
}

async function showRouteOnMap(routeId, direction) {
  try {
    const url = `/api/bus_route_points.php?route_id=${encodeURIComponent(routeId)}&direction=${direction}`;
    const res = await fetch(url);
    const data = await res.json();

    if (data.error) {
      alert("Не удалось получить точки маршрута: " + data.error);
      return;
    }

    const points = data.points;
    if (!points || !points.length) {
      alert("У маршрута нет точек");
      return;
    }

    if (currentPolyline) {
      currentPolyline.setMap(null);
    }

    currentPolyline = new google.maps.Polyline({
      path: points,
      map: map,
      strokeWeight: 4,
      strokeColor: "#0066ff"
    });

    const bounds = new google.maps.LatLngBounds();
    points.forEach(p => bounds.extend(p));
    map.fitBounds(bounds);

  } catch (e) {
    console.error("Ошибка загрузки/рисования маршрута:", e);
    alert("Ошибка загрузки маршрута");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const dirSelect = document.getElementById("bus-direction-select");
  if (!dirSelect) return;

  dirSelect.addEventListener("change", () => {
    const routeId = document.getElementById("bus-route-select").value;
    if (!routeId) return;
    const dir = parseInt(dirSelect.value || "0", 10);
    showRouteOnMap(routeId, dir);
  });
});

// make initBusMap available globally for loader callback if needed
window.initBusMap = initBusMap;
