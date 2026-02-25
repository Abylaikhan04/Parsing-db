// ========================
//  CONFIG
// ========================
const API_URL = 'http://localhost:3000'; // пока не используется, но оставляем
const ALMATY_CENTER = [43.2380, 76.9456];

// ========================
//  I18N (переводы)
// ========================
const translations = {
    ru: {
        'stats.total': 'Заведений',
        'stats.visible': 'На карте',
        'stats.nearest': 'Ближайший',
        'sidebar.title': '🔍 Поиск и фильтры',
        'search.placeholder': 'Название, адрес, тип кухни...',
        'search.all': 'Все',
        'search.restaurants': 'Рестораны',
        'search.dishes': 'Блюда',
        'filters.type': '🏪 Тип заведения',
        'filters.all': 'Все',
        'filters.restaurant': 'Ресторан',
        'filters.cafe': 'Кафе',
        'filters.bar': 'Бар',
        'filters.rating': '⭐ Минимальный рейтинг',
        'filters.radius': '📍 Радиус поиска',
        'filters.sort': '📊 Сортировка',
        'sort.rating': 'По рейтингу',
        'sort.distance': 'По расстоянию',
        'sort.name': 'По имени',
        'units.km': 'км',
        'loading': 'Загрузка ресторанов...',
        'buttons.location': 'Моё местоположение',
        'buttons.nearest': 'Ближайший ресторан',
        'buttons.clusters': 'Кластеры',
        'buttons.reset': 'Сбросить',
        'buttons.map': 'На карте',
        'buttons.route': 'Маршрут',
        'buttons.details': 'Подробнее',
        'buttons.showRestaurants': 'Показать рестораны',
        'notifications.loaded': 'Загружено',
        'notifications.restaurants': 'заведений',
        'notifications.error': 'Ошибка загрузки. Запустите Backend сервер!',
        'notifications.location': 'Определяем ваше местоположение...',
        'notifications.locationSuccess': 'Местоположение определено!',
        'notifications.locationError': 'Не удалось определить местоположение',
        'notifications.nearest': 'Ближайший',
        'notifications.route': 'Маршрут',
        'notifications.routeError': 'Не удалось построить маршрут',
        'notifications.needLocation': 'Сначала определите своё местоположение',
        'notifications.building': 'Строим маршрут...',
        'notifications.clusters': 'Кластеры включены',
        'notifications.clustersOff': 'Кластеры выключены',
        'notifications.reset': 'Карта сброшена',
        'dish.availableIn': 'Доступно в',
        'dish.restaurants': 'ресторанах',
        'notFound': 'Ничего не найдено'
    },
    en: {
        'stats.total': 'Places',
        'stats.visible': 'On Map',
        'stats.nearest': 'Nearest',
        'sidebar.title': '🔍 Search & Filters',
        'search.placeholder': 'Name, address, cuisine type...',
        'search.all': 'All',
        'search.restaurants': 'Restaurants',
        'search.dishes': 'Dishes',
        'filters.type': '🏪 Place Type',
        'filters.all': 'All',
        'filters.restaurant': 'Restaurant',
        'filters.cafe': 'Cafe',
        'filters.bar': 'Bar',
        'filters.rating': '⭐ Minimum Rating',
        'filters.radius': '📍 Search Radius',
        'filters.sort': '📊 Sort',
        'sort.rating': 'By Rating',
        'sort.distance': 'By Distance',
        'sort.name': 'By Name',
        'units.km': 'km',
        'loading': 'Loading restaurants...',
        'buttons.location': 'My Location',
        'buttons.nearest': 'Nearest Restaurant',
        'buttons.clusters': 'Clusters',
        'buttons.reset': 'Reset',
        'buttons.map': 'On Map',
        'buttons.route': 'Route',
        'buttons.details': 'Details',
        'buttons.showRestaurants': 'Show Restaurants',
        'notifications.loaded': 'Loaded',
        'notifications.restaurants': 'places',
        'notifications.error': 'Loading error. Start Backend server!',
        'notifications.location': 'Getting your location...',
        'notifications.locationSuccess': 'Location found!',
        'notifications.locationError': 'Could not get location',
        'notifications.nearest': 'Nearest',
        'notifications.route': 'Route',
        'notifications.routeError': 'Could not build route',
        'notifications.needLocation': 'Please enable location first',
        'notifications.building': 'Building route...',
        'notifications.clusters': 'Clusters enabled',
        'notifications.clustersOff': 'Clusters disabled',
        'notifications.reset': 'Map reset',
        'dish.availableIn': 'Available in',
        'dish.restaurants': 'restaurants',
        'notFound': 'Nothing found'
    },
    kz: {
        'stats.total': 'Мекемелер',
        'stats.visible': 'Картада',
        'stats.nearest': 'Жақын',
        'sidebar.title': '🔍 Іздеу және сүзгілер',
        'search.placeholder': 'Атауы, мекенжайы, ас түрі...',
        'search.all': 'Барлығы',
        'search.restaurants': 'Мейрамханалар',
        'search.dishes': 'Тағамдар',
        'filters.type': '🏪 Мекеме түрі',
        'filters.all': 'Барлығы',
        'filters.restaurant': 'Мейрамхана',
        'filters.cafe': 'Кафе',
        'filters.bar': 'Бар',
        'filters.rating': '⭐ Ең төменгі рейтинг',
        'filters.radius': '📍 Іздеу радиусы',
        'filters.sort': '📊 Сұрыптау',
        'sort.rating': 'Рейтинг бойынша',
        'sort.distance': 'Қашықтық бойынша',
        'sort.name': 'Атау бойынша',
        'units.km': 'км',
        'loading': 'Мейрамханалар жүктелуде...',
        'buttons.location': 'Менің орным',
        'buttons.nearest': 'Жақын мейрамхана',
        'buttons.clusters': 'Кластерлер',
        'buttons.reset': 'Тастау',
        'buttons.map': 'Картада',
        'buttons.route': 'Бағыт',
        'buttons.details': 'Толығырақ',
        'buttons.showRestaurants': 'Мейрамханаларды көрсету',
        'notifications.loaded': 'Жүктелді',
        'notifications.restaurants': 'мекеме',
        'notifications.error': 'Жүктеу қатесі. Backend серверін іске қосыңыз!',
        'notifications.location': 'Орныңызды анықтауда...',
        'notifications.locationSuccess': 'Орын анықталды!',
        'notifications.locationError': 'Орынды анықтау мүмкін емес',
        'notifications.nearest': 'Жақын',
        'notifications.route': 'Бағыт',
        'notifications.routeError': 'Бағытты құру мүмкін емес',
        'notifications.needLocation': 'Алдымен орныңызды анықтаңыз',
        'notifications.building': 'Бағыт құрылуда...',
        'notifications.clusters': 'Кластерлер қосылды',
        'notifications.clustersOff': 'Кластерлер өшірілді',
        'notifications.reset': 'Карта тасталды',
        'dish.availableIn': 'Қолжетімді',
        'dish.restaurants': 'мейрамханада',
        'notFound': 'Ештеңе табылмады'
    }
};

let currentLanguage = 'ru';

function t(key) {
    return translations[currentLanguage]?.[key] || key;
}

function changeLanguage(lang) {
    currentLanguage = lang;
    localStorage.setItem('language', lang);

    // Update legacy buttons if they exist
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.toggle('active', btn.textContent.toLowerCase() === lang);
    });

    // Update new select if present
    const sel = document.getElementById('languageSelector');
    if (sel && sel.value !== lang) sel.value = lang;

    updateTranslations();
}

function updateTranslations() {
    const langObj = translations[currentLanguage];
    if (!langObj) return;

    // текст
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (langObj[key]) el.textContent = langObj[key];
    });

    // placeholder
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
        const key = el.getAttribute('data-i18n-placeholder');
        if (langObj[key]) el.placeholder = langObj[key];
    });

    // title
    document.querySelectorAll('[data-i18n-title]').forEach(el => {
        const key = el.getAttribute('data-i18n-title');
        if (langObj[key]) el.title = langObj[key];
    });

    // перерисовать список, если есть данные
    if (allRestaurants.length > 0 || foundDishes.length > 0) {
        displayResults();
    }
}

// ========================
//  STATE
// ========================

let map;
let markers = [];
let userLocation = null;      // координаты пользователя
let currentRestaurant = null; // выбранный ресторан

let allRestaurants = [];
let allDishes = [];
let filteredRestaurants = [];
let foundDishes = [];
let restaurantsCache = {}; // Кэш для быстрого доступа к данным ресторанов по ID

// Пагинация результатов блюд (+20 при скролле)
const DISHES_PER_PAGE = 20;

// Режим "Все": блюда ищем локально по allDishes и показываем порциями
let allModeDishMatches = [];
let allModeDishesLimit = DISHES_PER_PAGE;
let allModeDishesLoadTs = 0;

// Режим "Блюда": рестораны с блюдами подгружаем по page/per_page
let dishesSearchPage = 1;
let dishesHasMoreRestaurants = false;
let dishesIsLoadingMore = false;
let dishesLastQuery = '';
let dishesTotalRestaurants = 0;

// Режим "Все": серверный поиск по блюдам (рестораны, где есть найденные блюда)
let allModeRestaurantsMatches = [];
let allModeRestaurantsPage = 1;
let allModeRestaurantsHasMore = false;
let allModeRestaurantsIsLoading = false;
let allModeRestaurantsTotal = 0;
let allModeLastQuery = '';
let allModeDishIndex = new Map(); // dishId -> {id,name,category,price,image_url, restaurantIds:Set}

let activeDishId = null; // блюдо, для которого показываем цену на карте

// Пагинация (API-based)
let currentPage = 1;
let isLoadingMore = false;
let hasMoreRestaurants = true;
const RESTAURANTS_PER_PAGE = 20;

let userMarker = null;
let selectedRestaurant = null;
let selectedDish = null;

let infoWindow = null;
let directionsService = null;
let directionsRenderer = null;
let routeLine = null; // fallback-прямая линия, если Directions API не ответил
let useClusters = false;

// Новые переменные для маршрутов
let currentBusPolylines = [];
let currentRouteMode = 'driving'; // driving, walking, transit

let currentUserRestaurantId = null; // ID ресторана текущего пользователя

// ИЗБРАННОЕ
let favoriteRestaurantIds = new Set();

// ========================
//  FAVORITES (избранное)
// ========================

// Проверка авторизации пользователя
function isUserLoggedIn() {
    try {
        const currentUser = localStorage.getItem('restor1_currentUser');
        if (!currentUser) return false;
        
        const user = JSON.parse(currentUser);
        // Проверяем что есть userId или id пользователя
        return !!(user && (user.userId || user.id || user.user_id));
    } catch (e) {
        console.error('Error checking user login:', e);
        return false;
    }
}

async function loadFavorites() {
    try {
        const res = await fetch('/api/favorites_list.php', {
            credentials: 'include'
        });

        if (!res.ok) {
            // гость или ошибка — пустое множество
            favoriteRestaurantIds = new Set();
        } else {
            const data = await res.json();
            favoriteRestaurantIds = new Set(data.restaurant_ids || []);
        }
    } catch (err) {
        console.error('Ошибка загрузки избранного:', err);
        favoriteRestaurantIds = new Set();
    }
}

function isRestaurantFavorite(restaurantId) {
    return favoriteRestaurantIds.has(Number(restaurantId));
}

async function toggleFavorite(restaurantId) {
    restaurantId = Number(restaurantId);
    
    // Проверяем авторизацию ДО отправки запроса
    if (!isUserLoggedIn()) {
        showNotification('Пожалуйста, войдите в систему, чтобы добавить в избранное', 'info');
        return;
    }
    
    try {
        const res = await fetch('/api/favorites_toggle.php', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ restaurant_id: restaurantId })
        });

        if (res.status === 401) {
            // Если сервер вернул 401, очищаем localStorage
            localStorage.removeItem('restor1_currentUser');
            showNotification('Пожалуйста, войдите в систему, чтобы добавить в избранное', 'info');
            return;
        }

        if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
        }

        const data = await res.json();
        if (data.status === 'added') {
            favoriteRestaurantIds.add(restaurantId);
            showNotification('Добавлено в избранное', 'success');
        } else if (data.status === 'removed') {
            favoriteRestaurantIds.delete(restaurantId);
            showNotification('Удалено из избранного', 'info');
        }

        // обновляем UI (карточки + панель)
        displayResults();
        updatePanelFavoriteButton(restaurantId);

    } catch (err) {
        console.error('Ошибка изменения избранного:', err);
        showNotification('Ошибка работы с избранным', 'error');
    }
}

// сделаем функции доступными из другого файла (restaurant-panel.js)
window.toggleFavorite = toggleFavorite;
window.isRestaurantFavorite = isRestaurantFavorite;
window.isUserLoggedIn = isUserLoggedIn;

// Обновляет состояние кнопки избранного в панели ресторана, если кнопка присутствует
function updatePanelFavoriteButton(restaurantId) {
    try {
        const panel = document.getElementById('restaurantPanel');
        if (!panel) return;

        // возможные селекторы для кнопки в панели (поддерживаем несколько вариантов)
        const btn = document.getElementById('panelFavBtn') || panel.querySelector('.panel-fav-btn') || panel.querySelector('.fav-btn[data-panel]');
        if (!btn) return;

        const isFav = isRestaurantFavorite(restaurantId);
        btn.classList.toggle('active-fav', !!isFav);
        btn.title = isFav ? 'Убрать из избранного' : 'В избранное';
    } catch (e) {
        console.warn('updatePanelFavoriteButton error', e);
    }
}

window.updatePanelFavoriteButton = updatePanelFavoriteButton;

// ========================
//  MOBILE OVERLAY (SEARCH + ACTIONS)
// ========================

function openFilters() {
    try {
        toggleFiltersInline();
    } catch (e) {
        console.warn('openFilters error', e);
    }
}

let _filtersDrawerRestore = null;
let _filtersDraft = null;
let _filtersDraftWH = null;
let _filtersDrawerDidApply = false;

function _isFiltersDrawerOpen() {
    const drawer = document.getElementById('filtersDrawer');
    const inline = document.getElementById('filtersInline');
    const drawerOpen = !!(drawer && !drawer.hidden && drawer.classList.contains('open'));
    const inlineOpen = !!(inline && !inline.hidden && inline.classList.contains('open'));
    return drawerOpen || inlineOpen;
}

function _getFiltersTarget() {
    return _isFiltersDrawerOpen() && _filtersDraft ? _filtersDraft : filters;
}

function _getWorkingHoursTarget() {
    return _isFiltersDrawerOpen() && _filtersDraftWH ? _filtersDraftWH : {
        mode: workingHoursMode,
        days: [...selectedDays],
        timeFrom: selectedTimeFrom,
        timeTo: selectedTimeTo
    };
}

function _syncFiltersUIFromState(stateFilters, stateWH) {
    try {
        // Type buttons
        document.querySelectorAll('[data-type]').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.type === String(stateFilters.type));
        });

        // Rating
        const ratingEl = document.getElementById('ratingSlider');
        const ratingVal = document.getElementById('ratingValue');
        if (ratingEl) ratingEl.value = String(stateFilters.minRating || 0);
        if (ratingVal) ratingVal.textContent = Number(stateFilters.minRating || 0).toFixed(1);
        if (ratingEl) updateRangeFill(ratingEl);

        // Radius
        const radiusEl = document.getElementById('radiusSlider');
        const radiusVal = document.getElementById('radiusValue');
        if (radiusEl) radiusEl.value = String(stateFilters.maxRadius || 20);
        if (radiusVal) radiusVal.textContent = String(stateFilters.maxRadius || 20);
        if (radiusEl) updateRangeFill(radiusEl);

        // Price
        const priceEl = document.getElementById('priceSlider');
        const priceVal = document.getElementById('priceValue');
        if (priceEl) priceEl.value = String(stateFilters.minPrice || 0);
        if (priceVal) priceVal.textContent = Number(stateFilters.minPrice || 0).toLocaleString('ru-RU') + ' ₸';
        if (priceEl) updateRangeFill(priceEl);

        // Working hours
        const mode = stateWH?.mode || 'any';
        // buttons
        const whBtns = document.querySelectorAll('.working-hours-filter .filter-btn');
        whBtns.forEach(btn => btn.classList.remove('active'));
        // Map by label text (simple + robust for current markup)
        whBtns.forEach(btn => {
            const txt = (btn.textContent || '').trim().toLowerCase();
            if (mode === 'any' && txt.includes('неваж')) btn.classList.add('active');
            if (mode === 'now' && txt.includes('открыто')) btn.classList.add('active');
            if (mode === '24h' && txt.includes('круглосуточ')) btn.classList.add('active');
            if (mode === 'custom' && txt.includes('рабоч')) btn.classList.add('active');
        });

        const customDiv = document.getElementById('customWorkingHours');
        if (customDiv) customDiv.style.display = mode === 'custom' ? 'block' : 'none';

        const days = Array.isArray(stateWH?.days) ? stateWH.days : [];
        document.querySelectorAll('.day-btn').forEach(btn => {
            btn.classList.toggle('active', days.includes(btn.dataset.day));
        });

        const timeFromEl = document.getElementById('timeFrom');
        const timeToEl = document.getElementById('timeTo');
        if (timeFromEl && stateWH?.timeFrom) timeFromEl.value = stateWH.timeFrom;
        if (timeToEl && stateWH?.timeTo) timeToEl.value = stateWH.timeTo;
    } catch (e) {
        console.warn('_syncFiltersUIFromState error', e);
    }
}

function _beginFiltersDraft() {
    _filtersDrawerDidApply = false;
    _filtersDraft = {
        search: filters.search,
        searchType: filters.searchType,
        type: filters.type,
        minRating: filters.minRating,
        maxRadius: filters.maxRadius,
        minPrice: filters.minPrice,
        sortBy: filters.sortBy
    };
    _filtersDraftWH = {
        mode: workingHoursMode,
        days: [...selectedDays],
        timeFrom: selectedTimeFrom,
        timeTo: selectedTimeTo
    };
    _syncFiltersUIFromState(_filtersDraft, _filtersDraftWH);
}

function _discardFiltersDraft() {
    _filtersDraft = null;
    _filtersDraftWH = null;
    _filtersDrawerDidApply = false;
    _syncFiltersUIFromState(filters, {
        mode: workingHoursMode,
        days: [...selectedDays],
        timeFrom: selectedTimeFrom,
        timeTo: selectedTimeTo
    });
}

function applyFiltersDraft() {
    if (!_filtersDraft) return;

    // commit filters
    filters.type = _filtersDraft.type;
    filters.minRating = _filtersDraft.minRating;
    filters.maxRadius = _filtersDraft.maxRadius;
    filters.minPrice = _filtersDraft.minPrice;
    filters.sortBy = _filtersDraft.sortBy;

    // commit working hours
    if (_filtersDraftWH) {
        workingHoursMode = _filtersDraftWH.mode || 'any';
        selectedDays = Array.isArray(_filtersDraftWH.days) ? [..._filtersDraftWH.days] : [];
        selectedTimeFrom = _filtersDraftWH.timeFrom || '00:00';
        selectedTimeTo = _filtersDraftWH.timeTo || '23:59';
    }

    _filtersDrawerDidApply = true;
    applyFilters();
    closeFiltersUI();
}

function _isFiltersInlineOpen() {
    const inline = document.getElementById('filtersInline');
    return !!(inline && !inline.hidden && inline.classList.contains('open'));
}

