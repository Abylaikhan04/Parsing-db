/**
 * restaurant-panel.js
 * Управление панелью деталей ресторана
 * Полная интеграция с API и картой (стиль Google Maps / 2GIS)
 */

// ========================
//  HELPERS
// ========================

/**
 * Исправляет URL изображений для локальной разработки
 * @param {string} url - URL изображения
 * @returns {string} - Исправленный URL
 */
function fixImageUrl(url) {
    if (!url) return url;
    
    // Для локальной разработки заменяем продакшен URL на localhost
    if (window.location.hostname === 'localhost' && url.startsWith('https://www.restor-one.com/')) {
        return url.replace('https://www.restor-one.com/', 'http://localhost:3000/');
    }
    
    return url;
}

// ========================
//  STATE
// ========================
let currentPanelRestaurant = null;

// ========================
//  ОТКРЫТИЕ ПАНЕЛИ
// ========================

/**
 * Открыть панель деталей ресторана
 * @param {number} restaurantId - ID ресторана
 */
async function openRestaurantPanel(restaurantId) {
    const panel = document.getElementById('restaurantPanel');
    const panelBody = document.getElementById('panelBody');
    const panelLoading = document.getElementById('panelLoading');
    
    if (!panel) {
        console.error('Restaurant panel not found');
        return;
    }

    // Показываем панель и лоадер
    panel.classList.add('open');
    panel.setAttribute('aria-hidden', 'false');
    panelBody.style.display = 'none';
    panelLoading.style.display = 'block';

    try {
        // Загружаем данные из API
        const response = await fetch(`/api/restaurant_details.php?id=${restaurantId}`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }

        // Сохраняем данные
        currentPanelRestaurant = data;

        // Заполняем панель
        populatePanelWithData(data);

        // Скрываем лоадер, показываем контент
        panelLoading.style.display = 'none';
        panelBody.style.display = 'grid';

    } catch (error) {
        console.error('Error loading restaurant details:', error);
        panelLoading.innerHTML = `
            <div style="color: var(--red); padding: 2rem; text-align: center;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">⚠️</div>
                <div>Ошибка загрузки данных</div>
                <div style="font-size: 0.85rem; color: var(--gray); margin-top: 0.5rem;">
                    ${error.message}
                </div>
                <button onclick="closeRestaurantPanel()" style="margin-top: 1rem; padding: 0.5rem 1rem; border-radius: 6px; border: 2px solid var(--red); background: transparent; color: var(--red); cursor: pointer;">
                    Закрыть
                </button>
            </div>
        `;
    }
}

/**
 * Заполнить панель данными ресторана
 * @param {Object} data - Данные из API
 */
function populatePanelWithData(data) {
    const restaurant = data.restaurant;
    const menu = data.menu || [];

    // Группируем меню по категориям
    const menuByCategory = {};
    menu.forEach(dish => {
        const category = dish.category || 'Основное меню';
        if (!menuByCategory[category]) {
            menuByCategory[category] = [];
        }
        menuByCategory[category].push(dish);
    });

    // Рассчитываем среднюю цену по меню
    const prices = menu.map(d => d.price).filter(p => p > 0);
    const avgPrice = prices.length > 0 ? prices.reduce((sum, p) => sum + p, 0) / prices.length : null;
    const dishCount = menu.length;

    // Название и мета
    document.getElementById('panelName').textContent = restaurant.name || '—';
    document.getElementById('panelType').textContent = restaurant.type || 'Ресторан';
    
    // Рейтинг с звездой
    const ratingEl = document.getElementById('panelRating');
    ratingEl.textContent = `⭐ ${restaurant.rating || '—'}`;

    // Владелец
    document.getElementById('panelOwner').textContent = restaurant.owner_name || '—';

    // Кухни (массив)
    const cuisines = Array.isArray(restaurant.cuisines) ? restaurant.cuisines : [];
    document.getElementById('panelCuisines').textContent = cuisines.length > 0 ? cuisines.join(', ') : '—';

    // Адрес
    document.getElementById('panelAddress').textContent = restaurant.address || '—';

    // Телефон
    const phoneLink = document.getElementById('panelPhone');
    if (restaurant.phone) {
        const cleanPhone = restaurant.phone.replace(/\s+/g, '');
        phoneLink.href = `tel:${cleanPhone}`;
        phoneLink.textContent = restaurant.phone;
        phoneLink.style.color = 'var(--blue)';
    } else {
        phoneLink.href = '#';
        phoneLink.textContent = '—';
        phoneLink.style.color = 'var(--gray)';
    }

    // Email
    const emailEl = document.getElementById('panelEmail');
    if (restaurant.email) {
        emailEl.innerHTML = `<a href="mailto:${restaurant.email}" style="color: var(--blue); text-decoration: none;">${restaurant.email}</a>`;
    } else {
        emailEl.textContent = '—';
    }

    // БИН
    document.getElementById('panelBin').textContent = restaurant.bin || '—';

    // Средняя цена
    const avgPriceEl = document.getElementById('panelAvgPrice');
    if (avgPrice && avgPrice > 0) {
        const priceFormatted = Math.round(avgPrice).toLocaleString('ru-RU');
        const source = restaurant.avg_price ? '(от владельца)' : '(по меню)';
        avgPriceEl.innerHTML = `<strong>${priceFormatted} ₸</strong> <span style="font-size: 0.8rem; color: var(--gray);">${source}</span>`;
    } else {
        avgPriceEl.textContent = '—';
    }

    // Количество блюд
    const menuCountRow = document.getElementById('panelMenuCountRow');
    const menuCountEl = document.getElementById('panelMenuCount');
    if (dishCount > 0) {
        menuCountRow.style.display = 'flex';
        menuCountEl.textContent = dishCount;
    } else {
        menuCountRow.style.display = 'none';
    }

    // Отображаем фото галерею
    displayPhotosGallery(restaurant.photos);

    // Отображаем главное изображение ресторана
    const mainImageEl = document.getElementById('panelMainImage');
    if (mainImageEl) {
        const imageUrl = getImageUrl(restaurant.image_url, 'restaurant');
        mainImageEl.src = imageUrl;
        mainImageEl.style.display = imageUrl.includes('data:image') ? 'none' : 'block';
    }

    // Отображаем социальные ссылки (сайт, Instagram)
    displaySocialLinks(restaurant);

    // Отображаем полное меню
    displayFullMenu(menuByCategory);

    // Кнопки действий
    setupPanelActions(restaurant);
}

