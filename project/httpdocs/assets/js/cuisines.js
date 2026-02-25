// cuisines.js — renders cuisines grid and dishes list (fetches from /api/dishes.php)
(function(){
    // Small SVG gray placeholder (data URI)
    const PLACEHOLDER_SVG = "data:image/svg+xml;utf8," + encodeURIComponent(
        '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300">'
        + '<rect width="100%" height="100%" fill="#f3f4f6"/>'
        + '<text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="#9ca3af" font-family="Arial, Helvetica, sans-serif" font-size="20">Фото недоступно</text>'
        + '</svg>'
    );

    function escapeHtml(s) {
        if (s === null || s === undefined) return '';
        return String(s)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    async function readJsonSafe(res) {
        const text = await res.text();
        if (!text) return null;
        try {
            return JSON.parse(text);
        } catch (e) {
            return null;
        }
    }

    async function renderCuisinesList(container) {
        // Загружаем кухни из API
        try {
            const res = await fetch('/api/get_cuisines.php');
            const payload = await readJsonSafe(res);

            if (!res.ok) {
                const msg = (payload && (payload.error || payload.message)) ? (payload.error || payload.message) : `HTTP ${res.status}`;
                throw new Error(msg);
            }

            if (!payload) {
                throw new Error('Некорректный ответ от сервера');
            }
            const items = (payload && payload.success && Array.isArray(payload.cuisines)) ? payload.cuisines : [];

            // Преобразуем строки в карточки с простым эмодзи (fallback)
            const emojiMap = {
                'Казахская': '🇰🇿', 'Узбекская': '🇺🇿', 'Турецкая': '🇹🇷', 'Грузинская': '🇬🇪',
                'Итальянская': '🇮🇹', 'Японская': '🇯🇵', 'Китайская': '🇨🇳', 'Корейская': '🇰🇷',
                'Русская': '🇷🇺', 'Французская': '🇫🇷', 'Мексиканская': '🇲🇽', 'Индийская': '🇮🇳'
            };

            const rows = items.map(raw => {
                // Строка может содержать слово "кухня" или быть в другом формате — нормализуем
                let code = String(raw).trim();
                // Удалим слово "кухня" если есть
                code = code.replace(/\s*[Кк]ухня\b|\s*[Кк]ухоня\b/g, '').trim();
                const emoji = emojiMap[code] || '🍽️';
                const label = code + ' кухня';
                return { code, label, emoji };
            });

            container.innerHTML = rows.map(c => (
                `<div class="cuisine-card" role="button" tabindex="0" data-cuisine="${escapeHtml(c.code)}">
                    <div class="cuisine-icon">${c.emoji}</div>
                    <div class="cuisine-name">${escapeHtml(c.label)}</div>
                </div>`
            )).join('');

            container.querySelectorAll('.cuisine-card').forEach(card => {
                card.addEventListener('click', () => {
                    const cuisine = card.getAttribute('data-cuisine');
                    showDishes(cuisine);
                });
                card.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        card.click();
                    }
                });
            });

        } catch (err) {
            console.error('Error loading cuisines:', err);
            // Fallback: render a minimal set
            const fallback = ['Казахская','Узбекская','Турецкая','Итальянская'];
            container.innerHTML = fallback.map(name => `
                <div class="cuisine-card" role="button" tabindex="0" data-cuisine="${escapeHtml(name)}">
                    <div class="cuisine-icon">🍽️</div>
                    <div class="cuisine-name">${escapeHtml(name)} кухня</div>
                </div>
            `).join('');
        }
    }

    window.showDishes = async function(cuisine) {
        const dishesSection = document.getElementById('dishesSection') || document.getElementById('dishes-section') || document.getElementById('dishes-section');
        const dishesGrid = document.getElementById('dishesGrid') || document.getElementById('dishes-grid');
        const title = document.getElementById('selectedCuisineTitle') || document.getElementById('selectedCuisineTitle');

        if (!dishesGrid || !title) return;
        title.textContent = `${cuisine}`;
        dishesGrid.innerHTML = '<p>Загрузка...</p>';

        try {
            const res = await fetch(`/api/dishes.php?cuisine=${encodeURIComponent(cuisine)}`);
            if (!res.ok) throw new Error('Network response not ok: ' + res.status);
            const payload = await res.json();
            const rows = (payload && payload.data) ? payload.data : [];

            if (!rows.length) {
                dishesGrid.innerHTML = '<p>Блюда не найдены.</p>';
                if (dishesSection) dishesSection.style.display = 'block';
                return;
            }

            dishesGrid.innerHTML = rows.map(d => {
                const img = d.image_url ? d.image_url : PLACEHOLDER_SVG;
                const esc = (s) => (s===null||s===undefined)?'':String(s).replace(/"/g,'&quot;');
                const dataArg = JSON.stringify({name: d.name, category: d.category, cuisine: cuisine, image: img}).replace(/"/g,'&quot;');
                return `
                    <div class="dish-card" onclick="showPrices(${dataArg})">
                        <div class="dish-photo"><img src="${esc(img)}" alt="${esc(d.name)}" loading="lazy" onerror="this.onerror=null;this.src='${PLACEHOLDER_SVG}';"></div>
                        <div class="dish-details">
                            <div class="dish-name">${esc(d.name)}</div>
                            <div class="dish-category">${esc(d.category)}</div>
                            <div class="dish-cuisine">${esc(cuisine)}</div>
                        </div>
                    </div>`;
            }).join('');

            if (dishesSection) dishesSection.style.display = 'block';
        } catch (err) {
            console.error('Error loading dishes:', err);
            dishesGrid.innerHTML = '<p>Ошибка при загрузке блюд.</p>';
            if (dishesSection) dishesSection.style.display = 'block';
        }
    };

    // Render restaurants as cards (for /restaurants view)
    async function renderRestaurantsGrid(container, filterCuisine) {
        if (!container) return;
        container.innerHTML = '<p>Загрузка...</p>';
        try {
            const res = await fetch('/api/restaurants.php?per_page=200');
            if (!res.ok) throw new Error('HTTP ' + res.status);
            const payload = await res.json();
            const rows = (payload && payload.data) ? payload.data : [];

            // Filter by cuisine if provided (restaurants.cuisines can be JSON or comma list)
            const filtered = rows.filter(r => {
                if (!filterCuisine) return true;
                const c = r.cuisines;
                if (!c) return false;
                if (Array.isArray(c)) return c.includes(filterCuisine);
                if (typeof c === 'string') {
                    try {
                        const parsed = JSON.parse(c);
                        if (Array.isArray(parsed)) return parsed.includes(filterCuisine);
                    } catch (e) {
                        // not JSON — fall through
                    }
                    return c.indexOf(filterCuisine) !== -1;
                }
                return false;
            });

            if (!filtered.length) {
                container.innerHTML = '<p>Рестораны не найдены.</p>';
                return;
            }

            container.innerHTML = filtered.map(r => {
                const img = r.image_url || r.img_url || '';
                const imageSrc = img ? escapeHtml(img) : PLACEHOLDER_SVG;
                const name = escapeHtml(r.name || 'Без названия');
                const id = r.id ? Number(r.id) : 0;
                const address = escapeHtml(r.address || 'Адрес не указан');
                return `
                    <a class="restaurant-card" href="/restaurant.html?id=${id}">
                        <div class="restaurant-image">
                            <img src="${imageSrc}" alt="${name}" loading="lazy" onerror="this.onerror=null;this.src='${PLACEHOLDER_SVG}';">
                        </div>
                        <div class="restaurant-info">
                            <h3 class="restaurant-title">${name}</h3>
                            <span class="restaurant-type">${escapeHtml(r.type || '')}</span>
                            <p class="restaurant-description">${escapeHtml(r.short_description || r.description || '')}</p>
                            <div class="restaurant-meta">
                                <span>📍 ${address}</span>
                            </div>
                        </div>
                    </a>`;
            }).join('');

        } catch (err) {
            console.error('Error loading restaurants:', err);
            container.innerHTML = '<p>Ошибка при загрузке ресторанов.</p>';
        }
    }

    // Initialize on DOM ready
    document.addEventListener('DOMContentLoaded', () => {
        const cGrid = document.getElementById('cuisines-grid') || document.getElementById('cuisinesGrid');
        if (cGrid) renderCuisinesList(cGrid);

        // Populate restaurants grid on load
        const restaurantsGrid = document.getElementById('restaurants-grid') || document.getElementById('restaurantsGrid');
        if (restaurantsGrid) renderRestaurantsGrid(restaurantsGrid, null);
    });
})();