function openFiltersInline() {
    const inline = document.getElementById('filtersInline');
    const inlineBody = document.getElementById('filtersInlineBody');
    const filtersSection = document.querySelector('.filters-section');
    if (!inline || !inlineBody || !filtersSection) return;

    if (!inlineBody.contains(filtersSection)) {
        if (!_filtersDrawerRestore) {
            _filtersDrawerRestore = {
                node: filtersSection,
                parent: filtersSection.parentNode,
                next: filtersSection.nextSibling
            };
        }
        inlineBody.appendChild(filtersSection);
    }

    _beginFiltersDraft();

    inline.hidden = false;
    inline.setAttribute('aria-hidden', 'false');
    requestAnimationFrame(() => {
        inline.classList.add('open');
        // Ensure restaurants remain visible below the expanded panel (desktop sidebar case)
        requestAnimationFrame(() => {
            try {
                const sidebarInner = document.querySelector('.sidebar-inner');
                const sidebarHeader = document.querySelector('.sidebar-header');
                const resultsSection = document.getElementById('resultsSection');
                if (!sidebarInner || !sidebarHeader || !resultsSection) return;

                // Only adjust when search UI is inside the sidebar header (not moved to map overlay)
                const searchTypeContainer = document.querySelector('.search-type-container');
                const searchIsInSidebar = !!(searchTypeContainer && sidebarHeader.contains(searchTypeContainer));
                if (!searchIsInSidebar) return;

                const targetTop = Math.max(0, resultsSection.offsetTop - sidebarHeader.offsetHeight);
                // If results are currently covered, scroll them into view
                if (sidebarInner.scrollTop < targetTop) {
                    sidebarInner.scrollTo({ top: targetTop, behavior: 'smooth' });
                }
            } catch (e) {
                console.warn('openFiltersInline scroll adjust error', e);
            }
        });
    });
}

function closeFiltersInline() {
    const inline = document.getElementById('filtersInline');
    if (!inline || inline.hidden) return;

    inline.classList.remove('open');
    inline.setAttribute('aria-hidden', 'true');

    const finish = () => {
        inline.hidden = true;

        // restore filters section back to original place
        if (_filtersDrawerRestore && _filtersDrawerRestore.node && _filtersDrawerRestore.parent) {
            const { node, parent, next } = _filtersDrawerRestore;
            try {
                if (next && parent.contains(next)) {
                    parent.insertBefore(node, next);
                } else {
                    parent.appendChild(node);
                }
            } catch (_) {
                // ignore
            }
        }

        inline.removeEventListener('transitionend', finish);

        if (!_filtersDrawerDidApply) {
            _discardFiltersDraft();
        } else {
            _filtersDraft = null;
            _filtersDraftWH = null;
            _filtersDrawerDidApply = false;
        }
    };

    inline.addEventListener('transitionend', finish);
}

function closeFiltersUI() {
    if (_isFiltersInlineOpen()) {
        closeFiltersInline();
        return;
    }

    // fallback: keep old drawer close in case it was opened elsewhere
    const drawer = document.getElementById('filtersDrawer');
    if (drawer && !drawer.hidden) {
        closeFiltersDrawer();
    }
}

function toggleFiltersInline() {
    if (_isFiltersInlineOpen()) {
        closeFiltersInline();
    } else {
        openFiltersInline();
    }
}

function openFiltersDrawer() {
    const drawer = document.getElementById('filtersDrawer');
    const drawerBody = document.getElementById('filtersDrawerBody');
    const backdrop = document.getElementById('filtersBackdrop');
    const filtersSection = document.querySelector('.filters-section');

    if (!drawer || !drawerBody || !backdrop || !filtersSection) return;

    if (!_filtersDrawerRestore) {
        _filtersDrawerRestore = {
            node: filtersSection,
            parent: filtersSection.parentNode,
            next: filtersSection.nextSibling
        };
    }

    if (!drawerBody.contains(filtersSection)) {
        drawerBody.appendChild(filtersSection);
    }

    _beginFiltersDraft();

    backdrop.hidden = false;
    drawer.hidden = false;
    document.body.classList.add('filters-open');

    requestAnimationFrame(() => {
        backdrop.classList.add('open');
        drawer.classList.add('open');
        drawer.setAttribute('aria-hidden', 'false');
    });
}

function closeFiltersDrawer() {
    const drawer = document.getElementById('filtersDrawer');
    const backdrop = document.getElementById('filtersBackdrop');
    if (!drawer || !backdrop) return;

    drawer.classList.remove('open');
    backdrop.classList.remove('open');
    drawer.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('filters-open');

    const finish = () => {
        drawer.hidden = true;
        backdrop.hidden = true;

        // restore filters section back to sidebar
        if (_filtersDrawerRestore && _filtersDrawerRestore.node && _filtersDrawerRestore.parent) {
            const { node, parent, next } = _filtersDrawerRestore;
            try {
                if (next && parent.contains(next)) {
                    parent.insertBefore(node, next);
                } else {
                    parent.appendChild(node);
                }
            } catch (_) {
                // ignore
            }
        }

        drawer.removeEventListener('transitionend', finish);

        if (!_filtersDrawerDidApply) {
            _discardFiltersDraft();
        } else {
            // keep UI as-is (already committed)
            _filtersDraft = null;
            _filtersDraftWH = null;
            _filtersDrawerDidApply = false;
        }
    };

    drawer.addEventListener('transitionend', finish);
}

function mountMapOverlay() {
    const isMobile = window.matchMedia('(max-width: 767px)').matches;
    const overlay = document.getElementById('mapOverlay');
    const slot = document.getElementById('overlaySearchSlot');
    if (!overlay || !slot) return;

    const sidebarHeader = document.querySelector('.sidebar-header');
    const searchContainer = document.querySelector('.sidebar .search-container');
    const searchTypeContainer = document.querySelector('.sidebar .search-type-container');

    if (isMobile) {
        // Move existing search UI into overlay slot
        if (searchContainer && !slot.contains(searchContainer)) {
            slot.appendChild(searchContainer);
        }
        if (searchTypeContainer && !slot.contains(searchTypeContainer)) {
            slot.appendChild(searchTypeContainer);
        }
        overlay.style.display = 'flex';
        updateOverlayHeightVar();
    } else {
        // Restore search UI back to sidebar header
        if (searchContainer && sidebarHeader && !sidebarHeader.contains(searchContainer)) {
            sidebarHeader.appendChild(searchContainer);
        }
        if (searchTypeContainer && sidebarHeader && !sidebarHeader.contains(searchTypeContainer)) {
            sidebarHeader.appendChild(searchTypeContainer);
        }
        overlay.style.display = 'none';
        updateOverlayHeightVar();
    }
}

// Debounced resize handler for overlay mounting
let _overlayResizeTimer = null;
window.addEventListener('resize', () => {
    clearTimeout(_overlayResizeTimer);
    _overlayResizeTimer = setTimeout(mountMapOverlay, 150);
});

document.addEventListener('DOMContentLoaded', () => {
    // language init
    const savedLang = localStorage.getItem('language');
    if (savedLang) currentLanguage = savedLang;
    const langSel = document.getElementById('languageSelector');
    if (langSel) {
        langSel.value = currentLanguage;
        langSel.addEventListener('change', (e) => changeLanguage(e.target.value));
    }
    updateTranslations();

    mountMapOverlay();
    initBottomNav();
    setViewportVars();

    // Filters interactions
    const inlineApplyBtn = document.getElementById('filtersInlineApplyBtn');
    if (inlineApplyBtn) inlineApplyBtn.addEventListener('click', applyFiltersDraft);

    // Keep old drawer wiring (safe fallback)
    const backdrop = document.getElementById('filtersBackdrop');
    const closeBtn = document.getElementById('filtersDrawerClose');
    const applyBtn = document.getElementById('filtersApplyBtn');
    if (backdrop) backdrop.addEventListener('click', closeFiltersDrawer);
    if (closeBtn) closeBtn.addEventListener('click', closeFiltersDrawer);
    if (applyBtn) applyBtn.addEventListener('click', applyFiltersDraft);

    document.addEventListener('keydown', (e) => {
        if (e.key !== 'Escape') return;
        closeFiltersUI();
    });
});

// Close drawer only when crossing the mobile breakpoint
let _filtersLastIsMobile = window.matchMedia('(max-width: 767px)').matches;
window.addEventListener('resize', () => {
    const isMobile = window.matchMedia('(max-width: 767px)').matches;
    const drawer = document.getElementById('filtersDrawer');
    if (_filtersLastIsMobile !== isMobile && drawer && !drawer.hidden) {
        closeFiltersDrawer();
    }
    _filtersLastIsMobile = isMobile;
});

// ========================
//  ФИЛЬТРЫ
// ========================

const filters = {
    search: '',
    searchType: 'all', // 'all' | 'restaurants' | 'dishes'
    type: 'all',
    minRating: 0,
    maxRadius: 20,
    minPrice: 0,
    sortBy: 'rating'
};

// Переменные для хранения результатов поиска блюд с ресторанами
let restaurantsWithDishes = []; // Результат нового API search_dishes_with_restaurants.php
let originalRestaurantsWithDishes = []; // Исходные результаты поиска блюд (до применения фильтров)

// ========================
//  DATA LOAD
// ========================

// Получить ID ресторана текущего пользователя из localStorage
function getCurrentUserRestaurantId() {
    try {
        const currentUser = localStorage.getItem('restor1_currentUser');
        if (currentUser) {
            const user = JSON.parse(currentUser);
            return user.restaurant_id || user.restaurantId || null;
        }
    } catch (e) {
        console.error('Error getting current user restaurant ID:', e);
    }
    return null;
}

// Загрузка данных ресторана по ID (с кэшированием)
async function loadRestaurantById(restaurantId) {
    // Проверяем кэш
    if (restaurantsCache[restaurantId]) {
        return restaurantsCache[restaurantId];
    }
    
    // Проверяем в загруженных ресторанах
    const existing = allRestaurants.find(r => r.id === restaurantId);
    if (existing) {
        restaurantsCache[restaurantId] = existing;
        return existing;
    }
    
    // Загружаем с сервера
    try {
        const response = await fetch(`/api/restaurants.php?id=${restaurantId}`, {
            credentials: 'include'
        });
        
        if (!response.ok) {
            console.error(`Failed to load restaurant ${restaurantId}`);
            return null;
        }
        
        const restaurant = await response.json();
        
        if (restaurant && restaurant.id) {
            const processedRestaurant = {
                ...restaurant,
                id: Number(restaurant.id),
                latitude: restaurant.latitude !== null ? parseFloat(restaurant.latitude) : null,
                longitude: restaurant.longitude !== null ? parseFloat(restaurant.longitude) : null,
                rating: restaurant.rating !== null ? parseFloat(restaurant.rating) : 0
            };
            
            // Сохраняем в кэш
            restaurantsCache[restaurantId] = processedRestaurant;
            return processedRestaurant;
        }
    } catch (e) {
        console.error(`Error loading restaurant ${restaurantId}:`, e);
    }
    
    return null;
}

// Загрузка ВСЕХ блюд из базы с пагинацией
async function loadAllDishes() {
    console.log('Loading all dishes from database...');
    showNotification('Загрузка блюд...', 'info');
    allDishes = [];
    let page = 1;
    let hasMore = true;
    const maxPages = 10; // Ограничение для защиты от бесконечного цикла
    const timeout = 5000; // 5 секунд таймаут для каждого запроса
    
    while (hasMore && page <= maxPages) {
        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), timeout);
            
            const response = await fetch(`/api/dishes.php?page=${page}&per_page=1000`, {
                credentials: 'include',
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            
            if (!response.ok) {
                let body = '';
                try {
                    body = await response.text();
                } catch {}
                console.error('Failed to load dishes, page:', page, 'status:', response.status, 'body:', body.slice(0, 800));
                break;
            }

            const responseClone = response.clone();
            let json;
            try {
                json = await response.json();
            } catch (e) {
                let body = '';
                try {
                    body = await responseClone.text();
                } catch {}
                console.error('Failed to parse dishes JSON, page:', page, e, 'body:', body.slice(0, 800));
                break;
            }
            const dishesArray = json.data || json;
            
            if (!Array.isArray(dishesArray)) {
                console.error('Invalid dishes data format:', json);
                break;
            }
            
            const processedDishes = dishesArray.map(d => {
                let id = Number(d.id);
                let price = d.price !== null ? Number(d.price) : 0;

                // ingredients
                let ingredients = d.ingredients;
                if (typeof ingredients === 'string') {
                    const trimmed = ingredients.trim();
                    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
                        try {
                            ingredients = JSON.parse(trimmed);
                        } catch {
                            ingredients = trimmed.split(',').map(s => s.trim()).filter(Boolean);
                        }
                    } else {
                        ingredients = trimmed.split(',').map(s => s.trim()).filter(Boolean);
                    }
                }
                if (!Array.isArray(ingredients)) ingredients = [];

                // restaurants
                let restaurants = d.restaurants;
                if (typeof restaurants === 'string') {
                    const trimmed = restaurants.trim();
                    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
                        try {
                            restaurants = JSON.parse(trimmed);
                        } catch {
                            restaurants = trimmed.split(',').map(x => Number(x.trim())).filter(Boolean);
                        }
                    } else if (trimmed.length > 0) {
                        restaurants = trimmed.split(',').map(x => Number(x.trim())).filter(Boolean);
                    } else {
                        restaurants = [];
                    }
                }
                if (!Array.isArray(restaurants)) restaurants = [];

                return {
                    ...d,
                    id,
                    price,
                    ingredients,
                    restaurants
                };
            });
            
            allDishes = [...allDishes, ...processedDishes];
            
            hasMore = json.pagination && json.pagination.has_more;
            page++;
            
            console.log(`Loaded ${processedDishes.length} dishes, page ${page - 1}, total: ${allDishes.length}`);
            
        } catch (e) {
            if (e.name === 'AbortError') {
                console.error(`Timeout loading dishes page ${page}`);
            } else {
                console.error('Error loading dishes page', page, e);
            }
            break;
        }
    }
    
    if (page > maxPages) {
        console.warn(`Reached max pages limit (${maxPages}), stopping dish loading`);
    }
    
    console.log(`All dishes loaded: ${allDishes.length} total`);
    showNotification(`Загружено ${allDishes.length} блюд`, 'success');
}

async function loadRestaurants() {
    // Сброс при первой загрузке
    if (currentPage === 1) {
        allRestaurants = [];
        showLoading(true);
    }
    
    console.log('loadRestaurants called, page:', currentPage, 'isLoadingMore:', isLoadingMore, 'hasMoreRestaurants:', hasMoreRestaurants);
    
    if (isLoadingMore || !hasMoreRestaurants) {
        console.log('Exiting early - isLoadingMore:', isLoadingMore, 'hasMoreRestaurants:', hasMoreRestaurants);
        return;
    }
    
    isLoadingMore = true;
    
    try {
        // Загружаем избранное (только при первой загрузке)
        if (currentPage === 1) {
            await loadFavorites();
            currentUserRestaurantId = getCurrentUserRestaurantId();
        }

        // Рестораны с пагинацией
        const searchParam = filters.search && filters.searchType !== 'dishes' 
            ? `&search=${encodeURIComponent(filters.search)}` 
            : '';
        const restaurantsResponse = await fetch(`/api/restaurants.php?page=${currentPage}&per_page=${RESTAURANTS_PER_PAGE}${searchParam}`, {
            credentials: 'include'
        });
        
        if (!restaurantsResponse.ok) {
            const errorData = await restaurantsResponse.json().catch(() => ({}));
            console.error('API Error:', errorData);
            throw new Error('Failed to load restaurants data: ' + (errorData.message || restaurantsResponse.statusText));
        }

        const restaurantsData = await restaurantsResponse.json();
        const restaurantsJson = restaurantsData.data || [];
        const pagination = restaurantsData.pagination || {};
        
        console.log('API Response:', {
            page: pagination.page,
            per_page: pagination.per_page,
            total: pagination.total,
            has_more: pagination.has_more,
            received: restaurantsJson.length
        });
        
        hasMoreRestaurants = pagination.has_more || false;
        console.log('hasMoreRestaurants set to:', hasMoreRestaurants);

        const newRestaurants = restaurantsJson.map(r => {
            const avgManual =
                r.avg_price !== undefined && r.avg_price !== null
                    ? Number(r.avg_price)
                    : null;

            return {
                ...r,
                id: Number(r.id),
                latitude: r.latitude !== null ? parseFloat(r.latitude) : null,
                longitude: r.longitude !== null ? parseFloat(r.longitude) : null,
                rating: r.rating !== null ? parseFloat(r.rating) : 0,
                avgPriceManual: !isNaN(avgManual) ? avgManual : null
            };
        });
        
        allRestaurants = [...allRestaurants, ...newRestaurants];
        
        // Обновляем кэш ресторанов
        newRestaurants.forEach(r => {
            restaurantsCache[r.id] = r;
        });

        // Блюда (загружаем ВСЕ блюда из базы при первой загрузке)
        if (currentPage === 1) {
            await loadAllDishes();
        }

        // После загрузки блюд — посчитаем справочную среднюю цену для каждого ресторана
        allRestaurants = allRestaurants.map(r => {
            try {
                const restaurantDishes = allDishes.filter(d => Array.isArray(d.restaurants) && d.restaurants.includes(r.id));
                const dishPrices = restaurantDishes.map(d => d.price).filter(p => typeof p === 'number' && p > 0);
                const avgCalculated = dishPrices.length > 0 ? Math.round(dishPrices.reduce((s,p) => s + p, 0) / dishPrices.length) : null;
                const avgManual = typeof r.avgPriceManual === 'number' ? r.avgPriceManual : null;
                // avgForFilter будет использоваться при фильтрации по цене
                return {
                    ...r,
                    avgForFilter: avgManual !== null ? avgManual : (avgCalculated !== null ? avgCalculated : null)
                };
            } catch (e) {
                return { ...r, avgForFilter: null };
            }
        });

        filteredRestaurants = [...allRestaurants];

        if (currentPage === 1) {
            updateStats();
            applyFilters();
        } else {
            // При подгрузке обновляем статистику и список
            updateStats();
            applyFilters();
        }

        showNotification(
            `${t('notifications.loaded')} ${allRestaurants.length} ${t('notifications.restaurants')}`,
            'success'
        );
    } catch (e) {
        console.error('Error loading data:', e);
        showNotification(t('notifications.error'), 'error');
    } finally {
        isLoadingMore = false;
        if (currentPage === 1) {
            showLoading(false);
        }
    }
}

// ========================
//  MARKERS
// ========================

function getRatingColor(rating) {
    if (rating >= 4.8) return 'green';
    if (rating >= 4.5) return 'blue';
    if (rating >= 4.0) return 'orange';
    return 'red';
}

// ==== OverlayView для ценового маркера ====
function PriceOverlay(position, restaurant, htmlContent, color, popupContent) {
    this.position = position;             // google.maps.LatLng
    this.restaurant = restaurant;         // объект ресторана
    this.htmlContent = htmlContent;       // HTML внутри таблетки
    this.color = color;                   // 'green' | 'blue' | ...
    this.popupContent = popupContent;     // HTML для InfoWindow
    this.div = null;
}