/**
 * Настроить действия кнопок панели
 * @param {Object} restaurant - Данные ресторана
 */
function setupPanelActions(restaurant) {
    // Позвонить
    const callBtn = document.getElementById('panelCallBtn');
    callBtn.onclick = () => {
        if (restaurant.phone) {
            const cleanPhone = restaurant.phone.replace(/\s+/g, '');
            window.location.href = `tel:${cleanPhone}`;
        } else {
            showNotification('Телефон не указан', 'info');
        }
    };

    // Заказать (пока заглушка)
    const orderBtn = document.getElementById('panelOrderBtn');
    orderBtn.onclick = () => {
        showNotification('Функция бронирования в разработке', 'info');
    };

    // Отзывы (пока заглушка)
    const reviewsBtn = document.getElementById('panelReviewsBtn');
    reviewsBtn.onclick = () => {
        showNotification('Отзывы в разработке', 'info');
    };

    // Показать на карте
    const showOnMapBtn = document.getElementById('panelShowOnMapBtn');
    showOnMapBtn.onclick = () => {
        if (restaurant.latitude && restaurant.longitude && typeof map !== 'undefined') {
            map.setCenter({ lat: restaurant.latitude, lng: restaurant.longitude });
            map.setZoom(17);
            showNotification(`📍 ${restaurant.name}`, 'success');
        } else {
            showNotification('Координаты не указаны', 'error');
        }
    };
}

// ========================
//  ЗАКРЫТИЕ ПАНЕЛИ
// ========================

/**
 * Закрыть панель деталей ресторана
 */
function closeRestaurantPanel() {
    const panel = document.getElementById('restaurantPanel');
    if (!panel) return;

    panel.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
    currentPanelRestaurant = null;
}

// ========================
//  ОТОБРАЖЕНИЕ ФОТО
// ========================

/**
 * Отображает галерею фотографий ресторана
 * @param {string|Array} photos - Строка JSON или массив URL фото
 */
function displayPhotosGallery(photos) {
    const panelPhotos = document.getElementById('panelPhotos');
    if (!panelPhotos) return;

    let photoArray = [];
    
    // Парсим если это строка JSON
    if (typeof photos === 'string') {
        try {
            photoArray = JSON.parse(photos);
        } catch (e) {
            console.warn('Invalid photos JSON:', e);
        }
    } else if (Array.isArray(photos)) {
        photoArray = photos;
    }

    // Если есть фото - отображаем
    if (photoArray.length > 0) {
        panelPhotos.innerHTML = photoArray.map(url => `
            <img src="${fixImageUrl(url)}" alt="Фото ресторана" class="panel-photo" onerror="this.style.display='none'">
        `).join('');
        panelPhotos.style.display = 'grid';
    } else {
        panelPhotos.style.display = 'none';
    }
}

