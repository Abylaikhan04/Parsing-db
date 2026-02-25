<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#3865f7">
    <title>Restor-One</title>
    <link rel="icon" href="assets/images/Logo.png" type="image/png">
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <!-- Header -->
    <div class="header">
        <a href="/registr_login/Registr_login_profile_mainPage.html" class="logo">
            <img src="../assets/images/Logo.png" alt="Logo" class="logo-icon" onerror="this.style.display='none'; this.nextElementSibling.style.marginLeft='0'">
            <span>Restor-1</span>
        </a>

        <div class="header-stats">
            <div class="stat-item clickable" onclick="showAllRestaurants()" title="Показать все заведения">
                <div class="stat-value" id="totalRestaurants">0</div>
                <div class="stat-label" data-i18n="stats.total">Заведений</div>
            </div>
            <div class="stat-item clickable" onclick="fitMapToMarkers()" title="Показать все на карте">
                <div class="stat-value" id="visibleRestaurants">0</div>
                <div class="stat-label" data-i18n="stats.visible">На карте</div>
            </div>
            <div class="stat-item clickable" onclick="showNearestRestaurant()" title="Показать ближайший">
                <div class="stat-value" id="userDistance">--</div>
                <div class="stat-label" data-i18n="stats.nearest">Ближайший</div>
            </div>
        </div>

        <div class="header-right">
            <!-- Language Selector -->
            <select class="language-selector" id="languageSelector" aria-label="Выбор языка">
                <option value="kz">KZ</option>
                <option value="ru">RU</option>
                <option value="en">EN</option>
            </select>

            <!-- Profile Icon -->
            <button class="profile-icon-btn" onclick="goToProfile()" title="Профиль">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                    <circle cx="12" cy="7" r="4"></circle>
                </svg>
            </button>
        </div>
    </div>

    <!-- Main Container -->
    <div class="main-container">
        <!-- Sidebar -->
        <div class="sidebar" id="sidebar">
            <div class="sidebar-inner">
                <div class="sidebar-header">
                    <div class="sidebar-title" data-i18n="sidebar.title">🔍 Поиск и фильтры</div>

                    <label for="searchInput" class="visually-hidden">
                        Поиск по ресторанам и блюдам
                    </label>
                    <div class="search-container">
                        <div class="search-input-wrap">
                            <input type="text" 
                                   class="search-input" 
                                   id="searchInput"
                                name="search"
                                   data-i18n-placeholder="search.placeholder"
                                   placeholder="Название, адрес, тип кухни..."
                                   oninput="updateSearchButton()"
                                   onkeypress="if(event.key === 'Enter') { handleSearch(); }">
                            <button class="clear-btn hidden" id="clearBtn" onclick="clearSearch()" title="Очистить" aria-label="Очистить поиск">
                                <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                                    <path d="M18.3 5.71a1 1 0 0 0-1.41 0L12 10.59 7.11 5.7A1 1 0 0 0 5.7 7.11L10.59 12l-4.89 4.89a1 1 0 1 0 1.41 1.41L12 13.41l4.89 4.89a1 1 0 0 0 1.41-1.41L13.41 12l4.89-4.89a1 1 0 0 0 0-1.4z" />
                                </svg>
                            </button>
                        </div>
                        <button class="search-btn" id="searchBtn" onclick="handleSearch()" title="Поиск">
                            🔍
                        </button>
                        <button class="filters-icon-btn" id="filtersIconBtn" type="button" onclick="openFilters()" title="Фильтры" aria-label="Фильтры">
                            <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                                <path d="M3 5h18l-7 8v5l-4 2v-7L3 5z"></path>
                            </svg>
                        </button>
                    </div>
                    <div class="search-type-container">
                        <div class="search-type-buttons">
                            <button class="search-type-btn active" data-search-type="all" data-i18n="search.all" onclick="setSearchType('all')">Все</button>
                            <button class="search-type-btn" data-search-type="restaurants" data-i18n="search.restaurants" onclick="setSearchType('restaurants')">Рестораны</button>
                            <button class="search-type-btn" data-search-type="dishes" data-i18n="search.dishes" onclick="setSearchType('dishes')">Блюда</button>
                        </div>
                        
                        <!-- Подсказка для поиска блюд -->
                        <div class="search-hint" id="searchHint" style="display: none;">
                            <small>💡 Введите одно или несколько блюд (например: "плов лагман манты" или "плов, лагман")</small>
                        </div>
                    </div>
                </div>

                <!-- Inline Filters Panel (NOT sticky; pushes results down) -->
                <div class="filters-inline" id="filtersInline" aria-hidden="true" hidden>
                    <div class="filters-inline-body" id="filtersInlineBody"></div>
                    <div class="filters-inline-footer">
                        <button class="filters-apply-btn" id="filtersInlineApplyBtn" type="button">Применить</button>
                    </div>
                </div>

                <!-- Filters -->
                <div class="filters-section">
                    <!-- Type Filter -->
                    <div class="filter-group">
                        <label class="filter-label" data-i18n="filters.type">🏪 Тип заведения</label>
                        <div class="filter-buttons" id="typeFilters">
                            <button class="filter-btn active" data-type="all" data-i18n="filters.all" onclick="filterByType('all')">Все</button>
                            <button class="filter-btn" data-type="Ресторан" data-i18n="filters.restaurant" onclick="filterByType('Ресторан')">Ресторан</button>
                            <button class="filter-btn" data-type="Кафе" data-i18n="filters.cafe" onclick="filterByType('Кафе')">Кафе</button>
                            <button class="filter-btn" data-type="Бар" data-i18n="filters.bar" onclick="filterByType('Бар')">Бар</button>
                        </div>
                    </div>

                    <!-- Rating Filter -->
                    <div class="filter-group">
                        <label class="filter-label" for="ratingSlider">
                            <span data-i18n="filters.rating">⭐ Минимальный рейтинг</span>:
                            <span id="ratingValue">0</span>
                        </label>
                        <div class="slider-container">
                            <input type="range" 
                                   class="slider" 
                                   id="ratingSlider"
                                   min="0" 
                                   max="5" 
                                   step="0.1" 
                                   value="0"
                                   oninput="filterByRating(this.value)">
                        </div>
                    </div>

                    <!-- Distance Filter -->
                    <div class="filter-group">
                        <label class="filter-label" for="radiusSlider">
                            <span data-i18n="filters.radius">📍 Радиус поиска</span>:
                            <span id="radiusValue">20</span>
                            <span data-i18n="units.km">км</span>
                        </label>
                        <div class="slider-container">
                            <input type="range" 
                                   class="slider" 
                                   id="radiusSlider"
                                   min="1" 
                                   max="20" 
                                   step="1" 
                                   value="20"
                                   oninput="filterByRadius(this.value)">
                        </div>
                    </div>

                    <!-- Price Filter -->
                    <div class="filter-group">
                        <label class="filter-label" for="priceSlider">
                            <span>💰 Минимальная средняя цена</span>:
                            <span id="priceValue">0</span>
                        </label>
                        <div class="slider-container">
                            <input type="range"
                                   class="slider"
                                   id="priceSlider"
                                   min="0"
                                   max="10000"
                                   step="100"
                                   value="0"
                                   oninput="filterByPrice(this.value)">
                        </div>
                    </div>

                    <!-- Working Hours Filter -->
                    <div class="filter-group">
                        <label class="filter-label">🕐 Часы работы</label>
                        <div class="working-hours-filter">
                            <div class="filter-buttons" style="margin-bottom: 10px;">
                                <button class="filter-btn active" onclick="setWorkingHoursMode('any')">Неважно</button>
                                <button class="filter-btn" onclick="setWorkingHoursMode('now')">Открыто сейчас</button>
                                <button class="filter-btn" onclick="setWorkingHoursMode('24h')">Круглосуточно</button>
                                <button class="filter-btn" onclick="setWorkingHoursMode('custom')">Рабочие дни</button>
                            </div>
                            <div id="customWorkingHours" style="display: none; margin-top: 10px;">
                                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 10px;">
                                    <button class="day-btn" data-day="monday" onclick="toggleDay('monday')">пн</button>
                                    <button class="day-btn" data-day="tuesday" onclick="toggleDay('tuesday')">вт</button>
                                    <button class="day-btn" data-day="wednesday" onclick="toggleDay('wednesday')">ср</button>
                                    <button class="day-btn" data-day="thursday" onclick="toggleDay('thursday')">чт</button>
                                    <button class="day-btn" data-day="friday" onclick="toggleDay('friday')">пт</button>
                                    <button class="day-btn" data-day="saturday" onclick="toggleDay('saturday')">сб</button>
                                    <button class="day-btn" data-day="sunday" onclick="toggleDay('sunday')">вс</button>
                                </div>
                                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
                                    <div>
                                        <label style="font-size: 0.8rem; color: #666;">С</label>
                                        <select id="timeFrom" class="time-select" onchange="filterByWorkingHours()">
                                            <option value="00:00">00:00</option>
                                            <option value="01:00">01:00</option>
                                            <option value="02:00">02:00</option>
                                            <option value="03:00">03:00</option>
                                            <option value="04:00">04:00</option>
                                            <option value="05:00">05:00</option>
                                            <option value="06:00">06:00</option>
                                            <option value="07:00">07:00</option>
                                            <option value="08:00">08:00</option>
                                            <option value="09:00">09:00</option>
                                            <option value="10:00">10:00</option>
                                            <option value="11:00">11:00</option>
                                            <option value="12:00">12:00</option>
                                            <option value="13:00">13:00</option>
                                            <option value="14:00">14:00</option>
                                            <option value="15:00">15:00</option>
                                            <option value="16:00">16:00</option>
                                            <option value="17:00">17:00</option>
                                            <option value="18:00">18:00</option>
                                            <option value="19:00">19:00</option>
                                            <option value="20:00">20:00</option>
                                            <option value="21:00">21:00</option>
                                            <option value="22:00">22:00</option>
                                            <option value="23:00">23:00</option>
                                        </select>
                                    </div>
                                    <div>
                                        <label style="font-size: 0.8rem; color: #666;">До</label>
                                        <select id="timeTo" class="time-select" onchange="filterByWorkingHours()">
                                            <option value="01:00">01:00</option>
                                            <option value="02:00">02:00</option>
                                            <option value="03:00">03:00</option>
                                            <option value="04:00">04:00</option>
                                            <option value="05:00">05:00</option>
                                            <option value="06:00">06:00</option>
                                            <option value="07:00">07:00</option>
                                            <option value="08:00">08:00</option>
                                            <option value="09:00">09:00</option>
                                            <option value="10:00">10:00</option>
                                            <option value="11:00">11:00</option>
                                            <option value="12:00">12:00</option>
                                            <option value="13:00">13:00</option>
                                            <option value="14:00">14:00</option>
                                            <option value="15:00">15:00</option>
                                            <option value="16:00">16:00</option>
                                            <option value="17:00">17:00</option>
                                            <option value="18:00">18:00</option>
                                            <option value="19:00">19:00</option>
                                            <option value="20:00">20:00</option>
                                            <option value="21:00">21:00</option>
                                            <option value="22:00">22:00</option>
                                            <option value="23:00">23:00</option>
                                            <option value="23:59" selected>23:59</option>
                                        </select>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Sort -->
                    <div class="filter-group">
                        <label class="filter-label" data-i18n="filters.sort">📊 Сортировка</label>
                        <div class="filter-buttons" id="sortButtons">
                            <button class="filter-btn active" data-sort="rating" data-i18n="sort.rating" onclick="sortResults('rating')">По рейтингу</button>
                            <button class="filter-btn" data-sort="distance" data-i18n="sort.distance" onclick="sortResults('distance')">По расстоянию</button>
                            <button class="filter-btn" data-sort="name" data-i18n="sort.name" onclick="sortResults('name')">По имени</button>
                        </div>
                    </div>
                </div>