PriceOverlay.prototype.onAdd = function () {
    const div = document.createElement('div');
    div.className = 'price-marker price-marker--' + this.color;
    div.innerHTML = this.htmlContent;

    this.div = div;

    const panes = this.getPanes();
    panes.overlayMouseTarget.appendChild(div);

    const self = this;
    div.addEventListener('click', function (e) {
        e.stopPropagation();
        // подсветим карточку
        highlightRestaurantCard(self.restaurant.id);

        // откроем попап
        if (infoWindow) {
            infoWindow.setContent(self.popupContent);
            infoWindow.setPosition(self.position);
            infoWindow.open({
                map: self.getMap()
            });
        }
    });
};

PriceOverlay.prototype.draw = function () {
    if (!this.div) return;
    const overlayProjection = this.getProjection();
    const point = overlayProjection.fromLatLngToDivPixel(this.position);
    if (point) {
        this.div.style.left = point.x + 'px';
        this.div.style.top = point.y + 'px';
    }
};

PriceOverlay.prototype.onRemove = function () {
    if (this.div && this.div.parentNode) {
        this.div.parentNode.removeChild(this.div);
    }
    this.div = null;
};

function createMarker(restaurant, color) {
    // Проверяем наличие координат - если нет, не создаем маркер
    if (!restaurant.latitude || !restaurant.longitude) {
        console.warn(`Restaurant "${restaurant.name}" (ID: ${restaurant.id}) has no coordinates, skipping marker`);
        return null;
    }

    const positionLatLng = new google.maps.LatLng(
        restaurant.latitude,
        restaurant.longitude
    );

    // --- 1. Все блюда этого ресторана ---
    const restaurantDishes = allDishes.filter(
        d => Array.isArray(d.restaurants) && d.restaurants.includes(restaurant.id)
    );

    const dishPrices = restaurantDishes
        .map(d => d.price)
        .filter(p => typeof p === 'number' && p > 0);

    // расчётная средняя по меню
    const avgCalculated = dishPrices.length > 0
        ? dishPrices.reduce((sum, p) => sum + p, 0) / dishPrices.length
        : null;

    // ручная средняя от владельца (если есть)
    const avgManual = typeof restaurant.avgPriceManual === 'number'
        ? restaurant.avgPriceManual
        : null;

    // финальная средняя, которую показываем в режиме "заведения"
    const avgForBubble = avgManual !== null
        ? avgManual
        : (avgCalculated !== null ? Math.round(avgCalculated) : null);

    // --- 2. Если ищем по блюдам → цена конкретного блюда ---
    let bubbleText = '';
    let dishPrice = null;
    let priceMode = ''; // 'dish' | 'avg' | 'fallback'

    if (filters.searchType === 'dishes' && activeDishId) {
        const activeDish = allDishes.find(d => d.id === activeDishId);

        if (
            activeDish &&
            typeof activeDish.price === 'number' &&
            Array.isArray(activeDish.restaurants) &&
            activeDish.restaurants.includes(restaurant.id)
        ) {
            dishPrice = activeDish.price;
            bubbleText = `${dishPrice.toLocaleString('ru-RU')} ₸`;
            priceMode = 'dish';
        }
    }

    // --- 3. Если НЕ режим блюда → средняя цена по меню ---
    if (!bubbleText) {
        if (avgForBubble !== null) {
            bubbleText = `${avgForBubble.toLocaleString('ru-RU')} ₸`;
            priceMode = 'avg';
        } else {
            // совсем нет цен → показываем рейтинг
            bubbleText = `⭐ ${restaurant.rating || '—'}`;
            priceMode = 'fallback';
        }
    }

    // --- 4. HTML пузыря ---
    const markerHtml = `
        <span class="price-marker__icon">🍽</span>
        <span class="price-marker__price">${bubbleText}</span>
    `;

    // --- 5. Popup-контент ---
    let priceInfoHtml = '';

    if (priceMode === 'dish' && dishPrice !== null) {
        priceInfoHtml += `
            <div class="popup-info">
                🍽️ Выбранное блюдо: <strong>${dishPrice.toLocaleString('ru-RU')} ₸</strong>
            </div>
        `;
    }

    if (priceMode === 'avg' && avgForBubble !== null) {
        const label = avgManual !== null
            ? 'Средняя цена (от владельца)'
            : 'Средняя цена по меню';

        priceInfoHtml += `
            <div class="popup-info">
                💰 ${label}: <strong>${avgForBubble.toLocaleString('ru-RU')} ₸</strong>
            </div>
        `;
    }

    const isLoggedIn = isUserLoggedIn();
    const isFav = isRestaurantFavorite(restaurant.id);

    const popupContent = `
        <div class="custom-popup">
            <div class="popup-header">${restaurant.name}</div>
            <div class="popup-rating">⭐️ ${restaurant.rating || '—'}</div>
            ${priceInfoHtml}
            <div class="popup-info">📍 ${restaurant.address || ''}</div>
            <div class="popup-actions">
                <button class="popup-btn fav-btn ${isFav ? 'active-fav' : ''} ${!isLoggedIn ? 'disabled' : ''}" 
                    onclick="event.stopPropagation(); toggleFavorite(${restaurant.id});"
                    title="${!isLoggedIn ? 'Войдите, чтобы добавить в избранное' : (isFav ? 'Убрать из избранного' : 'В избранное')}">
                    <svg class="heart" viewBox="0 0 24 24" aria-hidden="true"><path d="M12.1 21.35l-1.1-.99C5.14 15.36 2 12.28 2 8.5 2 6 3.99 4 6.5 4c1.74 0 3.41.81 4.6 2.09L12 7.77l.9-.68C14.09 4.81 15.76 4 17.5 4 20.01 4 22 6 22 8.5c0 3.78-3.14 6.86-8.9 11.86l-1.0.99z"/></svg>
                </button>
                <button class="popup-btn primary" onclick="openRestaurantDetails(${restaurant.id})">
                    ${t('buttons.details')}
                </button>
                <button class="popup-btn secondary" onclick="showRoute(${restaurant.id})">
                    ${t('buttons.route')}
                </button>
            </div>
        </div>
    `;

    // --- 6. Создаём OverlayView пузырь ---
    const overlay = new PriceOverlay(
        positionLatLng,
        restaurant,
        markerHtml,
        color,
        popupContent
    );

    overlay.setMap(map);
    overlay.restaurant = restaurant;

    return overlay;
}

function clearMarkers() {
    // Очищаем все маркеры с карты
    markers.forEach(m => m.setMap && m.setMap(null));
    markers = [];
}

function fitMapToMarkers() {
    // Подгоняем карту под все текущие маркеры
    if (markers.length === 0) {
        showNotification('Нет маркеров для отображения', 'info');
        return;
    }
    
    const bounds = new google.maps.LatLngBounds();
    markers.forEach(marker => {
        if (marker && marker.restaurant && marker.restaurant.latitude && marker.restaurant.longitude) {
            bounds.extend({
                lat: parseFloat(marker.restaurant.latitude),
                lng: parseFloat(marker.restaurant.longitude)
            });
        }
    });
    map.fitBounds(bounds);
    
    // Сообщение в зависимости от режима поиска
    const message = filters.searchType === 'dishes' && restaurantsWithDishes.length > 0
        ? `Показано ${markers.length} ресторанов с найденными блюдами`
        : `Показано ${markers.length} ресторанов`;
    showNotification(message, 'info');
}

function displayMarkers() {
    // очистка
    clearMarkers();

    // В режиме поиска блюд отображаем рестораны с найденными блюдами
    const restaurantsToDisplay = (filters.searchType === 'dishes' && restaurantsWithDishes.length > 0)
        ? restaurantsWithDishes
        : filteredRestaurants;

    restaurantsToDisplay.forEach(restaurant => {
        if (!restaurant.latitude || !restaurant.longitude) return;

        const color = getRatingColor(restaurant.rating);
        const marker = createMarker(restaurant, color);
        if (marker) markers.push(marker);
    });

    // Обновляем счетчик видимых ресторанов
    const visibleCount = (filters.searchType === 'dishes' && restaurantsWithDishes.length > 0)
        ? restaurantsWithDishes.length
        : filteredRestaurants.length;
    document.getElementById('visibleRestaurants').textContent = visibleCount;
}

// ========================
//  SIDEBAR / LIST
// ========================

function highlightRestaurantCard(id) {
    document.querySelectorAll('.result-card').forEach(card => {
        card.classList.remove('active');
    });
    const card = document.getElementById(`card-${id}`);
    if (card) card.classList.add('active');

    // подсветка таблички на карте
    markers.forEach(m => {
        if (!m || !m.div) return;
        m.div.classList.toggle(
            'price-marker--active',
            m.restaurant && m.restaurant.id === id
        );
    });
}

function displayResults() {
    const container = document.getElementById('resultsSection');

    // НОВЫЙ режим: блюда с ресторанами (используя новый API)
    if (filters.searchType === 'dishes' && restaurantsWithDishes.length > 0) {
        displayRestaurantsWithDishes(restaurantsWithDishes);
        return;
    }

    // режим: только блюда (старая логика - на случай если понадобится)
    if (filters.searchType === 'dishes' && foundDishes.length > 0) {
        displayDishes(foundDishes);
        return;
    }

    // режим: все (блюда + рестораны)
    if (filters.searchType === 'all' && foundDishes.length > 0) {
        const dishCardsHtml = buildDishCardsHtml(foundDishes);
        const restCardsHtml = buildRestaurantCardsHtml(filteredRestaurants);
        container.innerHTML = dishCardsHtml + restCardsHtml;
        return;
    }

    // только рестораны
    if (filteredRestaurants.length === 0) {
        container.innerHTML = `<div style="text-align:center;padding:2rem;color:var(--gray);">${t('notFound')}</div>`;
        return;
    }

    // Рендерим все загруженные рестораны (API пагинация добавляет их в allRestaurants)
    container.innerHTML = buildRestaurantCardsHtml(filteredRestaurants);
}

// Old client-side infinite scroll removed - now using API-based pagination
// See restaurantsList scroll listener in initMap() for new implementation

// ========================
//  ОТОБРАЖЕНИЕ РЕСТОРАНОВ С БЛЮДАМИ (новый формат)
// ========================

function displayRestaurantsWithDishes(restaurants) {
    const container = document.getElementById('resultsSection');
    
    if (!restaurants || restaurants.length === 0) {
        container.innerHTML = `<div style="text-align:center;padding:2rem;color:var(--gray);">${t('notFound')}</div>`;
        return;
    }
    
    const html = restaurants.map(restaurant => {
        const distance = userLocation && restaurant.latitude && restaurant.longitude
            ? calculateDistance(
                userLocation.lat,
                userLocation.lng,
                restaurant.latitude,
                restaurant.longitude
              )
            : null;
        
        const avgPriceText = restaurant.avg_price 
            ? `${Math.round(restaurant.avg_price).toLocaleString('ru-RU')} ₸` 
            : null;
        
        const isFav = isRestaurantFavorite(restaurant.id);
        const isLoggedIn = isUserLoggedIn();
        
        // Проверяем наличие координат
        const hasCoordinates = restaurant.latitude && restaurant.longitude;
        console.log(`Restaurant ${restaurant.id} (${restaurant.name}): lat=${restaurant.latitude}, lng=${restaurant.longitude}, hasCoordinates=${hasCoordinates}`);
        
        // Показываем первые 3 блюда, остальные скрываем
        const visibleDishes = restaurant.dishes.slice(0, 3);
        const hiddenDishes = restaurant.dishes.slice(3);
        const hiddenCount = hiddenDishes.length;
        
        return `
            <div class="restaurant-with-dishes-card" id="restaurant-card-${restaurant.id}">
                <!-- Заголовок ресторана -->
                <div class="restaurant-card-header" data-restaurant-id="${restaurant.id}" data-action="focus-restaurant">
                    <div class="restaurant-card-main-info">
                        <div class="restaurant-card-name">
                            <span class="restaurant-card-name-text">${restaurant.name}</span>
                            ${restaurant.rating ? `<span class="restaurant-card-badge">⭐ ${restaurant.rating}</span>` : ''}
                        </div>
                        <div class="restaurant-card-meta">
                            ${restaurant.type ? `<span class="restaurant-meta-item type">🏪 ${restaurant.type}</span>` : ''}
                            ${avgPriceText ? `<span class="restaurant-meta-item price">💰 ${avgPriceText}</span>` : ''}
                            ${distance ? `<span class="restaurant-meta-item distance">📍 ${distance.toFixed(1)} км</span>` : ''}
                            ${restaurant.cuisines ? `<span class="restaurant-meta-item">🍽️ ${restaurant.cuisines}</span>` : ''}
                        </div>
                        ${restaurant.address ? `<div class="restaurant-card-address">${restaurant.address}</div>` : ''}
                    </div>
                </div>
                
                <!-- Секция блюд -->
                <div class="restaurant-dishes-section">
                    <div class="restaurant-dishes-header">
                        <div class="restaurant-dishes-title">
                            🍽️ Найденные блюда
                            <span class="dishes-count-badge">${restaurant.dishes.length}</span>
                        </div>
                    </div>
                    
                    <!-- Видимые блюда (первые 3) -->
                    <div class="restaurant-dishes-list">
                        ${visibleDishes.map(dish => `
                            <div class="restaurant-dish-item" onclick="focusRestaurantDish(${restaurant.id}, ${dish.id}, event)">
                                <div class="restaurant-dish-info">
                                    <div class="restaurant-dish-name">${dish.name}</div>
                                    ${dish.category ? `<div class="restaurant-dish-category">${dish.category}</div>` : ''}
                                </div>
                                ${dish.price > 0 ? `<div class="restaurant-dish-price">${dish.price.toLocaleString('ru-RU')} ₸</div>` : ''}
                            </div>
                        `).join('')}
                    </div>
                    
                    <!-- Скрытые блюда (остальные) -->
                    ${hiddenCount > 0 ? `
                        <div class="restaurant-dishes-hidden" id="hidden-dishes-${restaurant.id}">
                            ${hiddenDishes.map(dish => `
                                <div class="restaurant-dish-item" onclick="focusRestaurantDish(${restaurant.id}, ${dish.id}, event)">
                                    <div class="restaurant-dish-info">
                                        <div class="restaurant-dish-name">${dish.name}</div>
                                        ${dish.category ? `<div class="restaurant-dish-category">${dish.category}</div>` : ''}
                                    </div>
                                    ${dish.price > 0 ? `<div class="restaurant-dish-price">${dish.price.toLocaleString('ru-RU')} ₸</div>` : ''}
                                </div>
                            `).join('')}
                        </div>
                        
                        <button class="show-more-dishes-btn" id="show-more-btn-${restaurant.id}" onclick="toggleHiddenDishes(${restaurant.id}, event)">
                            <span class="icon">⬇️</span>
                            <span class="text">еще ${hiddenCount} ${hiddenCount === 1 ? 'блюдо' : hiddenCount < 5 ? 'блюда' : 'блюд'}...</span>
                        </button>
                    ` : ''}
                </div>
                
                <!-- Действия -->
                <div class="restaurant-card-actions">
                    <button class="fav-btn ${isFav ? 'active-fav' : ''} ${!isLoggedIn ? 'disabled' : ''}" 
                        title="${!isLoggedIn ? 'Войдите, чтобы добавить в избранное' : (isFav ? 'Убрать из избранного' : 'В избранное')}"
                        data-action="toggle-favorite" data-restaurant-id="${restaurant.id}">
                        <svg class="heart" viewBox="0 0 24 24" aria-hidden="true"><path d="M12.1 21.35l-1.1-.99C5.14 15.36 2 12.28 2 8.5 2 6 3.99 4 6.5 4c1.74 0 3.41.81 4.6 2.09L12 7.77l.9-.68C14.09 4.81 15.76 4 17.5 4 20.01 4 22 6 22 8.5c0 3.78-3.14 6.86-8.9 11.86l-1.0.99z"/></svg>
                    </button>
                    <button class="action-btn primary"
                        data-action="focus-map" data-restaurant-id="${restaurant.id}"
                        ${!restaurant.latitude || !restaurant.longitude ? 'disabled' : ''}>
                        ${t('buttons.map')}
                    </button>
                    ${
                        restaurant.latitude && restaurant.longitude && userLocation
                            ? `<button class="action-btn secondary"
                                data-action="show-route" data-restaurant-id="${restaurant.id}">
                                ${t('buttons.route')}
                               </button>`
                            : ''
                    }
                </div>
            </div>
        `;
    }).join('');
    
    container.innerHTML = html;
    
    // Добавляем обработчики событий после рендеринга
    attachRestaurantCardHandlers();
}

// Функция для добавления обработчиков на карточки ресторанов
function attachRestaurantCardHandlers() {
    // Обработчики для заголовков карточек
    document.querySelectorAll('[data-action="focus-restaurant"]').forEach(header => {
        header.addEventListener('click', (e) => {
            const restaurantId = parseInt(header.dataset.restaurantId);
            focusRestaurant(restaurantId);
        });
    });
    
    // Обработчики для кнопок "На карте"
    document.querySelectorAll('[data-action="focus-map"]').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const restaurantId = parseInt(btn.dataset.restaurantId);
            focusRestaurant(restaurantId);
        });
    });
    
    // Обработчики для кнопок "Маршрут"
    document.querySelectorAll('[data-action="show-route"]').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const restaurantId = parseInt(btn.dataset.restaurantId);
            showRoute(restaurantId);
        });
    });
    
    // Обработчики для кнопок избранного
    document.querySelectorAll('[data-action="toggle-favorite"]').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const restaurantId = parseInt(btn.dataset.restaurantId);
            toggleFavorite(restaurantId);
        });
    });
}

// Функция для раскрытия/скрытия дополнительных блюд
function toggleHiddenDishes(restaurantId, event) {
    if (event) event.stopPropagation();
    
    const hiddenSection = document.getElementById(`hidden-dishes-${restaurantId}`);
    const button = document.getElementById(`show-more-btn-${restaurantId}`);
    
    if (!hiddenSection || !button) return;
    
    const isVisible = hiddenSection.classList.contains('visible');
    
    if (isVisible) {
        // Скрыть
        hiddenSection.classList.remove('visible');
        button.classList.remove('expanded');
        const hiddenCount = hiddenSection.querySelectorAll('.restaurant-dish-item').length;
        button.innerHTML = `
            <span class="icon">⬇️</span>
            <span class="text">еще ${hiddenCount} ${hiddenCount === 1 ? 'блюдо' : hiddenCount < 5 ? 'блюда' : 'блюд'}...</span>
        `;
    } else {
        // Показать
        hiddenSection.classList.add('visible');
        button.classList.add('expanded');
        button.innerHTML = `
            <span class="icon">⬆️</span>
            <span class="text">скрыть</span>
        `;
    }
}

