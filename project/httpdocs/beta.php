<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Restor-One — Единый Реестр Блюд и Заведений</title>
    <meta name="description" content="Найдите любимые блюда в ресторанах Алматы. Сравнивайте цены, выбирайте лучшие заведения.">
    
    <!-- Стили -->
    <link rel="stylesheet" href="assets/css/main.css">
</head>
<body>
    <!-- Header -->
    <header class="header" id="mainHeader">
        <div class="header-container">
            <a href="/" class="logo" aria-label="Restor-One Главная">
                <span class="logo-icon">🍽️</span>
                <span class="logo-text">Restor-One</span>
            </a>

            <nav class="header-nav" id="headerNav">
                <a href="#erb" class="nav-link active" data-view="erb">
                    <span class="nav-icon">📋</span>
                    <span class="nav-text">Единый Реестр Блюд</span>
                </a>
                <a href="#restaurants" class="nav-link" data-view="restaurants">
                    <span class="nav-icon">🏪</span>
                    <span class="nav-text">Заведения</span>
                </a>
                <a href="/" class="nav-link">
                    <span class="nav-icon">🗺️</span>
                    <span class="nav-text">Карта</span>
                </a>
            </nav>

            <div class="header-actions">
                <!-- Language Switcher -->
                <div class="language-switcher">
                    <button class="lang-btn active" data-lang="ru" aria-label="Русский">RU</button>
                    <button class="lang-btn" data-lang="en" aria-label="English">EN</button>
                    <button class="lang-btn" data-lang="kz" aria-label="Қазақша">KZ</button>
                </div>

                <!-- Profile Button -->
                <a href="/registr_login/Registr_login_profile_mainPage.html" class="profile-btn" aria-label="Профиль">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                        <circle cx="12" cy="7" r="4"></circle>
                    </svg>
                </a>

                <!-- Mobile Menu Toggle -->
                <button class="mobile-menu-btn" id="mobileMenuBtn" aria-label="Меню">
                    <span class="menu-icon"></span>
                    <span class="menu-icon"></span>
                    <span class="menu-icon"></span>
                </button>
            </div>
        </div>
    </header>

    <!-- Welcome Section -->
    <section class="welcome-section" id="welcomeSection">
        <div class="welcome-container">
            <h1 class="welcome-title">Добро пожаловать в Restor-One!</h1>
            <p class="welcome-subtitle">
                Единая платформа для поиска блюд и управления меню ресторанов. 
                Найдите любимые блюда по лучшим ценам или зарегистрируйте свое заведение!
            </p>
            <div class="welcome-actions">
                <button class="welcome-btn welcome-btn-primary" data-action="erb">
                    <span class="btn-icon">📋</span>
                    <span>Посмотреть блюда</span>
                </button>
                <button class="welcome-btn welcome-btn-secondary" data-action="restaurants">
                    <span class="btn-icon">🏪</span>
                    <span>Заведения города</span>
                </button>
            </div>
        </div>
    </section>

    <!-- Main Content -->
    <main class="main-content" id="mainContent">
        <!-- ERB View -->
        <section class="view-section active" id="view-erb" data-view="erb">
            <div class="content-container">
                <div class="section-header">
                    <h2 class="section-title">Единый Реестр Блюд</h2>
                    <p class="section-subtitle">Выберите кухню, чтобы увидеть все блюда</p>
                </div>

                <!-- Cuisines Grid -->
                <div class="cuisines-grid" id="cuisinesGrid">
                    <!-- Будет заполнено JS -->
                </div>

                <!-- Dishes Section (hidden by default) -->
                <div class="dishes-section hidden" id="dishesSection">
                    <div class="breadcrumb">
                        <button class="breadcrumb-link" data-action="back-to-cuisines">
                            ← Назад к кухням
                        </button>
                        <span class="breadcrumb-separator">/</span>
                        <span class="breadcrumb-current" id="selectedCuisineName">—</span>
                    </div>

                    <div class="dishes-grid" id="dishesGrid">
                        <!-- Будет заполнено JS -->
                    </div>
                </div>

                <!-- Dish Detail Modal -->
                <div class="dish-detail-section hidden" id="dishDetailSection">
                    <div class="breadcrumb">
                        <button class="breadcrumb-link" data-action="back-to-dishes">
                            ← Назад к блюдам
                        </button>
                    </div>

                    <div class="dish-detail" id="dishDetail">
                        <!-- Будет заполнено JS -->
                    </div>

                    <div class="price-comparison" id="priceComparison">
                        <h3 class="comparison-title">Цены в ресторанах</h3>
                        <div class="restaurants-list" id="restaurantsList">
                            <!-- Будет заполнено JS -->
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Restaurants View -->
        <section class="view-section" id="view-restaurants" data-view="restaurants">
            <div class="content-container">
                <div class="section-header">
                    <h2 class="section-title">Заведения</h2>
                    <p class="section-subtitle">Выберите тип заведения</p>
                </div>

                <!-- Restaurant Types Grid -->
                <div class="restaurant-types-grid" id="restaurantTypesGrid">
                    <!-- Будет заполнено JS -->
                </div>

                <!-- Restaurants by Type Section (hidden by default) -->
                <div class="restaurants-by-type-section hidden" id="restaurantsByTypeSection">
                    <div class="breadcrumb">
                        <button class="breadcrumb-link" data-action="back-to-types">
                            ← Назад к типам
                        </button>
                        <span class="breadcrumb-separator">/</span>
                        <span class="breadcrumb-current" id="selectedTypeName">—</span>
                    </div>

                    <div class="restaurants-grid" id="restaurantsGrid">
                        <!-- Будет заполнено JS -->
                    </div>
                </div>

                <!-- Restaurant Detail Section -->
                <div class="restaurant-detail-section hidden" id="restaurantDetailSection">
                    <div class="breadcrumb">
                        <button class="breadcrumb-link" data-action="back-to-restaurants">
                            ← Назад к заведениям
                        </button>
                    </div>

                    <div class="restaurant-detail" id="restaurantDetail">
                        <!-- Будет заполнено JS -->
                    </div>

                    <div class="restaurant-menu-section" id="restaurantMenuSection">
                        <h3 class="menu-title">Меню</h3>
                        <div class="menu-grid" id="restaurantMenuGrid">
                            <!-- Будет заполнено JS -->
                        </div>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <!-- Loading Overlay -->
    <div class="loading-overlay hidden" id="loadingOverlay">
        <div class="spinner"></div>
        <p>Загрузка...</p>
    </div>

    <!-- Scripts -->
    <script src="assets/js/main.js"></script>
</body>
</html>