<div id="route-panel">
  <div id="route-summary" style="margin-top:8px; font-size:14px;"></div>

  <div id="bus-details" style="margin-top:8px; font-size:13px; display:none;">
    <div><strong>Автобусы по маршруту:</strong></div>
    <ul id="bus-segments-list"></ul>
    <div id="bus-total-info" style="margin-top:4px;"></div>
  </div>
</div>


                <!-- Results -->
                <div class="results-section" id="resultsSection">
                    <div style="text-align: center; padding: 2rem; color: var(--text-muted);" data-i18n="loading">
                        Загрузка ресторанов...
                    </div>
                </div>
            </div>
        </div>

        <!-- Restaurant Details Panel -->
        <aside id="restaurantPanel" class="restaurant-panel" aria-hidden="true" role="region" aria-label="Информация о ресторане">
            <div class="panel-header">
                <div>
                    <div class="panel-restaurant-name" id="panelName">—</div>
                    <div class="panel-submeta" id="panelTypeRating">
                        <span id="panelType">—</span> • 
                        <span class="panel-rating" id="panelRating">—</span>
                    </div>
                </div>
                <button class="panel-close-btn" id="panelCloseBtn" aria-label="Закрыть панель" title="Закрыть">✕</button>
            </div>

            <div class="panel-body" id="panelBody">
                <!-- Фотогалерея -->
                <div id="panelPhotos" class="panel-photos" style="display: none;">
                    <!-- Будет заполнено JS -->
                </div>

                <!-- Основная информация -->
                <div class="panel-section">
                    <div class="panel-section-title">📋 Основная информация</div>
                    
                    <div class="panel-row">
                        <div class="panel-label">👤 Владелец</div>
                        <div class="panel-value" id="panelOwner">—</div>
                    </div>

                    <div class="panel-row">
                        <div class="panel-label">🍽️ Кухни</div>
                        <div class="panel-cuisines" id="panelCuisines">—</div>
                    </div>

                    <div class="panel-row">
                        <div class="panel-label">📍 Адрес</div>
                        <div class="panel-value" id="panelAddress">—</div>
                    </div>

                    <div class="panel-row">
                        <div class="panel-label">📞 Телефон</div>
                        <div class="panel-value">
                            <a id="panelPhone" href="tel:+7" style="color: var(--primary); text-decoration: none;">—</a>
                        </div>
                    </div>

                    <div class="panel-row">
                        <div class="panel-label">✉️ Email</div>
                        <div class="panel-value" id="panelEmail">—</div>
                    </div>

                    <div class="panel-row">
                        <div class="panel-label">🏢 БИН</div>
                        <div class="panel-value" id="panelBin">—</div>
                    </div>

                    <div class="panel-row">
                        <div class="panel-label">💰 Средняя цена по меню</div>
                        <div class="panel-value" id="panelAvgPrice">—</div>
                    </div>

                    <div class="panel-row" id="panelMenuCountRow" style="display: none;">
                        <div class="panel-label">📋 Блюд в меню</div>
                        <div class="panel-value" id="panelMenuCount">0</div>
                    </div>
                </div>

                <!-- Социальные сети и веб-сайт -->
                <div id="panelSocialSection" class="panel-section" style="display: none;">
                    <div class="panel-section-title">🌐 Ссылки</div>
                    <div id="panelSocialLinks">
                        <!-- Будет заполнено JS -->
                    </div>
                </div>

                <!-- Меню ресторана -->
                <div id="panelMenuSection" class="panel-section" style="display: none;">
                    <div class="panel-section-title">🍽️ Меню</div>
                    <div id="panelMenuList">
                        <!-- Будет заполнено JS -->
                    </div>
                </div>

                <!-- Кнопки действий -->
                <div class="panel-actions">
                    <button class="action-btn call-btn" id="panelCallBtn" title="Позвонить">
                        📞 Позвонить
                    </button>
                    <button class="action-btn order-btn" id="panelOrderBtn" title="Заказать столик">
                        🍽️ Заказать
                    </button>
                    <button class="action-btn reviews-btn" id="panelReviewsBtn" title="Посмотреть отзывы">
                        ⭐ Отзывы
                    </button>
                    <button class="action-btn order-btn" id="panelShowOnMapBtn" title="Показать на карте">
                        🗺️ Показать на карте
                    </button>
                </div>
            </div>

            <div id="panelLoading" style="display: none; text-align: center; padding: 2rem; color: var(--text-muted);">
                <div class="spinner" style="margin: 0 auto 1rem;"></div>
                Загрузка данных...
            </div>
        </aside>

        <!-- Toggle Sidebar Button -->
        <button class="toggle-sidebar-btn" onclick="toggleSidebar()">
            <span id="toggleIcon">◀</span>
        </button>

        <!-- Map Container -->
        <div class="map-container">
            <div id="map"></div>

            <!-- Map Overlay: search + actions (mobile) -->
            <div class="map-overlay" id="mapOverlay" aria-hidden="false">
                <div class="overlay-search" id="overlaySearchSlot">
                    <!-- JS will move existing .search-container and .search-type-container here on mobile -->
                </div>
                <div class="overlay-actions">
                    <button class="overlay-action-btn" id="overlayFiltersBtn" onclick="openFilters()" title="Фильтры">⚙️</button>
                    <button class="overlay-action-btn" id="overlayOptionsBtn" onclick="toggleClusters()" title="Кластеры">🗂️</button>
                </div>
            </div>
            
            <!-- Map Controls -->
            <div class="map-controls">
                <button class="control-btn" 
                        id="locationBtn"
                        onclick="getUserLocation()" 
                        data-i18n-title="buttons.location"
                        title="Моё местоположение">
                    📍
                </button>
                <button class="control-btn" 
                        onclick="findNearest()" 
                        data-i18n-title="buttons.nearest"
                        title="Ближайший ресторан">
                    🎯
                </button>
                <button class="control-btn" 
                        id="clusterBtn"
                        onclick="toggleClusters()" 
                        data-i18n-title="buttons.clusters"
                        title="Кластеры">
                    🗂️
                </button>
                <button class="control-btn" 
                        onclick="resetMap()" 
                        data-i18n-title="buttons.reset"
                        title="Сбросить">
                    🔄
                </button>
            </div>
        </div>
    </div>

    <!-- Loading Overlay -->
    <div class="loading-overlay" id="loadingOverlay" style="display: none;">
        <div class="loading-content">
            <div class="spinner"></div>
            <div>Загрузка данных...</div>
        </div>
    </div>

    <!-- Filters Drawer (mobile) -->
    <div class="filters-backdrop" id="filtersBackdrop" hidden></div>
    <aside class="filters-drawer" id="filtersDrawer" aria-hidden="true" role="dialog" aria-label="Фильтры" hidden>
        <div class="filters-drawer-header">
            <div class="filters-drawer-title">Фильтры</div>
            <button class="filters-drawer-close" id="filtersDrawerClose" type="button" aria-label="Закрыть">✕</button>
        </div>
        <div class="filters-drawer-body" id="filtersDrawerBody"></div>
        <div class="filters-drawer-footer">
            <button class="filters-apply-btn" id="filtersApplyBtn" type="button">Применить</button>
        </div>
    </aside>

    <!-- Dish Details Panel -->
    <aside id="dishPanel" class="restaurant-panel" aria-hidden="true" role="region" aria-label="Информация о блюде">
        <div class="panel-header">
            <div>
                <div class="panel-restaurant-name" id="dishPanelName">—</div>
                <div class="panel-submeta" id="dishPanelMeta">
                    <span id="dishPanelCategory">—</span> • 
                    <span class="panel-rating" id="dishPanelPrice">—</span>
                </div>
            </div>
            <button class="panel-close-btn" onclick="closeDishPanel()" aria-label="Закрыть панель" title="Закрыть">✕</button>
        </div>

        <div class="panel-body" id="dishPanelBody">
            <!-- Изображение блюда -->
            <div id="dishPanelImage" class="panel-photos" style="display: none;">
                <!-- Будет заполнено JS -->
            </div>

            <!-- Основная информация о блюде -->
            <div class="panel-section">
                <div class="panel-section-title">🍽️ Информация о блюде</div>
                
                <div class="panel-row" id="dishPanelDescRow" style="display: none;">
                    <div class="panel-label">📝 Описание</div>
                    <div class="panel-value" id="dishPanelDescription">—</div>
                </div>

                <div class="panel-row" id="dishPanelIngredientsRow" style="display: none;">
                    <div class="panel-label">🥘 Ингредиенты</div>
                    <div class="panel-value" id="dishPanelIngredients">—</div>
                </div>

                <div class="panel-row" id="dishPanelRatingRow" style="display: none;">
                    <div class="panel-label">⭐ Рейтинг</div>
                    <div class="panel-value" id="dishPanelRating">—</div>
                </div>
            </div>

            <!-- Рестораны, где доступно блюдо -->
            <div class="panel-section" id="dishPanelRestaurantsSection">
                <div class="panel-section-title">🏪 Где попробовать</div>
                <div id="dishPanelRestaurantsList">
                    <!-- Будет заполнено JS -->
                </div>
            </div>
        </div>

        <div id="dishPanelLoading" style="display: none; text-align: center; padding: 2rem; color: var(--text-muted);">
            <div class="spinner" style="margin: 0 auto 1rem;"></div>
            Загрузка данных...
        </div>
    </aside>

    <!-- Scripts -->
    <script src="restaurant-panel.js"></script>
    <script src="script.js"></script>

    <script 
        src="https://maps.googleapis.com/maps/api/js?key=AIzaSyDitUr6hnZ3rQNmArkIk2zwUWrtd9l2Dyg&libraries=places&callback=initMap" 
        async 
        defer>
    </script>

    <!-- Bottom Navigation (mobile) -->
    <nav class="bottom-nav" id="bottomNav" role="navigation" aria-label="Основная навигация">
        <a class="nav-item" data-tab="home" title="Главный" href="/registr_login/Registr_login_profile_mainPage.html">
            <span class="nav-icon">🏠</span>
            <span class="nav-label">Главный</span>
        </a>
        <button class="nav-item" data-tab="search" title="Поиск">
            <span class="nav-icon">🔍</span>
            <span class="nav-label">Поиск</span>
        </button>
        <button class="nav-item" data-tab="favorites" title="Избранный">
            <span class="nav-icon">❤️</span>
            <span class="nav-label">Избранный</span>
        </button>
        <button class="nav-item" data-tab="profile" title="Профиль">
            <span class="nav-icon">👤</span>
            <span class="nav-label">Профиль</span>
        </button>
    </nav>
</body>
</html>