// Функция для фокуса на ресторане при клике на блюдо
function focusRestaurantDish(restaurantId, dishId, event) {
    if (event) event.stopPropagation();
    
    // Находим ресторан
    const restaurant = restaurantsWithDishes.find(r => r.id === restaurantId) 
        || filteredRestaurants.find(r => r.id === restaurantId)
        || allRestaurants.find(r => r.id === restaurantId);
    
    if (!restaurant || !restaurant.latitude || !restaurant.longitude) {
        showNotification('Координаты ресторана недоступны', 'warning');
        return;
    }
    
    // Центрируем карту на ресторане
    map.setCenter({
        lat: parseFloat(restaurant.latitude),
        lng: parseFloat(restaurant.longitude)
    });
    map.setZoom(16);
    
    // Подсвечиваем карточку ресторана
    document.querySelectorAll('.restaurant-with-dishes-card').forEach(card => {
        card.classList.remove('active');
    });
    const card = document.getElementById(`restaurant-card-${restaurantId}`);
    if (card) {
        card.classList.add('active');
        card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    // Подсвечиваем маркер на карте
    highlightRestaurantMarker(restaurantId);
    
    // Показываем уведомление
    const dish = restaurant.dishes.find(d => d.id === dishId);
    if (dish) {
        showNotification(`${dish.name} - ${restaurant.name}`, 'info');
    }
}

// Вспомогательная функция для подсветки маркера
function highlightRestaurantMarker(restaurantId) {
    markers.forEach(marker => {
        if (marker && marker.div) {
            marker.div.classList.remove('price-marker--active');
            if (marker.restaurant && marker.restaurant.id === restaurantId) {
                marker.div.classList.add('price-marker--active');
            }
        }
    });
}

function buildRestaurantCardsHtml(restaurants) {
    return restaurants
        .map(restaurant => {
            const distance = userLocation && restaurant.latitude && restaurant.longitude
                ? calculateDistance(
                    userLocation.lat,
                    userLocation.lng,
                    restaurant.latitude,
                    restaurant.longitude
                )
                : null;

            const noCoordinatesWarning = (!restaurant.latitude || !restaurant.longitude)
                ? '<div class="card-warning" style="color: var(--orange); font-size: 0.8rem; margin-top: 0.5rem;">⚠️ Нет координат (не на карте)</div>'
                : '';

            const isFav = isRestaurantFavorite(restaurant.id);
            const isLoggedIn = isUserLoggedIn();

            return `
                <div class="result-card" id="card-${restaurant.id}" onclick="focusRestaurant(${restaurant.id})">
                    <div class="card-header">
                        <div class="card-name">${restaurant.name}</div>
                        <div class="card-header-right">
                                        <div class="card-rating">⭐ ${restaurant.rating}</div>
                                    </div>
                    </div>
                    <div class="card-type">🏪 ${restaurant.type || ''}</div>
                    ${
                        distance
                            ? `<div class="card-distance">📍 ${distance.toFixed(1)} ${t('units.km')}</div>`
                            : ''
                    }
                    <div class="card-address">${restaurant.address || ''}</div>
                    ${noCoordinatesWarning}
                    <div class="card-actions">
                        <button class="fav-btn ${isFav ? 'active-fav' : ''} ${!isLoggedIn ? 'disabled' : ''}" 
                            title="${!isLoggedIn ? 'Войдите, чтобы добавить в избранное' : (isFav ? 'Убрать из избранного' : 'В избранное')}"
                            onclick="event.stopPropagation(); toggleFavorite(${restaurant.id});">
                            <svg class="heart" viewBox="0 0 24 24" aria-hidden="true"><path d="M12.1 21.35l-1.1-.99C5.14 15.36 2 12.28 2 8.5 2 6 3.99 4 6.5 4c1.74 0 3.41.81 4.6 2.09L12 7.77l.9-.68C14.09 4.81 15.76 4 17.5 4 20.01 4 22 6 22 8.5c0 3.78-3.14 6.86-8.9 11.86l-1.0.99z"/></svg>
                        </button>
                        <button class="action-btn primary"
                            onclick="event.stopPropagation(); focusRestaurant(${restaurant.id})"
                            ${!restaurant.latitude || !restaurant.longitude ? 'disabled' : ''}>
                            ${t('buttons.map')}
                        </button>
                        ${
                            userLocation && restaurant.latitude && restaurant.longitude
                                ? `<button class="action-btn secondary"
                                    onclick="event.stopPropagation(); showRoute(${restaurant.id})">
                                    ${t('buttons.route')}
                                   </button>`
                                : ''
                        }
                    </div>
                </div>
            `;
        })
        .join('');
}

function buildDishCardsHtml(dishes) {
    const filteredDishes = dishes.filter(dish => {
        // Получаем рестораны из кэша или из загруженных
        const restaurantIds = dish.restaurants || [];
        const restaurantsWithDish = restaurantIds.map(rid => 
            restaurantsCache[rid] || allRestaurants.find(r => r.id === rid)
        ).filter(Boolean);

        if (filters.type !== 'all') {
            if (!restaurantsWithDish.some(r => r.type === filters.type)) return false;
        }

        if (filters.minRating > 0) {
            if (!restaurantsWithDish.some(r => r.rating >= filters.minRating)) return false;
        }

        if (filters.maxRadius > 0 && userLocation) {
            const inRadius = restaurantsWithDish.some(r => {
                if (!r.latitude || !r.longitude) return false;
                const d = calculateDistance(
                    userLocation.lat,
                    userLocation.lng,
                    r.latitude,
                    r.longitude
                );
                return d <= filters.maxRadius;
            });
            if (!inRadius) return false;
        }

        // Price filter (when viewing dishes): ensure the dish meets the minimum price
        if (filters.minPrice && filters.minPrice > 0) {
            // If the dish has its own price, use it
            if (typeof dish.price === 'number' && dish.price > 0) {
                if (dish.price < filters.minPrice) return false;
            } else {
                // Otherwise require at least one restaurant offering the dish to have avgForFilter >= minPrice
                const ok = restaurantsWithDish.some(r => r.avgForFilter !== null && r.avgForFilter >= filters.minPrice);
                if (!ok) return false;
            }
        }

        return true;
    });

    if (filteredDishes.length === 0) {
        return `<div style="text-align:center;padding:2rem;color:var(--gray);">${t('notFound')}</div>`;
    }

    return filteredDishes
        .map(dish => {
            const restaurantIds = dish.restaurants || [];
            const totalRestaurants = Array.isArray(restaurantIds) ? restaurantIds.length : 0;
            // Получаем данные ресторанов из кэша или из allRestaurants
            const restaurants = restaurantIds.map(rid => 
                restaurantsCache[rid] || allRestaurants.find(r => r.id === rid)
            ).filter(Boolean);
            
            // Если есть рестораны без данных, загружаем их асинхронно
            const missingIds = restaurantIds.filter(rid => 
                !restaurantsCache[rid] && !allRestaurants.find(r => r.id === rid)
            );
            if (missingIds.length > 0) {
                Promise.all(missingIds.map(rid => loadRestaurantById(rid)))
                    .then(() => {
                        if (filters.searchType === 'dishes') {
                            displayDishes(foundDishes);
                        } else if (filters.searchType === 'all') {
                            displayResults();
                        }
                    }).catch(e => console.error('Error loading missing restaurants:', e));
            }
            
            // Формируем информацию о ресторанах
            let restaurantsInfo = '';
            if (restaurants.length > 0) {
                const restaurantsList = restaurants.slice(0, 3).map(r => {
                    const address = r.address || 'Адрес не указан';
                    return `<div class="dish-restaurant-item" onclick="event.stopPropagation(); openRestaurantDetails(${r.id})">
                        <strong>📍 ${r.name}</strong>
                        <div class="dish-restaurant-address">${address}</div>
                        ${r.rating ? `<div class="dish-restaurant-rating">⭐ ${r.rating}</div>` : ''}
                    </div>`;
                }).join('');
                
                const moreCount = totalRestaurants > 3 ? totalRestaurants - 3 : 0;
                const dishId = dish.id;
                
                restaurantsInfo = `
                    <div class="dish-restaurants-section" id="dish-restaurants-${dishId}" data-expanded="0">
                        <div class="dish-restaurants-label">Доступно в ${totalRestaurants} ${totalRestaurants === 1 ? 'ресторане' : 'ресторанах'}:</div>
                        ${restaurantsList}
                        ${moreCount > 0 ? `
                            <button class="show-more-dishes-btn dish-more-restaurants-btn" type="button" onclick="event.stopPropagation(); showAllDishRestaurants(${dishId})">
                                <span class="icon">⬇️</span>
                                <span class="text">и еще ${moreCount}... (показать все)</span>
                            </button>
                        ` : ''}
                    </div>
                `;
            } else {
                restaurantsInfo = '<div class="dish-no-restaurants">Нет данных о ресторанах</div>';
            }

            return `
                <div class="result-card dish-result-card" onclick="focusDishRestaurants(${dish.id})">
                    <div class="dish-card-main">
                        <div class="dish-icon">🍽️</div>
                        <div class="dish-info">
                            <div class="dish-header">
                                <h3 class="dish-name">${dish.name}</h3>
                                ${dish.price > 0 ? `<span class="dish-price">${dish.price.toLocaleString('ru-RU')} ₸</span>` : ''}
                            </div>
                            <div class="dish-meta">
                                <span class="dish-category">${dish.category || 'Основное'}</span>
                                ${dish.rating > 0 ? `<span class="dish-rating">⭐ ${dish.rating.toFixed(1)}</span>` : ''}
                            </div>
                            ${
                                dish.ingredients && dish.ingredients.length > 0
                                    ? `<div class="dish-ingredients-text">${dish.ingredients.slice(0, 3).join(', ')}${dish.ingredients.length > 3 ? '...' : ''}</div>`
                                    : ''
                            }
                        </div>
                    </div>
                    ${restaurantsInfo}
                </div>
            `;
        })
        .join('');
}

function displayDishes(dishes) {
    const container = document.getElementById('resultsSection');
    
    if (!dishes || dishes.length === 0) {
        container.innerHTML = `<div style="text-align:center;padding:2rem;color:var(--gray);">Блюда не найдены</div>`;
        return;
    }
    
    // Строим карточки блюд для отображения в панели
    const html = dishes.map(dish => {
        const restaurantCount = Array.isArray(dish.restaurants) ? dish.restaurants.length : 0;
        const firstRestaurant = restaurantCount > 0 ? 
            (restaurantsCache[dish.restaurants[0]] || allRestaurants.find(r => r.id === dish.restaurants[0])) : null;
        
        // Иконка блюда по умолчанию
        const dishIcon = '🍽️';
        
        // Форматируем текст ресторанов
        let restaurantText = 'ресторанах';
        if (restaurantCount === 1) {
            restaurantText = 'ресторане';
        } else if (restaurantCount >= 2 && restaurantCount <= 4) {
            restaurantText = 'ресторанах';
        }
        
        return `
            <div class="result-card dish-result-card" id="dish-card-${dish.id}" onclick="showDishDetails(${dish.id})">
                <div class="dish-card-main">
                    <div class="dish-icon">${dishIcon}</div>
                    <div class="dish-info">
                        <div class="dish-header">
                            <h3 class="dish-name">${dish.name || 'Без названия'}</h3>
                            ${dish.price > 0 ? `<span class="dish-price">${dish.price.toLocaleString('ru-RU')} ₸</span>` : ''}
                        </div>
                        <div class="dish-meta">
                            <span class="dish-category">${dish.category || 'Основное'}</span>
                            ${dish.rating > 0 ? `<span class="dish-rating">⭐ ${dish.rating.toFixed(1)}</span>` : ''}
                        </div>
                        ${dish.ingredients && Array.isArray(dish.ingredients) && dish.ingredients.length > 0 ? `
                            <div class="dish-ingredients-text">
                                ${dish.ingredients.slice(0, 3).join(', ')}${dish.ingredients.length > 3 ? '...' : ''}
                            </div>
                        ` : ''}
                    </div>
                </div>
                
                <div class="dish-availability">
                    <div class="availability-count">
                        Доступно в ${restaurantCount} ${restaurantText}
                    </div>
                    ${firstRestaurant ? `
                        <div class="availability-location">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path>
                                <circle cx="12" cy="10" r="3"></circle>
                            </svg>
                            <span>${firstRestaurant.name}${firstRestaurant.address ? ', ' + firstRestaurant.address : ''}</span>
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
    }).join('');
    
    container.innerHTML = html;
}

// Функция для показа деталей блюда
function showDishDetails(dishId) {
    const dish = foundDishes.find(d => d.id === dishId);
    if (!dish) return;
    
    // Подсвечиваем выбранную карточку
    document.querySelectorAll('.dish-result-card').forEach(el => el.classList.remove('active'));
    const card = document.getElementById(`dish-card-${dishId}`);
    if (card) {
        card.classList.add('active');
        card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    // Открываем панель с информацией о блюде
    openDishPanel(dish);
    
    // Показываем рестораны где есть это блюдо на карте
    if (Array.isArray(dish.restaurants) && dish.restaurants.length > 0) {
        const dishRestaurants = dish.restaurants
            .map(rid => restaurantsCache[rid] || allRestaurants.find(r => r.id === rid))
            .filter(Boolean);
        
        if (dishRestaurants.length > 0) {
            // Показываем рестораны на карте
            clearMarkers();
            dishRestaurants.forEach(restaurant => {
                if (restaurant.latitude && restaurant.longitude) {
                    const marker = createMarker(restaurant);
                    markers.push(marker);
                }
            });
            
            // Центрируем карту на ресторанах
            if (dishRestaurants.length === 1 && dishRestaurants[0].latitude && dishRestaurants[0].longitude) {
                map.setCenter({
                    lat: parseFloat(dishRestaurants[0].latitude),
                    lng: parseFloat(dishRestaurants[0].longitude)
                });
                map.setZoom(15);
            } else {
                fitMapToMarkers();
            }
        }
    }
}

// Открыть панель с информацией о блюде
function openDishPanel(dish) {
    const panel = document.getElementById('dishPanel');
    const panelBody = document.getElementById('dishPanelBody');
    const panelLoading = document.getElementById('dishPanelLoading');
    
    if (!panel) {
        console.error('Dish panel not found');
        return;
    }

    // Закрываем панель ресторана если она открыта
    const restaurantPanel = document.getElementById('restaurantPanel');
    if (restaurantPanel) {
        restaurantPanel.classList.remove('open');
        restaurantPanel.setAttribute('aria-hidden', 'true');
    }

    // Показываем панель блюда
    panel.classList.add('open');
    panel.setAttribute('aria-hidden', 'false');
    panelBody.style.display = 'grid';
    panelLoading.style.display = 'none';

    // Заполняем данные
    document.getElementById('dishPanelName').textContent = dish.name || 'Без названия';
    document.getElementById('dishPanelCategory').textContent = dish.category || 'Основное';
    document.getElementById('dishPanelPrice').textContent = dish.price > 0 
        ? `${dish.price.toLocaleString('ru-RU')} ₸` 
        : 'Цена не указана';

    // Изображение
    const imageContainer = document.getElementById('dishPanelImage');
    if (dish.image_url) {
        imageContainer.style.display = 'block';
        imageContainer.innerHTML = `
            <img src="${dish.image_url}" 
                 alt="${dish.name}" 
                 style="width: 100%; height: 250px; object-fit: cover; border-radius: 8px;"
                 onerror="this.parentElement.style.display='none'">
        `;
    } else {
        imageContainer.style.display = 'none';
    }

    // Описание
    const descRow = document.getElementById('dishPanelDescRow');
    if (dish.description) {
        descRow.style.display = 'flex';
        document.getElementById('dishPanelDescription').textContent = dish.description;
    } else {
        descRow.style.display = 'none';
    }

    // Ингредиенты
    const ingredientsRow = document.getElementById('dishPanelIngredientsRow');
    if (dish.ingredients && Array.isArray(dish.ingredients) && dish.ingredients.length > 0) {
        ingredientsRow.style.display = 'flex';
        document.getElementById('dishPanelIngredients').textContent = dish.ingredients.join(', ');
    } else {
        ingredientsRow.style.display = 'none';
    }

    // Рейтинг
    const ratingRow = document.getElementById('dishPanelRatingRow');
    if (dish.rating && dish.rating > 0) {
        ratingRow.style.display = 'flex';
        document.getElementById('dishPanelRating').textContent = `⭐ ${dish.rating.toFixed(1)}`;
    } else {
        ratingRow.style.display = 'none';
    }

    // Список ресторанов
    const restaurantsList = document.getElementById('dishPanelRestaurantsList');
    if (Array.isArray(dish.restaurants) && dish.restaurants.length > 0) {
        const dishRestaurants = dish.restaurants
            .map(rid => restaurantsCache[rid] || allRestaurants.find(r => r.id === rid))
            .filter(Boolean);
        
        if (dishRestaurants.length > 0) {
            restaurantsList.innerHTML = dishRestaurants.map(restaurant => {
                const distance = userLocation && restaurant.latitude && restaurant.longitude
                    ? calculateDistance(
                        userLocation.lat,
                        userLocation.lng,
                        restaurant.latitude,
                        restaurant.longitude
                    ).toFixed(1) + ' км'
                    : '';
                
                return `
                    <div class="dish-restaurant-item" 
                         onclick="closeDishPanel(); openRestaurantDetails(${restaurant.id});" 
                         style="padding: 1rem; background: var(--bg-surface-soft); border-radius: 8px; cursor: pointer; margin-bottom: 0.5rem; transition: all 0.2s;"
                         onmouseover="this.style.background='var(--primary-soft)'"
                         onmouseout="this.style.background='var(--bg-surface-soft)'">
                        <div style="display: flex; justify-content: space-between; align-items: start;">
                            <div style="flex: 1;">
                                <strong style="color: var(--primary); font-size: 1rem;">📍 ${restaurant.name}</strong>
                                <div style="color: var(--text-muted); font-size: 0.85rem; margin-top: 0.25rem;">
                                    ${restaurant.address || 'Адрес не указан'}
                                </div>
                                ${restaurant.rating ? `<div style="margin-top: 0.25rem;">⭐ ${restaurant.rating.toFixed(1)}</div>` : ''}
                            </div>
                            ${distance ? `<div style="color: var(--text-muted); font-size: 0.85rem; white-space: nowrap; margin-left: 1rem;">📏 ${distance}</div>` : ''}
                        </div>
                    </div>
                `;
            }).join('');
        } else {
            restaurantsList.innerHTML = '<div style="color: var(--text-muted); padding: 1rem; text-align: center;">Нет доступных ресторанов</div>';
        }
    } else {
        restaurantsList.innerHTML = '<div style="color: var(--text-muted); padding: 1rem; text-align: center;">Нет доступных ресторанов</div>';
    }
}

// Закрыть панель блюда
function closeDishPanel() {
    const panel = document.getElementById('dishPanel');
    if (panel) {
        panel.classList.remove('open');
        panel.setAttribute('aria-hidden', 'true');
    }
    
    // Снимаем подсветку с карточек
    document.querySelectorAll('.dish-result-card').forEach(el => el.classList.remove('active'));
}

function openRestaurantDetails(id) {
    // Закрываем панель блюда если она открыта
    const dishPanel = document.getElementById('dishPanel');
    if (dishPanel && dishPanel.classList.contains('open')) {
        closeDishPanel();
    }
    
    if (typeof openRestaurantPanel === 'function') {
        openRestaurantPanel(id);
    }

    // Ищем карточку (для обычного поиска ресторанов)
    const card = document.getElementById(`card-${id}`);
    if (card) {
        document.querySelectorAll('.result-card').forEach(el => el.classList.remove('active'));
        card.classList.add('active');
        card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    // Ищем карточку для поиска блюд
    const dishCard = document.getElementById(`restaurant-card-${id}`);
    if (dishCard) {
        document.querySelectorAll('.restaurant-with-dishes-card').forEach(el => el.classList.remove('active'));
        dishCard.classList.add('active');
        dishCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    // Ищем ресторан в разных массивах
    let restaurant = allRestaurants.find(r => r.id === id);
    if (!restaurant && restaurantsWithDishes.length > 0) {
        restaurant = restaurantsWithDishes.find(r => r.id === id);
    }
    if (!restaurant) {
        restaurant = filteredRestaurants.find(r => r.id === id);
    }
    
    if (restaurant && restaurant.latitude && restaurant.longitude) {
        const position = { lat: parseFloat(restaurant.latitude), lng: parseFloat(restaurant.longitude) };
        map.setCenter(position);
        map.setZoom(16);
        
        // Подсвечиваем маркер
        highlightRestaurantMarker(id);
    }
}

// Показать все рестораны для блюда
function showAllDishRestaurants(dishId) {
    const dish = allDishes.find(d => d.id === dishId);
    if (!dish) return;
    
    const restaurantIds = dish.restaurants || [];
    const restaurants = restaurantIds.map(rid => 
        restaurantsCache[rid] || allRestaurants.find(r => r.id === rid)
    ).filter(Boolean);

    const missingIds = restaurantIds.filter(rid =>
        !restaurantsCache[rid] && !allRestaurants.find(r => r.id === rid)
    );
    if (missingIds.length > 0) {
        Promise.all(missingIds.map(rid => loadRestaurantById(rid)))
            .then(() => showAllDishRestaurants(dishId))
            .catch(e => console.error('Error loading missing restaurants for dish:', e));
        return;
    }
    
    if (restaurants.length === 0) {
        showNotification('Рестораны не найдены', 'info');
        return;
    }

    const section = document.getElementById(`dish-restaurants-${dishId}`);
    if (!section) return;

    const isExpanded = section.dataset.expanded === '1';
    const totalRestaurants = restaurantIds.length;

    // Вспомогательные рендеры
    const renderRestaurantItem = (r) => {
        const address = r.address || 'Адрес не указан';
        return `<div class="dish-restaurant-item" onclick="event.stopPropagation(); openRestaurantDetails(${r.id})">
            <strong>📍 ${r.name}</strong>
            <div class="dish-restaurant-address">${address}</div>
            ${r.rating ? `<div class="dish-restaurant-rating">⭐ ${r.rating}</div>` : ''}
        </div>`;
    };

    if (isExpanded) {
        // Свернуть обратно до 3 ресторанов
        const top3 = restaurants.slice(0, 3).map(renderRestaurantItem).join('');
        const moreCount = totalRestaurants > 3 ? totalRestaurants - 3 : 0;

        section.dataset.expanded = '0';
        section.innerHTML = `
            <div class="dish-restaurants-label">Доступно в ${totalRestaurants} ${totalRestaurants === 1 ? 'ресторане' : 'ресторанах'}:</div>
            ${top3}
            ${moreCount > 0 ? `
                <button class="show-more-dishes-btn dish-more-restaurants-btn" type="button" onclick="event.stopPropagation(); showAllDishRestaurants(${dishId})">
                    <span class="icon">⬇️</span>
                    <span class="text">и еще ${moreCount}... (показать все)</span>
                </button>
            ` : ''}
        `;
        return;
    }
    
    // Формируем HTML со всеми ресторанами
    const allRestaurantsList = restaurants.map(renderRestaurantItem).join('');

    // Обновляем содержимое + добавляем "скрыть"
    section.dataset.expanded = '1';
    section.innerHTML = `
        <div class="dish-restaurants-label">Доступно в ${totalRestaurants} ${totalRestaurants === 1 ? 'ресторане' : 'ресторанах'}:</div>
        ${allRestaurantsList}
        ${totalRestaurants > 3 ? `
            <button class="show-more-dishes-btn dish-more-restaurants-btn expanded" type="button" onclick="event.stopPropagation(); showAllDishRestaurants(${dishId})">
                <span class="icon">⬆️</span>
                <span class="text">скрыть</span>
            </button>
        ` : ''}
    `;
}

// ========================
//  FILTERS & SEARCH
// ========================

function applyFilters() {
    // Определяем базовый массив в зависимости от режима поиска
    let base;
    let isDishesModeWithResults = filters.searchType === 'dishes' && originalRestaurantsWithDishes.length > 0;
    
    if (isDishesModeWithResults) {
        // В режиме поиска блюд фильтруем ОРИГИНАЛЬНЫЕ результаты
        base = [...originalRestaurantsWithDishes];
    } else {
        // В обычном режиме (важно: не использовать filteredRestaurants как базу, иначе фильтры становятся разрушительными)
        if (filters.search && filters.searchType === 'all' && Array.isArray(allModeRestaurantsMatches) && allModeRestaurantsMatches.length > 0) {
            base = [...allModeRestaurantsMatches];
        } else {
            base = [...allRestaurants];
        }
    }

    let results = base.filter(restaurant => {
        if (filters.type !== 'all' && restaurant.type !== filters.type) return false;
        if (restaurant.rating < filters.minRating) return false;

        const maxRadius = filters.maxRadius;
        if (maxRadius > 0 && maxRadius < 20) {
            const centerLat = userLocation ? userLocation.lat : ALMATY_CENTER[0];
            const centerLng = userLocation ? userLocation.lng : ALMATY_CENTER[1];
            const distance = calculateDistance(
                centerLat,
                centerLng,
                restaurant.latitude,
                restaurant.longitude
            );
            if (distance > maxRadius) return false;
        }

        // Price filter (minimum): if minPrice is set above 0, filter out cheaper places
        if (filters.minPrice && filters.minPrice > 0) {
            if (isDishesModeWithResults) {
                // В режиме поиска блюд проверяем цену НАЙДЕННЫХ БЛЮД, а не среднюю цену ресторана
                if (!restaurant.dishes || !Array.isArray(restaurant.dishes)) {
                    console.warn('⚠️ Restaurant has no dishes array:', restaurant.name);
                    return false;
                }
                
                // Проверяем, есть ли хотя бы одно блюдо с ценой >= minPrice
                const hasAffordableDish = restaurant.dishes.some(dish => {
                    const dishPrice = dish.price || 0;
                    return dishPrice >= filters.minPrice;
                });
                
                // Отладочная информация для первого ресторана
                if (restaurant.id === originalRestaurantsWithDishes[0]?.id) {
                    console.log('💰 Price filter (dishes mode):', {
                        restaurant: restaurant.name,
                        minPrice: filters.minPrice,
                        dishes: restaurant.dishes.map(d => ({ name: d.name, price: d.price })),
                        hasAffordableDish
                    });
                }
                
                if (!hasAffordableDish) {
                    return false;
                }
            } else {
                // В обычном режиме проверяем среднюю цену ресторана
                const p = restaurant.avgForFilter;
                if (p === null || p === undefined || p === 0) return false;
                if (p < filters.minPrice) return false;
            }
        }

        // Working hours filter
        if (!checkRestaurantWorkingHours(restaurant)) return false;

        return true;
    });

    sortResults(filters.sortBy, results, false);
    
    // Сохраняем отфильтрованные результаты в правильный массив
    if (isDishesModeWithResults) {
        // В режиме блюд обновляем оба массива для корректной работы карты
        restaurantsWithDishes = results;
        filteredRestaurants = results;
    } else {
        filteredRestaurants = results;
    }

    displayMarkers();

    // Всегда вызываем displayResults() - она сама определит что показывать
    displayResults();
    
    updateStats();
}

function setSearchType(type) {
    filters.searchType = type;

    document.querySelectorAll('[data-search-type]').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.searchType === type);
    });

    // Показываем/скрываем подсказку
    const hint = document.getElementById('searchHint');
    if (hint) {
        if (type === 'dishes') {
            hint.style.display = 'block';
        } else {
            hint.style.display = 'none';
        }
    }

    // Сбрасываем данные при переключении режима
    if (type !== 'all') {
        foundDishes = [];
    }

    // Сброс пагинации блюд
    allModeDishMatches = [];
    allModeDishesLimit = DISHES_PER_PAGE;
    _resetAllModeServerSearch();
    dishesSearchPage = 1;
    dishesHasMoreRestaurants = false;
    dishesIsLoadingMore = false;
    dishesLastQuery = '';
    dishesTotalRestaurants = 0;
    
    // Очищаем результаты поиска блюд при переключении на другой режим
    if (type !== 'dishes') {
        restaurantsWithDishes = [];
        originalRestaurantsWithDishes = [];
    }

    // Убираем авто-поиск: поиск выполняется только по кнопке "Поиск" или Enter.
    const query = document.getElementById('searchInput').value.trim();
    if (!query) {
        filteredRestaurants = [...allRestaurants];
        restaurantsWithDishes = [];
        originalRestaurantsWithDishes = [];
        displayResults();
        displayMarkers();
    }
    updateSearchButton();
}

function updateSearchButton() {
    const input = document.getElementById('searchInput');
    const clearBtn = document.getElementById('clearBtn');

    if (input.value.trim()) {
        clearBtn.classList.remove('hidden');
    } else {
        clearBtn.classList.add('hidden');
    }
}

function clearSearch() {
    const input = document.getElementById('searchInput');
    input.value = '';
    filters.search = '';
    filteredRestaurants = [...allRestaurants];
    foundDishes = [];
    allModeDishMatches = [];
    allModeDishesLimit = DISHES_PER_PAGE;
    restaurantsWithDishes = [];
    originalRestaurantsWithDishes = [];
    dishesSearchPage = 1;
    dishesHasMoreRestaurants = false;
    dishesIsLoadingMore = false;
    dishesLastQuery = '';
    dishesTotalRestaurants = 0;
    allModeRestaurantsMatches = [];
    allModeRestaurantsPage = 1;
    allModeRestaurantsHasMore = false;
    allModeRestaurantsIsLoading = false;
    allModeRestaurantsTotal = 0;
    allModeLastQuery = '';
    allModeDishIndex = new Map();
    selectedDish = null;
    activeDishId = null;
    applyFilters();
    updateSearchButton();
    showNotification(t('notifications.reset'), 'info');
}

function _getSidebarInner() {
    return document.querySelector('.sidebar-inner');
}

async function _fetchDishesWithRestaurantsPage(query, page) {
    const apiUrl = `/api/search_dishes_with_restaurants.php?search=${encodeURIComponent(query)}&per_page=${DISHES_PER_PAGE}&page=${page}`;
    const response = await fetch(apiUrl, { credentials: 'include' });
    if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || 'Failed to search dishes with restaurants');
    }
    const json = await response.json();

    // Be tolerant to minor response-shape differences.
    const restaurantsArr = Array.isArray(json?.restaurants)
        ? json.restaurants
        : (Array.isArray(json?.data?.restaurants) ? json.data.restaurants : null);

    if (!restaurantsArr) {
        return { restaurants: [], total_restaurants: 0, total_dishes: 0 };
    }

    const processedRestaurants = restaurantsArr.map(r => {
        const avgPrice = r.avg_price ? parseFloat(r.avg_price) : 0;
        return {
            ...r,
            avg_price: avgPrice,
            avgForFilter: avgPrice
        };
    });

    return {
        restaurants: processedRestaurants,
        total_restaurants: Number(json.total_restaurants || 0),
        total_dishes: Number(json.total_dishes || 0)
    };
}