// ========================
//  ОТОБРАЖЕНИЕ СОЦИАЛЬНЫХ ССЫЛОК
// ========================

/**
 * Отображает ссылки на сайт и Instagram
 * @param {Object} restaurant - Данные ресторана
 */
function displaySocialLinks(restaurant) {
    const socialSection = document.getElementById('panelSocialSection');
    const socialLinks = document.getElementById('panelSocialLinks');
    if (!socialSection || !socialLinks) return;

    let linksHTML = '';

    // Сайт
    if (restaurant.website) {
        const url = restaurant.website.startsWith('http') ? restaurant.website : `https://${restaurant.website}`;
        linksHTML += `
            <a href="${url}" target="_blank" rel="noopener noreferrer" class="social-link">
                <span class="social-link-icon">🌐</span>
                <span class="social-link-text">Веб-сайт</span>
            </a>
        `;
    }

    // Instagram
    if (restaurant.instagram) {
        const username = restaurant.instagram.replace('@', '').replace('instagram.com/', '');
        const url = `https://instagram.com/${username}`;
        linksHTML += `
            <a href="${url}" target="_blank" rel="noopener noreferrer" class="social-link">
                <span class="social-link-icon">📸</span>
                <span class="social-link-text">Instagram</span>
            </a>
        `;
    }

    // Показываем секцию если есть ссылки
    if (linksHTML) {
        socialLinks.innerHTML = linksHTML;
        socialSection.style.display = 'block';
    } else {
        socialSection.style.display = 'none';
    }
}

// ========================
//  ОТОБРАЖЕНИЕ МЕНЮ
// ========================

/**
 * Отображает полное меню ресторана по категориям
 * @param {Object} menuByCategory - Меню сгруппированное по категориям
 */
function displayFullMenu(menuByCategory) {
    const menuSection = document.getElementById('panelMenuSection');
    const menuList = document.getElementById('panelMenuList');
    if (!menuSection || !menuList) return;

    // Если меню пустое
    if (!menuByCategory || Object.keys(menuByCategory).length === 0) {
        menuSection.style.display = 'none';
        return;
    }

    let menuHTML = '';

    // Проходим по каждой категории
    for (const [category, dishes] of Object.entries(menuByCategory)) {
        if (!dishes || dishes.length === 0) continue;

        menuHTML += `
            <div class="menu-category">
                <div class="menu-category-title">${category || 'Основное меню'}</div>
                ${dishes.map(dish => `
                    <div class="menu-item">
                        <div class="menu-item-info">
                            <div class="menu-item-name">${dish.name || 'Без названия'}</div>
                            ${dish.description ? `<div class="menu-item-desc">${dish.description}</div>` : ''}
                            ${dish.ingredients ? `<div class="menu-item-ingredients">Состав: ${dish.ingredients}</div>` : ''}
                        </div>
                        <div class="menu-item-price">${dish.price ? Math.round(dish.price).toLocaleString('ru-RU') + ' ₸' : '—'}</div>
                    </div>
                `).join('')}
            </div>
        `;
    }

    menuList.innerHTML = menuHTML;
    menuSection.style.display = 'block';
}

// ========================
//  ИНИЦИАЛИЗАЦИЯ
// ========================

// Закрытие по кнопке
document.getElementById('panelCloseBtn')?.addEventListener('click', closeRestaurantPanel);

// Закрытие по Escape
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        const panel = document.getElementById('restaurantPanel');
        if (panel && panel.classList.contains('open')) {
            closeRestaurantPanel();
        }
    }
});

// Закрытие при клике вне панели (опционально)
document.addEventListener('click', (e) => {
    const panel = document.getElementById('restaurantPanel');
    if (!panel || !panel.classList.contains('open')) return;

    // Если клик не внутри панели и не по маркеру
    if (!panel.contains(e.target) && !e.target.closest('.price-marker')) {
        // Не закрываем автоматически, чтобы не мешать работе с картой
        // Раскомментируйте следующую строку для автозакрытия:
        // closeRestaurantPanel();
    }
});

// ========================
//  УТИЛИТЫ
// ========================

/**
 * Показать уведомление (использует функцию из script.js)
 * @param {string} message - Текст уведомления
 * @param {string} type - Тип: 'success' | 'error' | 'info'
 */
function showNotification(message, type = 'info') {
    // Проверяем, есть ли функция в глобальном скоупе
    if (typeof window.showNotification === 'function') {
        window.showNotification(message, type);
    } else {
        // Fallback: простой alert
        alert(message);
    }
}

// Экспортируем функции в глобальный скоуп для использования в script.js
window.openRestaurantPanel = openRestaurantPanel;
window.closeRestaurantPanel = closeRestaurantPanel;