async function _fetchRestaurantsSearchPage(query, page) {
    const apiUrl = `/api/restaurants.php?page=${page}&per_page=${RESTAURANTS_PER_PAGE}&search=${encodeURIComponent(query)}`;
    const response = await fetch(apiUrl, { credentials: 'include' });
    if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || 'Failed to search restaurants');
    }
    const json = await response.json();
    const arr = Array.isArray(json?.data) ? json.data : [];
    const pagination = json?.pagination || {};

    const processed = arr.map(r => {
        const avgManual =
            r.avg_price !== undefined && r.avg_price !== null
                ? Number(r.avg_price)
                : null;
        return {
            ...r,
            id: Number(r.id),
            latitude: r.latitude !== null ? parseFloat(r.latitude) : null,
            longitude: r.longitude !== null ? parseFloat(r.longitude) : null,
            rating: r.rating !== null ? parseFloat(r.rating) : 0,
            avgPriceManual: !isNaN(avgManual) ? avgManual : null
        };
    });

    // Update cache for dish cards and panels
    processed.forEach(r => {
        if (r && r.id) restaurantsCache[r.id] = r;
    });

    return {
        restaurants: processed,
        pagination
    };
}

function _resetAllModeServerSearch() {
    allModeRestaurantsMatches = [];
    allModeRestaurantsPage = 1;
    allModeRestaurantsHasMore = false;
    allModeRestaurantsIsLoading = false;
    allModeRestaurantsTotal = 0;
    allModeLastQuery = '';
    allModeDishIndex = new Map();
}

function _ingestAllModeRestaurants(restaurants) {
    if (!Array.isArray(restaurants) || restaurants.length === 0) return;

    // cache restaurants for dish cards
    restaurants.forEach(r => {
        if (r && r.id) restaurantsCache[r.id] = r;
    });

    restaurants.forEach(r => {
        if (!r || !r.id || !Array.isArray(r.dishes)) return;
        r.dishes.forEach(d => {
            if (!d || !d.id) return;
            const dishId = Number(d.id);
            if (!dishId) return;

            const existing = allModeDishIndex.get(dishId);
            if (!existing) {
                allModeDishIndex.set(dishId, {
                    id: dishId,
                    name: d.name,
                    category: d.category,
                    price: typeof d.price === 'number' ? d.price : Number(d.price || 0),
                    image_url: d.image_url,
                    restaurantIds: new Set([Number(r.id)])
                });
            } else {
                existing.restaurantIds.add(Number(r.id));
            }
        });
    });
}

function _rebuildAllModeDishMatches() {
    const dishes = Array.from(allModeDishIndex.values()).map(d => ({
        id: d.id,
        name: d.name,
        category: d.category,
        price: typeof d.price === 'number' ? d.price : Number(d.price || 0),
        image_url: d.image_url,
        restaurants: Array.from(d.restaurantIds)
    }));

    dishes.sort((a, b) => (a.name || '').localeCompare((b.name || ''), 'ru'));
    allModeDishMatches = dishes;
    allModeDishesLimit = Math.min(allModeDishesLimit || DISHES_PER_PAGE, allModeDishMatches.length);
    foundDishes = allModeDishMatches.slice(0, allModeDishesLimit);
}

async function _loadMoreAllModeRestaurants() {
    if (!allModeLastQuery) return;
    if (!allModeRestaurantsHasMore || allModeRestaurantsIsLoading) return;

    allModeRestaurantsIsLoading = true;
    try {
        const nextPage = allModeRestaurantsPage + 1;
        const res = await _fetchDishesWithRestaurantsPage(allModeLastQuery, nextPage);

        const existingIds = new Set(allModeRestaurantsMatches.map(r => r.id));
        const appended = res.restaurants.filter(r => r && !existingIds.has(r.id));
        allModeRestaurantsMatches = [...allModeRestaurantsMatches, ...appended];

        _ingestAllModeRestaurants(appended);
        _rebuildAllModeDishMatches();

        allModeRestaurantsPage = nextPage;
        allModeRestaurantsTotal = res.total_restaurants;
        allModeRestaurantsHasMore = allModeRestaurantsPage * DISHES_PER_PAGE < allModeRestaurantsTotal;

        applyFilters();
    } catch (e) {
        console.error('❌ Error loading more all-mode restaurants:', e);
        allModeRestaurantsHasMore = false;
    } finally {
        allModeRestaurantsIsLoading = false;
    }
}

function _extendAllModeDishes() {
    if (!Array.isArray(allModeDishMatches) || allModeDishMatches.length === 0) return;
    if (foundDishes.length >= allModeDishMatches.length) return;

    const sidebarInner = _getSidebarInner();
    const prevScrollHeight = sidebarInner ? sidebarInner.scrollHeight : 0;
    const prevScrollTop = sidebarInner ? sidebarInner.scrollTop : 0;

    allModeDishesLimit = Math.min(allModeDishesLimit + DISHES_PER_PAGE, allModeDishMatches.length);
    foundDishes = allModeDishMatches.slice(0, allModeDishesLimit);
    displayResults();

    // Сохраняем позицию скролла (новые блюда добавляются перед ресторанами)
    if (sidebarInner) {
        const newScrollHeight = sidebarInner.scrollHeight;
        const delta = newScrollHeight - prevScrollHeight;
        if (delta > 0) sidebarInner.scrollTop = prevScrollTop + delta;
    }
}

async function _loadMoreDishesSearch() {
    if (!dishesLastQuery) return;
    if (!dishesHasMoreRestaurants || dishesIsLoadingMore) return;

    const sidebarInner = _getSidebarInner();
    const prevScrollTop = sidebarInner ? sidebarInner.scrollTop : 0;

    dishesIsLoadingMore = true;
    try {
        const nextPage = dishesSearchPage + 1;
        const res = await _fetchDishesWithRestaurantsPage(dishesLastQuery, nextPage);

        if (res.restaurants.length > 0) {
            const existingIds = new Set(originalRestaurantsWithDishes.map(r => r.id));
            const appended = res.restaurants.filter(r => !existingIds.has(r.id));
            originalRestaurantsWithDishes = [...originalRestaurantsWithDishes, ...appended];
        }

        dishesSearchPage = nextPage;
        dishesTotalRestaurants = res.total_restaurants;
        dishesHasMoreRestaurants = dishesSearchPage * DISHES_PER_PAGE < dishesTotalRestaurants;

        applyFilters();
        if (sidebarInner) sidebarInner.scrollTop = prevScrollTop;
    } catch (e) {
        console.error('❌ Error loading more dish results:', e);
        showNotification('Ошибка подгрузки блюд: ' + e.message, 'error');
        dishesHasMoreRestaurants = false;
    } finally {
        dishesIsLoadingMore = false;
    }
}

async function handleSearch() {
    const query = document.getElementById('searchInput').value.trim();
    filters.search = query;
    activeDishId = null;

    if (!query) {
        // Если поиск очищен, перезагружаем все рестораны
        currentPage = 1;
        hasMoreRestaurants = true;
        await loadRestaurants();
        return;
    }

    showLoading(true);

    try {
        const searchLower = query.toLowerCase();

        if (filters.searchType === 'restaurants') {
            // Поиск ресторанов через API
            currentPage = 1;
            hasMoreRestaurants = true;
            await loadRestaurants();
            foundDishes = [];

            if (filteredRestaurants.length === 0) {
                showNotification('Рестораны не найдены', 'info');
            }
            
        } else if (filters.searchType === 'dishes') {
            // НОВАЯ ЛОГИКА: используем новый API для получения ресторанов с блюдами
            try {
                console.log('🔍 Searching dishes:', query);
                dishesLastQuery = query;
                dishesSearchPage = 1;
                const res = await _fetchDishesWithRestaurantsPage(query, 1);

                dishesTotalRestaurants = res.total_restaurants;
                dishesHasMoreRestaurants = dishesSearchPage * DISHES_PER_PAGE < dishesTotalRestaurants;

                originalRestaurantsWithDishes = res.restaurants;
                restaurantsWithDishes = res.restaurants;
                filteredRestaurants = res.restaurants;

                if (restaurantsWithDishes.length === 0) {
                    showNotification('Блюда не найдены', 'info');
                } else {
                    showNotification(
                        `Найдено ${res.total_dishes} блюд в ${res.total_restaurants} ресторанах`,
                        'success'
                    );
                }
            } catch (e) {
                console.error('❌ Error searching dishes with restaurants:', e);
                originalRestaurantsWithDishes = [];
                restaurantsWithDishes = [];
                filteredRestaurants = [];
                showNotification('Ошибка поиска блюд: ' + e.message, 'error');
                dishesHasMoreRestaurants = false;
                dishesLastQuery = '';
            }
            
            // Сбрасываем старые переменные
            foundDishes = [];
            selectedDish = null;
            activeDishId = null;
            
        } else {
            // Поиск "Все": ищем блюда по всей базе и получаем рестораны, где они есть
            // (не ограничиваемся поиском по названию ресторана)
            _resetAllModeServerSearch();
            restaurantsWithDishes = [];
            originalRestaurantsWithDishes = [];
            foundDishes = [];
            allModeDishMatches = [];
            allModeDishesLimit = DISHES_PER_PAGE;

            try {
                allModeLastQuery = query;
                allModeRestaurantsPage = 1;
                // 1) Dish-based search (restaurants that have the dish)
                const res = await _fetchDishesWithRestaurantsPage(query, 1);

                // 2) Restaurant-name/address search (so "Все" also finds restaurants by their name)
                let nameRestaurants = [];
                try {
                    const nameRes = await _fetchRestaurantsSearchPage(query, 1);
                    nameRestaurants = Array.isArray(nameRes.restaurants) ? nameRes.restaurants : [];
                } catch (e) {
                    console.warn('⚠️ All-mode restaurant-name search failed:', e);
                }

                allModeRestaurantsTotal = res.total_restaurants;
                allModeRestaurantsHasMore = allModeRestaurantsPage * DISHES_PER_PAGE < allModeRestaurantsTotal;

                // Merge restaurants from both sources (unique by id)
                const mergedById = new Map();
                (nameRestaurants || []).forEach(r => {
                    if (r && r.id) mergedById.set(Number(r.id), r);
                });
                (res.restaurants || []).forEach(r => {
                    if (r && r.id && !mergedById.has(Number(r.id))) mergedById.set(Number(r.id), r);
                });
                allModeRestaurantsMatches = Array.from(mergedById.values());

                // Dish cards rely on restaurants with dishes
                _ingestAllModeRestaurants(res.restaurants);
                _rebuildAllModeDishMatches();

                // filteredRestaurants здесь нужен для первичного рендера (applyFilters дальше отфильтрует правильно)
                filteredRestaurants = [...allModeRestaurantsMatches];

                if (allModeRestaurantsMatches.length === 0 && foundDishes.length === 0) {
                    showNotification('Ничего не найдено', 'info');
                } else {
                    if (foundDishes.length === 0 && allModeRestaurantsMatches.length > 0) {
                        showNotification(
                            `Найдено ${allModeRestaurantsMatches.length} ресторанов`,
                            'success'
                        );
                    } else {
                        showNotification(
                            `Найдено ${res.total_dishes} блюд в ${res.total_restaurants} ресторанах`,
                            'success'
                        );
                    }
                }
            } catch (e) {
                console.error('❌ Error searching all-mode dishes/restaurants:', e);
                _resetAllModeServerSearch();
                filteredRestaurants = [];
                foundDishes = [];
                allModeDishMatches = [];
                showNotification('Ошибка поиска: ' + e.message, 'error');
            }
        }

        applyFilters();
    } catch (e) {
        console.error('Search error:', e);
        showNotification('Ошибка поиска', 'error');
        applyFilters();
    } finally {
        showLoading(false);
    }
}

function filterByType(type) {
    const target = _getFiltersTarget();
    target.type = type;

    document.querySelectorAll('[data-type]').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.type === type);
    });
}

function filterByRating(value) {
    const ratingValue = parseFloat(value);
    const target = _getFiltersTarget();
    target.minRating = ratingValue;
    document.getElementById('ratingValue').textContent = ratingValue.toFixed(1);
    // update visual fill for the slider
    const el = document.getElementById('ratingSlider');
    if (el) updateRangeFill(el);
}

function filterByRadius(value) {
    const radiusValue = parseInt(value, 10);
    const target = _getFiltersTarget();
    target.maxRadius = radiusValue;
    document.getElementById('radiusValue').textContent = radiusValue;
    // update visual fill for the slider
    const el = document.getElementById('radiusSlider');
    if (el) updateRangeFill(el);
}

function filterByPrice(value) {
    const priceValue = parseInt(value, 10);
    const target = _getFiltersTarget();
    target.minPrice = priceValue;
    const elDisplay = document.getElementById('priceValue');
    if (elDisplay) elDisplay.textContent = priceValue.toLocaleString('ru-RU') + ' ₸';
    // update visual fill
    const el = document.getElementById('priceSlider');
    if (el) updateRangeFill(el);
}

// Working Hours Filter
let workingHoursMode = 'any'; // 'any', 'now', '24h', 'custom'
let selectedDays = [];
let selectedTimeFrom = '00:00';
let selectedTimeTo = '23:59';

function setWorkingHoursMode(mode) {
    if (_isFiltersDrawerOpen() && _filtersDraftWH) {
        _filtersDraftWH.mode = mode;
        if (mode !== 'custom') {
            _filtersDraftWH.days = [];
        }
    } else {
        workingHoursMode = mode;
    }
    
    // Update button states
    document.querySelectorAll('.working-hours-filter .filter-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
    
    // Show/hide custom controls
    const customDiv = document.getElementById('customWorkingHours');
    if (customDiv) {
        customDiv.style.display = mode === 'custom' ? 'block' : 'none';
    }
    
    // Reset custom selections when switching modes
    if (mode !== 'custom') {
        if (_isFiltersDrawerOpen() && _filtersDraftWH) {
            document.querySelectorAll('.day-btn').forEach(btn => btn.classList.remove('active'));
        } else {
            selectedDays = [];
            document.querySelectorAll('.day-btn').forEach(btn => btn.classList.remove('active'));
        }
    }

    // Фильтрация применяется только по кнопке "Применить"
}

function toggleDay(day) {
    const btn = event.target;
    const wh = _getWorkingHoursTarget();
    const days = Array.isArray(wh.days) ? wh.days : [];
    const index = days.indexOf(day);
    
    if (index > -1) {
        days.splice(index, 1);
        btn.classList.remove('active');
    } else {
        days.push(day);
        btn.classList.add('active');
    }

    if (_isFiltersDrawerOpen() && _filtersDraftWH) {
        _filtersDraftWH.days = days;
    } else {
        selectedDays = days;
    }
    
    filterByWorkingHours();
}

function filterByWorkingHours() {
    const from = document.getElementById('timeFrom')?.value || '00:00';
    const to = document.getElementById('timeTo')?.value || '23:59';

    if (_isFiltersDrawerOpen() && _filtersDraftWH) {
        _filtersDraftWH.timeFrom = from;
        _filtersDraftWH.timeTo = to;
    } else {
        selectedTimeFrom = from;
        selectedTimeTo = to;
    }

    // Фильтрация применяется только по кнопке "Применить"
}

function checkRestaurantWorkingHours(restaurant) {
    if (workingHoursMode === 'any') return true;

    // Some API responses (e.g. dish-search) may not include working_hours.
    // In that case, do not filter the restaurant out just because the data is missing.
    if (!restaurant || !restaurant.working_hours) return true;
    
    if (workingHoursMode === 'now') {
        // Check if restaurant is open now
        const now = new Date();
        const currentDay = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'][now.getDay()];
        const currentTime = now.getHours() * 60 + now.getMinutes(); // minutes from midnight
        
        if (restaurant.working_hours && restaurant.working_hours[currentDay]) {
            const hours = restaurant.working_hours[currentDay];
            if (hours.closed) return false;
            
            const openTime = parseTime(hours.open);
            const closeTime = parseTime(hours.close);
            
            if (closeTime < openTime) {
                // Crosses midnight (e.g., 22:00-02:00)
                return currentTime >= openTime || currentTime <= closeTime;
            }
            return currentTime >= openTime && currentTime <= closeTime;
        }
        return false;
    }
    
    if (workingHoursMode === '24h') {
        // Check if restaurant is 24/7
        const allDays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
        return allDays.every(day => {
            const hours = restaurant.working_hours[day];
            return hours && hours.open === '00:00' && hours.close === '23:59';
        });
    }
    
    if (workingHoursMode === 'custom' && selectedDays.length > 0) {
        // Check if restaurant is open on selected days and time range
        const fromMinutes = parseTime(selectedTimeFrom);
        const toMinutes = parseTime(selectedTimeTo);
        
        return selectedDays.some(day => {
            if (!restaurant.working_hours || !restaurant.working_hours[day]) return false;
            
            const hours = restaurant.working_hours[day];
            if (hours.closed) return false;
            
            const openTime = parseTime(hours.open);
            const closeTime = parseTime(hours.close);
            
            // Check if requested time range overlaps with restaurant hours
            if (closeTime < openTime) {
                // Restaurant crosses midnight
                return (fromMinutes >= openTime || toMinutes <= closeTime);
            }
            
            return (fromMinutes >= openTime && fromMinutes <= closeTime) ||
                   (toMinutes >= openTime && toMinutes <= closeTime) ||
                   (fromMinutes <= openTime && toMinutes >= closeTime);
        });
    }
    
    return true;
}

function parseTime(timeStr) {
    if (!timeStr) return 0;
    const [hours, minutes] = timeStr.split(':').map(Number);
    return hours * 60 + minutes;
}

function sortResults(sortBy, resultsArray = filteredRestaurants, updateUI = true) {
    const target = _getFiltersTarget();
    target.sortBy = sortBy;

    if (updateUI) {
        document.querySelectorAll('[data-sort]').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.sort === sortBy);
        });
    }

    // While drawer is open, do not mutate/sort currently displayed results.
    // Sorting will take effect after user clicks "Применить".
    if (_isFiltersDrawerOpen() && updateUI) {
        return;
    }

    resultsArray.sort((a, b) => {
        switch (sortBy) {
            case 'rating':
                return (b.rating || 0) - (a.rating || 0);
            case 'distance': {
                if (!userLocation) return 0;
                const distA = calculateDistance(
                    userLocation.lat,
                    userLocation.lng,
                    a.latitude,
                    a.longitude
                );
                const distB = calculateDistance(
                    userLocation.lat,
                    userLocation.lng,
                    b.latitude,
                    b.longitude
                );
                return distA - distB;
            }
            case 'name':
                return (a.name || '').localeCompare(b.name || '');
            default:
                return 0;
        }
    });

    if (updateUI && resultsArray === filteredRestaurants) {
        displayResults();
    }
}

// ========================
//  LOCATION & ROUTES
// ========================

function getUserLocation() {
    if (userLocation) {
        // выключаем геолокацию
        userLocation = null;
        if (userMarker) {
            userMarker.setMap(null);
            userMarker = null;
        }
        document.getElementById('locationBtn').classList.remove('active');
        showNotification('Местоположение отключено', 'info');
        applyFilters();
        return;
    }

    if (!navigator.geolocation) {
        showNotification('Геолокация не поддерживается', 'error');
        return;
    }

    showNotification(t('notifications.location'), 'info');

    navigator.geolocation.getCurrentPosition(
        pos => {
            userLocation = {
                lat: pos.coords.latitude,
                lng: pos.coords.longitude
            };

            if (userMarker) {
                userMarker.setMap(null);
            }

            userMarker = new google.maps.Marker({
                position: userLocation,
                map,
                icon: {
                    path: google.maps.SymbolPath.CIRCLE,
                    scale: 8,
                    fillColor: '#ff0000',
                    fillOpacity: 1,
                    strokeColor: '#ffffff',
                    strokeWeight: 2
                },
                title: 'Вы здесь'
            });

            map.setCenter(userLocation);
            map.setZoom(14);

            document.getElementById('locationBtn').classList.add('active');
            showNotification(t('notifications.locationSuccess'), 'success');

            applyFilters();
            updateNearestDistance();
        },
        err => {
            console.error(err);
            showNotification(t('notifications.locationError'), 'error');
        }
    );
}

function calculateDistance(lat1, lon1, lat2, lon2) {
    const R = 6371;
    const dLat = ((lat2 - lat1) * Math.PI) / 180;
    const dLon = ((lon2 - lon1) * Math.PI) / 180;
    const a =
        Math.sin(dLat / 2) * Math.sin(dLat / 2) +
        Math.cos((lat1 * Math.PI) / 180) *
            Math.cos((lat2 * Math.PI) / 180) *
            Math.sin(dLon / 2) *
            Math.sin(dLon / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c;
}

// Update the visual filled portion of a range input using CSS variable --progress
function updateRangeFill(el) {
    try {
        const min = Number(el.min || 0);
        const max = Number(el.max || 100);
        const val = Number(el.value || 0);
        const pct = (max > min) ? ((val - min) / (max - min)) * 100 : 0;
        el.style.setProperty('--progress', pct + '%');
    } catch (e) {
        // fail silently
        console.error('updateRangeFill error', e);
    }
}

// Attach listeners to update fills interactively
document.addEventListener('DOMContentLoaded', function () {
    const rating = document.getElementById('ratingSlider');
    const radius = document.getElementById('radiusSlider');
    const price = document.getElementById('priceSlider');
    if (rating) {
        rating.addEventListener('input', function (e) { updateRangeFill(e.target); });
        updateRangeFill(rating);
    }
    if (radius) {
        radius.addEventListener('input', function (e) { updateRangeFill(e.target); });
        updateRangeFill(radius);
    }
    if (price) {
        price.addEventListener('input', function (e) { updateRangeFill(e.target); });
        // initialize display value
        const pv = document.getElementById('priceValue');
        if (pv) pv.textContent = Number(price.value).toLocaleString('ru-RU') + ' ₸';
        updateRangeFill(price);
    }
});

function findNearest() {
    if (!userLocation) {
        getUserLocation();
        return;
    }

    let nearest = null;
    let minDistance = Infinity;

    allRestaurants.forEach(r => {
        if (!r.latitude || !r.longitude) return;
        const d = calculateDistance(
            userLocation.lat,
            userLocation.lng,
            r.latitude,
            r.longitude
        );
        if (d < minDistance) {
            minDistance = d;
            nearest = r;
        }
    });

    if (nearest) {
        focusRestaurant(nearest.id);
        showNotification(
            `${t('notifications.nearest')}: ${nearest.name} (${minDistance.toFixed(1)} км)`,
            'success'
        );
    }
}

function focusRestaurant(id) {
    // Ищем ресторан в разных массивах (зависит от режима поиска)
    let restaurant = allRestaurants.find(r => r.id === id);
    
    // Если не нашли в allRestaurants, ищем в restaurantsWithDishes (режим поиска блюд)
    if (!restaurant && restaurantsWithDishes.length > 0) {
        restaurant = restaurantsWithDishes.find(r => r.id === id);
    }
    
    // Если не нашли в restaurantsWithDishes, ищем в filteredRestaurants
    if (!restaurant) {
        restaurant = filteredRestaurants.find(r => r.id === id);
    }
    
    if (!restaurant) {
        showNotification('Ресторан не найден', 'error');
        return;
    }
    
    if (!restaurant.latitude || !restaurant.longitude) {
        showNotification('У этого ресторана нет координат на карте', 'warning');
        return;
    }

    selectedRestaurant = restaurant;

    // Открываем полную панель с деталями вместо простого popup
    openRestaurantDetails(id);
}

function focusDishRestaurants(dishId) {
    const dish = allDishes.find(d => d.id === dishId);
    if (!dish || !Array.isArray(dish.restaurants) || dish.restaurants.length === 0) {
        showNotification('Для этого блюда пока нет ресторанов', 'info');
        return;
    }

    activeDishId = dishId;

    const restaurants = allRestaurants.filter(r => dish.restaurants.includes(r.id));
    if (restaurants.length === 0) {
        showNotification('Рестораны не найдены', 'info');
        return;
    }

    filteredRestaurants = restaurants;
    displayMarkers();
    displayResults();

    const first = restaurants[0];
    if (first.latitude && first.longitude) {
        map.setCenter({ lat: first.latitude, lng: first.longitude });
        map.setZoom(15);
    }
}

// ========================
//  ROUTES (маршруты)
// ========================

function showRoute(id) {
    if (!userLocation) {
        showNotification(t('notifications.needLocation'), 'error');
        return;
    }

    const restaurant = allRestaurants.find(r => r.id === id);
    if (!restaurant) return;

    // Показываем модальное окно с выбором типа маршрута
    showRouteTypeModal(restaurant);
}

function showRouteTypeModal(restaurant) {
    // Создаем модальное окно с выбором транспорта
    const modalHtml = `
        <div class="route-modal" id="routeModal">
            <div class="route-modal-content">
                <div class="route-modal-header">
                    <h3>Выберите способ передвижения</h3>
                    <button class="close-modal" onclick="closeRouteModal()">&times;</button>
                </div>
                <div class="route-modal-body">
                    <button class="route-type-btn" onclick="buildRoute(${restaurant.id}, 'driving')">
                        <span class="route-icon">🚗</span>
                        <span class="route-label">На машине</span>
                    </button>
                    <button class="route-type-btn" onclick="buildRoute(${restaurant.id}, 'walking')">
                        <span class="route-icon">🚶</span>
                        <span class="route-label">Пешком</span>
                    </button>
                    <button class="route-type-btn" onclick="buildRoute(${restaurant.id}, 'transit')">
                        <span class="route-icon">🚌</span>
                        <span class="route-label">На автобусе</span>
                    </button>
                </div>
            </div>
        </div>
    `;

    // Удаляем старое модальное окно если есть
    const oldModal = document.getElementById('routeModal');
    if (oldModal) oldModal.remove();

    // Добавляем новое
    document.body.insertAdjacentHTML('beforeend', modalHtml);
}

function closeRouteModal() {
    const modal = document.getElementById('routeModal');
    if (modal) modal.remove();
}

function clearCurrentRoutes() {
    // Очищаем старые маршруты
    if (directionsRenderer) {
        directionsRenderer.set('directions', null);
    }
    if (routeLine) {
        routeLine.setMap(null);
        routeLine = null;
    }
    // Очищаем автобусные линии
    currentBusPolylines.forEach(poly => poly.setMap(null));
    currentBusPolylines = [];
    
    // Удаляем легенду маршрутов
    const legend = document.getElementById('routeLegend');
    if (legend) legend.remove();
}

async function buildRoute(id, mode) {
    closeRouteModal();
    clearCurrentRoutes();

    if (!userLocation) {
        showNotification('Сначала определите своё местоположение', 'error');
        return;
    }

    const restaurant = allRestaurants.find(r => r.id === id);
    if (!restaurant) return;

    currentRouteMode = mode;
    showNotification('Строим маршрут...', 'info');

    const origin = { lat: userLocation.lat, lng: userLocation.lng };
    const destination = { lat: restaurant.latitude, lng: restaurant.longitude };

    if (mode === 'transit') {
        // Используем свой расчёт по автобусным маршрутам
        await buildBusRoute(origin, destination, restaurant);
    } else {
        // Используем Google Directions API для машины и пешком
        const travelMode = mode === 'driving' 
            ? google.maps.TravelMode.DRIVING 
            : google.maps.TravelMode.WALKING;

        directionsService.route(
            {
                origin,
                destination,
                travelMode: travelMode
            },
            (result, status) => {
                if (status === google.maps.DirectionsStatus.OK) {
                    directionsRenderer.setDirections(result);

                    const leg = result.routes[0].legs[0];
                    const distanceKm = leg.distance.value / 1000;
                    const durationMin = Math.round(leg.duration.value / 60);

                    const modeText = mode === 'driving' ? '🚗 На машине' : '🚶 Пешком';
                    showNotification(
                        `${modeText}: ${distanceKm.toFixed(1)} км, ~${durationMin} мин`,
                        'success'
                    );
                } else {
                    console.error('Directions error:', status);
                    showNotification('Не удалось построить маршрут', 'error');

                    // Показываем прямую линию как запасной вариант
                    routeLine = new google.maps.Polyline({
                        path: [origin, destination],
                        strokeColor: mode === 'driving' ? '#4285f4' : '#34a853',
                        strokeOpacity: 0.7,
                        strokeWeight: 4,
                        geodesic: true
                    });
                    routeLine.setMap(map);

                    const bounds = new google.maps.LatLngBounds();
                    bounds.extend(origin);
                    bounds.extend(destination);
                    map.fitBounds(bounds);

                    const distance = calculateDistance(
                        origin.lat,
                        origin.lng,
                        destination.lat,
                        destination.lng
                    );
                    showNotification(`Прямая линия: ${distance.toFixed(1)} км`, 'info');
                }
            }
        );
    }
}

async function buildBusRoute(origin, destination, restaurant) {
    try {
        const url = `/api/bus_route_calculation.php?user_lat=${origin.lat}&user_lng=${origin.lng}&dest_lat=${destination.lat}&dest_lng=${destination.lng}`;
        const response = await fetch(url);

        if (!response.ok) {
            let body = '';
            try {
                body = await response.text();
            } catch {}
            console.error('Bus route API HTTP error:', response.status, body.slice(0, 800));
            showNotification('Ошибка при расчёте автобусного маршрута', 'error');
            return;
        }

        const responseClone = response.clone();
        let data;
        try {
            data = await response.json();
        } catch (e) {
            let body = '';
            try {
                body = await responseClone.text();
            } catch {}
            console.error('Bus route API invalid JSON:', e, body.slice(0, 800));
            showNotification('Ошибка при расчёте автобусного маршрута', 'error');
            return;
        }

        if (data.error) {
            showNotification('Ошибка расчёта маршрута: ' + data.message, 'error');
            return;
        }

        // Проверяем есть ли прямые маршруты или с пересадками
        const directRoutes = data.direct_routes || [];
        const transferRoutes = data.routes_with_transfers || [];

        if (directRoutes.length === 0 && transferRoutes.length === 0) {
            showNotification('Автобусные маршруты не найдены. Попробуйте другой способ передвижения.', 'info');
            return;
        }

        // 🆕 Показываем список всех вариантов маршрутов для выбора
        showRouteVariants(directRoutes, transferRoutes, origin, destination);

    } catch (error) {
        console.error('Bus route error:', error);
        showNotification('Ошибка при расчёте автобусного маршрута', 'error');
    }
}

// Функция для расчета расстояния маршрута по точкам (в км)
function calculateRouteDistance(points) {
    if (!points || points.length < 2) return 0;
    let totalDistance = 0;
    for (let i = 0; i < points.length - 1; i++) {
        totalDistance += calculateDistance(
            points[i].lat,
            points[i].lng,
            points[i + 1].lat,
            points[i + 1].lng
        );
    }
    return totalDistance;
}

// 🆕 Функция для показа вариантов маршрутов
function showRouteVariants(directRoutes, transferRoutes, origin, destination) {
    // Удаляем старое окно если есть
    const oldVariants = document.getElementById('routeVariantsModal');
    if (oldVariants) oldVariants.remove();

    let html = '<div class="route-variants-modal" id="routeVariantsModal">';
    html += '<div class="route-variants-content">';
    html += '<div class="route-variants-header">';
    html += '<h3>🚌 Выберите вариант маршрута</h3>';
    html += '<button class="close-variants-btn" onclick="closeRouteVariants()">✕</button>';
    html += '</div>';
    html += '<div class="route-variants-list">';

    // Прямые маршруты (без пересадок)
    if (directRoutes.length > 0) {
        html += '<div class="variants-section">';
        html += '<h4>🚍 Прямые маршруты (без пересадок)</h4>';
        directRoutes.forEach((route, index) => {
            const walkStartM = (route.walk_to_start * 1000).toFixed(0);
            const walkEndM = (route.walk_from_end * 1000).toFixed(0);
            
            // Расчет времени:
            // - Пешком: расстояние в км × 12 мин/км (скорость ~5 км/ч)
            // - На автобусе: расстояние по маршруту в км × 60 мин / 17.5 км/ч = × 3.43 мин/км
            // - Плюс задержки на остановках: примерно 1 остановка на 500 метров = расстояние * 2 остановки/км
            const busRouteDistance = calculateRouteDistance(route.route_points);
            const walkTimeMin = (route.walk_to_start + route.walk_from_end) * 12;
            const busTimeMin = busRouteDistance * 3.43; // 17.5 км/ч средняя скорость
            const estimatedStops = Math.max(2, Math.round(busRouteDistance * 2)); // примерно 1 ост. на 500м
            const stopsDelayMin = estimatedStops * 0.5; // задержка на остановках
            const totalTimeMin = Math.round(walkTimeMin + busTimeMin + stopsDelayMin);
            
            console.log(`Маршрут №${route.bus_number || route.route_id}:`, {
                busRouteDistance: busRouteDistance.toFixed(2) + ' км',
                estimatedStops: estimatedStops + ' остановок',
                walkTimeMin: walkTimeMin.toFixed(1) + ' мин',
                busTimeMin: busTimeMin.toFixed(1) + ' мин',
                stopsDelayMin: stopsDelayMin.toFixed(1) + ' мин',
                totalTimeMin: totalTimeMin + ' мин',
                rawPointsCount: route.stops_count + ' (координат, не остановок)'
            });
            
            html += `<div class="route-variant-item" onclick="selectRouteVariant('direct', ${index})">`;
            html += `<div class="route-variant-bus">`;
            html += `<span class="bus-number" style="background: #FF6B6B;">№${route.bus_number || route.route_id}</span>`;
            html += `</div>`;
            html += `<div class="route-variant-details">`;
            html += `<div class="route-variant-time">⏱ ~${totalTimeMin} мин</div>`;
            html += `<div class="route-variant-walk">🚶 ${walkStartM}м + 🚏 ~${estimatedStops} ост. + 🚶 ${walkEndM}м</div>`;
            html += `</div>`;
            html += `<div class="route-variant-arrow">→</div>`;
            html += `</div>`;
        });
        html += '</div>';
    }

    // Маршруты с пересадками
    if (transferRoutes.length > 0) {
        html += '<div class="variants-section">';
        html += '<h4>🔄 С пересадками</h4>';
        transferRoutes.forEach((route, index) => {
            const segments = route.segments || [];
            const totalStops = route.total_stops || 0;
            
            // Расчет времени с учетом расстояний для каждого сегмента
            let totalTimeMin = 0;
            let totalEstimatedStops = 0;
            segments.forEach(seg => {
                const segDistance = calculateRouteDistance(seg.route_points);
                const segWalkTime = (seg.walk_to_start || 0) * 12 + (seg.walk_from_end || 0) * 12;
                const segBusTime = segDistance * 3.43; // 17.5 км/ч
                const segEstimatedStops = Math.max(2, Math.round(segDistance * 2)); // 1 ост. на 500м
                const segStopsDelay = segEstimatedStops * 0.5;
                totalTimeMin += segWalkTime + segBusTime + segStopsDelay;
                totalEstimatedStops += segEstimatedStops;
            });
            // Добавляем время на пересадки: 5 минут на каждую пересадку
            totalTimeMin += (segments.length - 1) * 5;
            // Добавляем время на переход между остановками при пересадке
            totalTimeMin += (route.transfer_distance || 0) * 12;
            totalTimeMin = Math.round(totalTimeMin);
            
            html += `<div class="route-variant-item" onclick="selectRouteVariant('transfer', ${index})">`;
            html += `<div class="route-variant-bus">`;
            
            // Показываем номера всех автобусов
            const colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'];
            segments.forEach((seg, i) => {
                const color = colors[i % colors.length];
                html += `<span class="bus-number" style="background: ${color};">№${seg.bus_number || seg.route_id}</span>`;
            });
            
            html += `</div>`;
            html += `<div class="route-variant-details">`;
            html += `<div class="route-variant-time">⏱ ~${totalTimeMin} мин</div>`;
            html += `<div class="route-variant-walk">🚏 ~${totalEstimatedStops} ост., ${segments.length} пересадка</div>`;
            html += `</div>`;
            html += `<div class="route-variant-arrow">→</div>`;
            html += `</div>`;
        });
        html += '</div>';
    }

    html += '</div>'; // route-variants-list
    html += '</div>'; // route-variants-content
    html += '</div>'; // route-variants-modal

    document.body.insertAdjacentHTML('beforeend', html);

    // Сохраняем данные для выбора
    window.currentRouteVariantsData = {
        directRoutes,
        transferRoutes,
        origin,
        destination
    };
}

// 🆕 Функция выбора варианта маршрута
function selectRouteVariant(type, index) {
    const data = window.currentRouteVariantsData;
    if (!data) return;

    closeRouteVariants();
    clearCurrentRoutes();

    if (type === 'direct') {
        const route = data.directRoutes[index];
        drawDirectBusRoute(route, data.origin, data.destination);
    } else if (type === 'transfer') {
        const route = data.transferRoutes[index];
        drawTransferBusRoute(route, data.origin, data.destination);
    }
}

// 🆕 Закрыть окно выбора вариантов
function closeRouteVariants() {
    const modal = document.getElementById('routeVariantsModal');
    if (modal) modal.remove();
}

function drawDirectBusRoute(route, origin, destination) {
    const colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'];
    const color = colors[0];

    // Рисуем линию от пользователя до первой остановки (пешком)
    const walkToStart = new google.maps.Polyline({
        path: [origin, { lat: route.start_stop.lat, lng: route.start_stop.lng }],
        strokeColor: '#666666',
        strokeOpacity: 0.7,
        strokeWeight: 3,
        strokeStyle: 'dashed',
        geodesic: true
    });
    walkToStart.setMap(map);
    currentBusPolylines.push(walkToStart);

    // Рисуем автобусный маршрут
    const busPath = route.route_points.map(p => ({ lat: p.lat, lng: p.lng }));
    const busLine = new google.maps.Polyline({
        path: busPath,
        strokeColor: color,
        strokeOpacity: 0.8,
        strokeWeight: 6,
        geodesic: true
    });
    busLine.setMap(map);
    currentBusPolylines.push(busLine);

    // Рисуем линию от конечной остановки до ресторана (пешком)
    const walkFromEnd = new google.maps.Polyline({
        path: [{ lat: route.end_stop.lat, lng: route.end_stop.lng }, destination],
        strokeColor: '#666666',
        strokeOpacity: 0.7,
        strokeWeight: 3,
        strokeStyle: 'dashed',
        geodesic: true
    });
    walkFromEnd.setMap(map);
    currentBusPolylines.push(walkFromEnd);

    // Добавляем маркеры остановок с номером автобуса
    addStopMarker(route.start_stop, '🚏 Посадка', color, route.bus_number || route.route_id);
    addStopMarker(route.end_stop, '🚏 Высадка', color, route.bus_number || route.route_id);

    // Показываем легенду
    showRouteLegend([{
        routeId: route.bus_number || route.route_id,
        color: color,
        stops: route.stops_count
    }], route.walk_to_start, route.walk_from_end);

    // Подгоняем карту под маршрут
    const bounds = new google.maps.LatLngBounds();
    bounds.extend(origin);
    bounds.extend(destination);
    busPath.forEach(p => bounds.extend(p));
    map.fitBounds(bounds);

    showNotification(
        `🚌 Маршрут №${route.bus_number || route.route_id}: ${route.stops_count} остановок`,
        'success'
    );
}

function drawTransferBusRoute(route, origin, destination) {
    const colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', '#F7DC6F', '#BB8FCE'];
    const segments = route.segments || [];
    const legendData = [];

    // Рисуем линию от пользователя до первой остановки (пешком)
    const firstSegment = segments[0];
    const walkToStart = new google.maps.Polyline({
        path: [origin, { lat: firstSegment.start_stop.lat, lng: firstSegment.start_stop.lng }],
        strokeColor: '#666666',
        strokeOpacity: 0.7,
        strokeWeight: 3,
        strokeStyle: 'dashed',
        geodesic: true
    });
    walkToStart.setMap(map);
    currentBusPolylines.push(walkToStart);

    const bounds = new google.maps.LatLngBounds();
    bounds.extend(origin);
    bounds.extend(destination);

    // Рисуем каждый сегмент своим цветом
    segments.forEach((segment, index) => {
        const color = colors[index % colors.length];
        const busPath = segment.route_points.map(p => ({ lat: p.lat, lng: p.lng }));
        
        const busLine = new google.maps.Polyline({
            path: busPath,
            strokeColor: color,
            strokeOpacity: 0.8,
            strokeWeight: 6,
            geodesic: true
        });
        busLine.setMap(map);
        currentBusPolylines.push(busLine);

        // Добавляем маркеры остановок с номерами автобусов
        addStopMarker(segment.start_stop, index === 0 ? '🚏 Посадка' : '🔄 Пересадка', color, segment.bus_number || segment.route_id);
        
        if (index === segments.length - 1) {
            addStopMarker(segment.end_stop, '🚏 Высадка', color, segment.bus_number || segment.route_id);
        }

        busPath.forEach(p => bounds.extend(p));

        legendData.push({
            routeId: segment.bus_number || segment.route_id,
            color: color,
            stops: segment.end_index - segment.start_index + 1
        });

        // Если есть следующий сегмент, рисуем линию пересадки
        if (index < segments.length - 1) {
            const nextSegment = segments[index + 1];
            const transferLine = new google.maps.Polyline({
                path: [
                    { lat: segment.end_stop.lat, lng: segment.end_stop.lng },
                    { lat: nextSegment.start_stop.lat, lng: nextSegment.start_stop.lng }
                ],
                strokeColor: '#666666',
                strokeOpacity: 0.7,
                strokeWeight: 3,
                strokeStyle: 'dashed',
                geodesic: true
            });
            transferLine.setMap(map);
            currentBusPolylines.push(transferLine);
        }
    });

    // Рисуем линию от последней остановки до ресторана (пешком)
    const lastSegment = segments[segments.length - 1];
    const walkFromEnd = new google.maps.Polyline({
        path: [{ lat: lastSegment.end_stop.lat, lng: lastSegment.end_stop.lng }, destination],
        strokeColor: '#666666',
        strokeOpacity: 0.7,
        strokeWeight: 3,
        strokeStyle: 'dashed',
        geodesic: true
    });
    walkFromEnd.setMap(map);
    currentBusPolylines.push(walkFromEnd);

    // Показываем легенду
    const walkStart = firstSegment.walk_to_start || 0;
    const walkEnd = lastSegment.walk_from_end || 0;
    showRouteLegend(legendData, walkStart, walkEnd);

    // Подгоняем карту
    map.fitBounds(bounds);

    const totalStops = route.total_stops || legendData.reduce((sum, l) => sum + l.stops, 0);
    showNotification(
        `🚌 Маршрут с ${segments.length} пересадкой: ${totalStops} остановок`,
        'success'
    );
}

function addStopMarker(stop, label, color, busNumber = null) {
    const marker = new google.maps.Marker({
        position: { lat: stop.lat, lng: stop.lng },
        map: map,
        icon: {
            path: google.maps.SymbolPath.CIRCLE,
            scale: 10,
            fillColor: color,
            fillOpacity: 1,
            strokeColor: '#ffffff',
            strokeWeight: 3
        },
        title: label + (stop.stop_name ? ': ' + stop.stop_name : ''),
        zIndex: 1000
    });
    
    // 🆕 Добавляем информационное окно с номером автобуса
    if (busNumber) {
        const infoContent = `
            <div style="padding: 8px; text-align: center;">
                <div style="font-size: 14px; font-weight: bold; margin-bottom: 5px;">${label}</div>
                <div style="display: inline-block; padding: 4px 12px; background: ${color}; color: white; border-radius: 12px; font-weight: bold;">
                    🚌 ${busNumber}
                </div>
                ${stop.stop_name ? `<div style="margin-top: 5px; font-size: 12px; color: #666;">${stop.stop_name}</div>` : ''}
            </div>
        `;
        
        const infoWindow = new google.maps.InfoWindow({
            content: infoContent
        });
        
        marker.addListener('click', () => {
            infoWindow.open(map, marker);
        });
    }
    
    currentBusPolylines.push({ setMap: (m) => marker.setMap(m) }); // Для очистки
}

function showRouteLegend(routesData, walkStart, walkEnd) {
    // Удаляем старую легенду
    const oldLegend = document.getElementById('routeLegend');
    if (oldLegend) oldLegend.remove();

    let legendHtml = '<div class="route-legend" id="routeLegend">';
    legendHtml += '<div class="route-legend-title">🚌 Ваш маршрут:</div>';
    
    if (walkStart > 0) {
        legendHtml += `<div class="route-legend-item">
            <span class="route-legend-line" style="background: #666; opacity: 0.5;"></span>
            <span>🚶 Пешком ${(walkStart * 1000).toFixed(0)}м до остановки</span>
        </div>`;
    }

    routesData.forEach((route, index) => {
        legendHtml += `<div class="route-legend-item">
            <span class="bus-number-legend" style="background: ${route.color};">№${route.routeId}</span>
            <span>Автобус ${route.routeId} — ${route.stops} ${route.stops === 1 ? 'остановка' : route.stops < 5 ? 'остановки' : 'остановок'}</span>
        </div>`;
        
        // Если есть следующий автобус, показываем пересадку
        if (index < routesData.length - 1) {
            legendHtml += `<div class="route-legend-item transfer-indicator">
                <span class="transfer-icon">🔄</span>
                <span>Пересадка (~3-5 мин)</span>
            </div>`;
        }
    });

    if (walkEnd > 0) {
        legendHtml += `<div class="route-legend-item">
            <span class="route-legend-line" style="background: #666; opacity: 0.5;"></span>
            <span>🚶 Пешком ${(walkEnd * 1000).toFixed(0)}м от остановки</span>
        </div>`;
    }

    legendHtml += '<button class="legend-close-btn" onclick="closeLegend()">Закрыть маршрут</button>';
    legendHtml += '</div>';
    document.body.insertAdjacentHTML('beforeend', legendHtml);
}

// 🆕 Закрыть легенду и очистить маршруты
function closeLegend() {
    const legend = document.getElementById('routeLegend');
    if (legend) legend.remove();
    clearCurrentRoutes();
}

// ========================
//  UI / MISC
// ========================

function toggleClusters() {
    useClusters = !useClusters;
    document
        .getElementById('clusterBtn')
        .classList.toggle('active', useClusters);
    // сейчас кластеризация символическая (без реального clustering)
    displayMarkers();
    showNotification(
        useClusters ? t('notifications.clusters') : t('notifications.clustersOff'),
        'info'
    );
}

function resetMap() {
    map.setCenter({ lat: ALMATY_CENTER[0], lng: ALMATY_CENTER[1] });
    map.setZoom(12);

    filters.search = '';
    filters.type = 'all';
    filters.minRating = 0;
    filters.maxRadius = 20;
    filters.sortBy = 'rating';
    filters.searchType = 'all';

    document.getElementById('searchInput').value = '';
    document.getElementById('ratingSlider').value = 0;
    document.getElementById('ratingValue').textContent = '0';
    document.getElementById('radiusSlider').value = 20;
    document.getElementById('radiusValue').textContent = '20';
    // reset price slider to default (no limit)
    const priceEl = document.getElementById('priceSlider');
    if (priceEl) {
        priceEl.value = 0;
        const pv = document.getElementById('priceValue');
        if (pv) pv.textContent = Number(priceEl.value).toLocaleString('ru-RU') + ' ₸';
        updateRangeFill(priceEl); // Обновляем прогресс-бар
    }

    // update slider fills
    const rs = document.getElementById('ratingSlider');
    const rads = document.getElementById('radiusSlider');
    if (rs) updateRangeFill(rs);
    if (rads) updateRangeFill(rads);

    document.querySelectorAll('[data-search-type]').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.searchType === 'all');
    });

    if (directionsRenderer) {
        directionsRenderer.set('directions', null);
    }
    if (routeLine) {
        routeLine.setMap(null);
        routeLine = null;
    }

    if (userLocation) {
        userLocation = null;
        if (userMarker) {
            userMarker.setMap(null);
            userMarker = null;
        }
        document.getElementById('locationBtn').classList.remove('active');
    }

    filteredRestaurants = [...allRestaurants];
    foundDishes = [];
    restaurantsWithDishes = [];
    originalRestaurantsWithDishes = [];
    activeDishId = null;
    selectedDish = null;

    applyFilters();
    updateSearchButton();

    showNotification('Все фильтры сброшены', 'success');
}

function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const toggleBtn = document.querySelector('.toggle-sidebar-btn');
    const icon = document.getElementById('toggleIcon');
    
    // Переключаем класс collapsed
    const isCollapsing = !sidebar.classList.contains('collapsed');
    
    if (isCollapsing) {
        // Закрываем sidebar
        sidebar.classList.add('collapsed');
        icon.textContent = '▶';
    } else {
        // Открываем sidebar
        sidebar.classList.remove('collapsed');
        icon.textContent = '◀';
    }
}

function updateStats() {
    // В режиме поиска блюд показываем статистику по ресторанам с найденными блюдами
    if (filters.searchType === 'dishes' && restaurantsWithDishes.length > 0) {
        document.getElementById('totalRestaurants').textContent = allRestaurants.length;
        document.getElementById('visibleRestaurants').textContent = restaurantsWithDishes.length;
    } else {
        document.getElementById('totalRestaurants').textContent = allRestaurants.length;
        document.getElementById('visibleRestaurants').textContent = filteredRestaurants.length;
    }
    updateNearestDistance(); // Обновляем расстояние до ближайшего ресторана
}

function updateNearestDistance() {
    const el = document.getElementById('userDistance');
    if (!userLocation) {
        el.textContent = '--';
        return;
    }

    let minDistance = Infinity;
    
    // В режиме поиска блюд ищем среди ресторанов с найденными блюдами
    const restaurantsToCheck = (filters.searchType === 'dishes' && restaurantsWithDishes.length > 0) 
        ? restaurantsWithDishes 
        : allRestaurants;

    restaurantsToCheck.forEach(r => {
        if (!r.latitude || !r.longitude) return;
        const d = calculateDistance(
            userLocation.lat,
            userLocation.lng,
            r.latitude,
            r.longitude
        );
        if (d < minDistance) minDistance = d;
    });

    if (minDistance === Infinity) {
        el.textContent = '--';
    } else {
        el.textContent = `${minDistance.toFixed(1)} км`;
    }
}

// ========================
//  HEADER BUTTONS
// ========================

// Показать все рестораны (сброс фильтров поиска)
function showAllRestaurants() {
    // Сбрасываем поиск и фильтры
    filters.search = '';
    filters.searchType = 'all';
    document.getElementById('searchInput').value = '';
    
    // Обновляем кнопки типа поиска
    document.querySelectorAll('[data-search-type]').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.searchType === 'all');
    });
    
    // Очищаем результаты поиска блюд
    restaurantsWithDishes = [];
    originalRestaurantsWithDishes = [];
    foundDishes = [];
    
    // Показываем все рестораны
    filteredRestaurants = [...allRestaurants];
    
    // Обновляем отображение
    displayResults();
    displayMarkers();
    updateStats();
    updateSearchButton();
    
    // Подгоняем карту под все маркеры
    if (markers.length > 0) {
        fitMapToMarkers();
    }
    
    showNotification('Показаны все рестораны', 'info');
}

// Показать ближайший ресторан и открыть его панель
function showNearestRestaurant() {
    if (!userLocation) {
        showNotification('Сначала определите ваше местоположение', 'warning');
        // Запрашиваем геолокацию
        getUserLocation();
        return;
    }
    
    // В режиме поиска блюд ищем среди ресторанов с найденными блюдами
    const restaurantsToSearch = (filters.searchType === 'dishes' && restaurantsWithDishes.length > 0) 
        ? restaurantsWithDishes 
        : (filteredRestaurants.length > 0 ? filteredRestaurants : allRestaurants);
    
    if (restaurantsToSearch.length === 0) {
        const message = filters.searchType === 'dishes' 
            ? 'Нет ресторанов с найденными блюдами' 
            : 'Нет доступных ресторанов';
        showNotification(message, 'error');
        return;
    }
    
    // Находим ближайший ресторан
    let nearestRestaurant = null;
    let minDistance = Infinity;
    
    restaurantsToSearch.forEach(r => {
        if (!r.latitude || !r.longitude) return;
        const d = calculateDistance(
            userLocation.lat,
            userLocation.lng,
            r.latitude,
            r.longitude
        );
        if (d < minDistance) {
            minDistance = d;
            nearestRestaurant = r;
        }
    });
    
    if (!nearestRestaurant) {
        showNotification('Не удалось найти ближайший ресторан', 'error');
        return;
    }
    
    // Открываем панель информации о ресторане
    openRestaurantDetails(nearestRestaurant.id);
    
    // Центрируем карту на ближайшем ресторане
    const position = { 
        lat: parseFloat(nearestRestaurant.latitude), 
        lng: parseFloat(nearestRestaurant.longitude) 
    };
    map.setCenter(position);
    map.setZoom(16);
    
    const dishInfo = filters.searchType === 'dishes' ? ' (с найденными блюдами)' : '';
    showNotification(`Ближайший: ${nearestRestaurant.name} (${minDistance.toFixed(1)} км)${dishInfo}`, 'success');
}

function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) overlay.style.display = show ? 'flex' : 'none';
}

function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    document.body.appendChild(notification);
    setTimeout(() => notification.remove(), 4000);
}

// делаем showNotification глобальным для restaurant-panel.js
window.showNotification = showNotification;

// делаем функции глобальными для использования в HTML
window.showAllRestaurants = showAllRestaurants;
window.showNearestRestaurant = showNearestRestaurant;
window.closeDishPanel = closeDishPanel;

// ========================
//  INIT
// ========================

function initMap() {
    // 1. Инициализируем карту
    map = new google.maps.Map(document.getElementById('map'), {
        center: { lat: ALMATY_CENTER[0], lng: ALMATY_CENTER[1] },
        zoom: 12,
        mapTypeControl: false,
        streetViewControl: false,
        fullscreenControl: true
    });

    // Автоматический запрос геолокации при загрузке (тихий режим)
    // Не показывает маркер, не центрирует карту, просто сохраняет координаты для расчета расстояний
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            pos => {
                userLocation = {
                    lat: pos.coords.latitude,
                    lng: pos.coords.longitude
                };
                console.log('Геолокация получена автоматически:', userLocation);
                
                // Активируем кнопку чтобы показать что геолокация включена
                const locationBtn = document.getElementById('locationBtn');
                if (locationBtn) {
                    locationBtn.classList.add('active');
                }
                
                // Обновляем статистику и фильтры с новым местоположением
                if (allRestaurants.length > 0) {
                    updateStats();
                    applyFilters();
                }
            },
            err => {
                // Тихо игнорируем ошибку - пользователь может включить геолокацию вручную кнопкой
                console.log('Автоматическая геолокация недоступна, используйте кнопку "Моё местоположение"');
            },
            {
                enableHighAccuracy: false, // Быстрее, экономит батарею
                timeout: 5000,
                maximumAge: 30000 // Кэш на 30 секунд
            }
        );
    }

    infoWindow = new google.maps.InfoWindow();
    directionsService = new google.maps.DirectionsService();
    directionsRenderer = new google.maps.DirectionsRenderer({
        suppressMarkers: true,
        preserveViewport: true,
        polylineOptions: {
            strokeColor: '#00ff66',
            strokeOpacity: 0.8,
            strokeWeight: 5
        }
    });
    directionsRenderer.setMap(map);

    // Наследуем наш PriceOverlay от google.maps.OverlayView
    if (typeof google !== 'undefined' && google.maps && google.maps.OverlayView) {
        Object.setPrototypeOf(PriceOverlay.prototype, google.maps.OverlayView.prototype);
    }

    // 2. Язык
    const savedLang = localStorage.getItem('language') || 'ru';
    currentLanguage = savedLang;
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.toggle('active', btn.textContent.toLowerCase() === savedLang);
    });

    updateTranslations();
    loadRestaurants();
    updateSearchButton();
    
    // Бесконечный скролл для списка ресторанов
    const sidebarInner = document.querySelector('.sidebar-inner');
    if (sidebarInner) {
        sidebarInner.addEventListener('scroll', () => {
            const scrollTop = sidebarInner.scrollTop;
            const scrollHeight = sidebarInner.scrollHeight;
            const clientHeight = sidebarInner.clientHeight;
            
            // Если прокрутили почти до конца (осталось 200px)
            if (scrollTop + clientHeight >= scrollHeight - 200) {
                // Режим "Блюда": подгружаем следующую страницу ресторанов с блюдами
                if (filters.searchType === 'dishes' && originalRestaurantsWithDishes.length > 0) {
                    _loadMoreDishesSearch();
                    return;
                }

                // Режим "Все": подгружаем ещё блюда (+20) и параллельно рестораны
                if (filters.searchType === 'all' && filters.search) {
                    const now = Date.now();
                    if (now - allModeDishesLoadTs > 400) {
                        allModeDishesLoadTs = now;
                        _extendAllModeDishes();
                    }

                    _loadMoreAllModeRestaurants();
                    return;
                }

                // Рестораны (обычная пагинация)
                if (!isLoadingMore && hasMoreRestaurants) {
                    console.log('Loading page', currentPage + 1, 'hasMore:', hasMoreRestaurants);
                    currentPage++;
                    loadRestaurants();
                }
            }
        });
    }

    // initialize slider fills
    const rs = document.getElementById('ratingSlider');
    const rads = document.getElementById('radiusSlider');
    const price = document.getElementById('priceSlider');
    if (rs) updateRangeFill(rs);
    if (rads) updateRangeFill(rads);
    if (price) {
        updateRangeFill(price);
        const pv = document.getElementById('priceValue');
        if (pv) pv.textContent = Number(price.value).toLocaleString('ru-RU') + ' ₸';
    }
    
    // Инициализация Bottom Sheet для мобильных
    initMobileBottomSheet();

    // Deep-link support: center map and open restaurant by URL params
    try {
        const params = new URLSearchParams(window.location.search);
        const latParam = parseFloat(params.get('lat'));
        const lngParam = parseFloat(params.get('lng'));
        const zoomParam = parseInt(params.get('zoom') || '0', 10);
        const restaurantIdParam = parseInt(params.get('restaurant_id') || '0', 10);

        let tempMarker = null;

        if (!isNaN(latParam) && !isNaN(lngParam)) {
            const pos = { lat: latParam, lng: lngParam };
            map.setCenter(pos);
            if (!isNaN(zoomParam) && zoomParam > 0) {
                map.setZoom(zoomParam);
            } else {
                map.setZoom(16);
            }
            // временный маркер, пока не загрузим данные ресторана
            tempMarker = new google.maps.Marker({
                position: pos,
                map: map,
                animation: google.maps.Animation.DROP
            });
        }

        if (!isNaN(restaurantIdParam) && restaurantIdParam > 0) {
            const tryOpen = () => {
                const r = restaurantsCache[restaurantIdParam] || allRestaurants.find(rr => rr.id === restaurantIdParam);
                if (r) {
                    openRestaurantDetails(restaurantIdParam);
                    if (tempMarker) { tempMarker.setMap(null); tempMarker = null; }
                    return true;
                }
                return false;
            };

            // сразу пробуем, затем ждём догрузку данных (до 8 секунд)
            if (!tryOpen()) {
                const started = Date.now();
                const timer = setInterval(() => {
                    if (tryOpen() || Date.now() - started > 8000) {
                        clearInterval(timer);
                    }
                }, 200);
            }
        }
    } catch (e) {
        console.warn('Deep-link init error:', e);
    }

}

// ========================
//  MOBILE BOTTOM SHEET
// ========================
function initMobileBottomSheet() {
    // Только для мобильных (< 768px)
    if (window.innerWidth >= 768) return;
    
    const sidebar = document.querySelector('.sidebar');
    const sidebarHeader = document.querySelector('.sidebar-header');
    const mapContainer = document.querySelector('.map-container');
    
    if (!sidebar || !sidebarHeader) return;
    
    let startY = 0;
    let currentY = 0;
    let isDragging = false;
    
    // Touch events для drag handle
    sidebarHeader.addEventListener('touchstart', (e) => {
        startY = e.touches[0].clientY;
        isDragging = true;
        sidebar.style.transition = 'none';
    });
    
    sidebarHeader.addEventListener('touchmove', (e) => {
        if (!isDragging) return;
        
        currentY = e.touches[0].clientY;
        const deltaY = currentY - startY;
        
        // Ограничиваем движение: от 0 (полностью открыт) до calc(100% - 80px) (collapsed)
        const maxTranslate = sidebar.offsetHeight - 80;
        let newTranslate = 0;
        
        if (sidebar.classList.contains('collapsed')) {
            // Если закрыт, открываем вверх (deltaY отрицательный)
            newTranslate = Math.max(0, Math.min(maxTranslate, maxTranslate + deltaY));
        } else {
            // Если открыт, закрываем вниз (deltaY положительный)
            newTranslate = Math.max(0, Math.min(maxTranslate, deltaY));
        }
        
        sidebar.style.transform = `translateY(${newTranslate}px)`;
    });
    
    sidebarHeader.addEventListener('touchend', () => {
        if (!isDragging) return;
        
        isDragging = false;
        sidebar.style.transition = 'transform 0.3s cubic-bezier(0.4, 0, 0.2, 1)';
        
        const deltaY = currentY - startY;
        
        // Определяем финальное состояние на основе направления свайпа
        if (Math.abs(deltaY) > 50) { // Минимальное движение 50px
            if (deltaY > 0) {
                // Свайп вниз - закрываем
                sidebar.classList.add('collapsed');
                sidebar.style.transform = '';
            } else {
                // Свайп вверх - открываем
                sidebar.classList.remove('collapsed');
                sidebar.style.transform = '';
            }
        } else {
            // Недостаточно движения - возвращаем в исходное состояние
            sidebar.style.transform = '';
        }
    });
    
    // Клик по header - toggle
    sidebarHeader.addEventListener('click', (e) => {
        // Игнорируем если это элемент управления (кнопка, поиск)
        if (e.target.closest('input, button, .search-container')) return;
        
        sidebar.classList.toggle('collapsed');
    });
    
    // Клик по карте - закрываем sidebar
    if (mapContainer) {
        mapContainer.addEventListener('click', () => {
            if (!sidebar.classList.contains('collapsed')) {
                sidebar.classList.add('collapsed');
            }
        });
    }
    
    // Реинициализация при изменении ориентации
    window.addEventListener('resize', () => {
        if (window.innerWidth >= 768) {
            // Убираем mobile стили на desktop
            sidebar.style.transform = '';
            sidebar.classList.remove('collapsed');
        }
    });
}

// ========================
//  PROFILE FUNCTIONS
// ========================
function goToProfile() {
    const currentUser = localStorage.getItem('restor1_currentUser');
    if (!currentUser) {
        window.location.href = '/registr_login/Registr_login_profile_mainPage.html';
        return;
    }

    // Всегда перенаправляем на универсальный профиль
    window.location.href = '/registr_login/user_profile.html';
}

// делаем initMap глобальной (для callback Google Maps)
window.initMap = initMap;
window.goToProfile = goToProfile;
// ========================
//  VIEWPORT + CONTROLS TUNING
// ========================
function setViewportVars() {
    try {
        // Fallback for dvh: set --vh to 1% of window.innerHeight
        const vh = window.innerHeight * 0.01;
        document.documentElement.style.setProperty('--vh', `${vh}px`);
        updateOverlayHeightVar();
        // Trigger map resize to keep tiles aligned
        if (typeof google !== 'undefined' && google.maps && map) {
            google.maps.event.trigger(map, 'resize');
        }
    } catch (e) { console.warn('setViewportVars error', e); }
}

function updateOverlayHeightVar() {
    try {
        const overlay = document.getElementById('mapOverlay');
        const isMobile = window.matchMedia('(max-width: 767px)').matches;
        const h = overlay && isMobile ? overlay.offsetHeight : 0;
        document.documentElement.style.setProperty('--overlay-height', `${h}px`);
    } catch (e) { /* noop */ }
}

// Recompute on orientation change and resize (throttled)
let _vhTimer = null;
window.addEventListener('resize', () => {
    clearTimeout(_vhTimer);
    _vhTimer = setTimeout(setViewportVars, 150);
});
window.addEventListener('orientationchange', () => {
    clearTimeout(_vhTimer);
    _vhTimer = setTimeout(setViewportVars, 200);
});

// Improve keyboard interactions on mobile
(() => {
    const input = document.getElementById('searchInput');
    if (!input) return;
    input.addEventListener('focus', () => {
        document.body.classList.add('keyboard-open');
        updateOverlayHeightVar();
    });
    input.addEventListener('blur', () => {
        document.body.classList.remove('keyboard-open');
        setTimeout(updateOverlayHeightVar, 100);
    });
})();

function scrollToMap() {
    const mapContainer = document.querySelector('.map-container');
    if (mapContainer) mapContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
}


// ========================
//  BOTTOM NAV
// ========================
function showFavorites() {
    try {
        // Ensure favorites loaded
        const favs = Array.from(favoriteRestaurantIds);
        if (favs.length === 0) {
            showNotification('Нет избранных ресторанов', 'info');
        }
        filters.searchType = 'restaurants';
        restaurantsWithDishes = [];
        foundDishes = [];
        filteredRestaurants = allRestaurants.filter(r => favoriteRestaurantIds.has(Number(r.id)));
        displayResults();
        updateStats();
    } catch (e) {
        console.warn('showFavorites error', e);
    }
}

function focusSearch() {
    const input = document.getElementById('searchInput');
    if (input) {
        input.focus({ preventScroll: false });
    }
    // Scroll to map overlay on mobile
    const overlay = document.getElementById('mapOverlay');
    if (overlay) overlay.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function setActiveTab(tab) {
    document.querySelectorAll('#bottomNav .nav-item').forEach(item => {
        item.classList.toggle('active', item.dataset.tab === tab);
    });
}

function initBottomNav() {
    const nav = document.getElementById('bottomNav');
    if (!nav) return;
    nav.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', () => {
            const tab = item.dataset.tab;
            setActiveTab(tab);
            switch (tab) {
                case 'home':
                    showAllRestaurants();
                    break;
                case 'search':
                    focusSearch();
                    break;
                case 'favorites':
                    showFavorites();
                    break;
                case 'profile':
                    goToProfile();
                    break;
            }
        });
    });
    // Default active tab
    setActiveTab('search');
}
