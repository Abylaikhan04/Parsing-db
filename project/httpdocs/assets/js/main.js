/* ==========================================
   RESTOR-ONE BETA - MAIN JAVASCRIPT
   Clean, Modular, Production-Ready
   ========================================== */

// ===== CONFIGURATION =====
const CONFIG = {
    apiBase: '/api',
    placeholders: {
        dish: '/assets/images/placeholder_dish.jpg',
        restaurant: '/assets/images/placeholder_restaurant.jpg'
    },
    cuisineIcons: {
        'Европейская': '🍴',
        'Итальянская': '🍕',
        'Японская': '🍱',
        'Азиатская': '🥢',
        'Кавказская': '🥙',
        'Американская': '🍔',
        'Узбекская': '🍲',
        'Китайская': '🥡',
        'Мексиканская': '🌮',
        'Французская': '🥐',
        'Индийская': '🍛',
        'Тайская': '🍜',
        'Корейская': '🍜',
        'Турецкая': '🥙',
        'Греческая': '🥗'
    },
    typeIcons: {
        'Ресторан': '🍽️',
        'Кафе': '☕',
        'Бар': '🍸',
        'Кофейня': '☕',
        'Фастфуд': '🍔'
    }
};

// ===== STATE MANAGEMENT =====
const AppState = {
    currentView: 'erb',
    currentCuisine: null,
    currentDish: null,
    currentType: null,
    currentRestaurant: null,
    cuisines: [],
    dishes: [],
    restaurants: [],
    types: [],
    language: 'ru'
};

// ===== UTILITY FUNCTIONS =====
const Utils = {
    // Show loading overlay
    showLoading() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) overlay.classList.remove('hidden');
    },

    // Hide loading overlay
    hideLoading() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) overlay.classList.add('hidden');
    },

    // Get image URL with fallback
    getImageUrl(url, type = 'dish') {
        if (!url || url === '' || url === 'null') {
            return CONFIG.placeholders[type];
        }
        // If URL doesn't start with http/https, assume it's relative
        if (!url.startsWith('http')) {
            return url.startsWith('/') ? url : `/${url}`;
        }
        return url;
    },

    // Format price
    formatPrice(price) {
        if (!price || price === 0) return 'Цена не указана';
        return `${parseInt(price).toLocaleString('ru-RU')} ₸`;
    },

    // Get cuisine icon
    getCuisineIcon(cuisine) {
        return CONFIG.cuisineIcons[cuisine] || '🍽️';
    },

    // Get type icon
    getTypeIcon(type) {
        return CONFIG.typeIcons[type] || '🏪';
    },

    // Scroll to top smoothly
    scrollToTop() {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
};

// ===== API SERVICE =====
const API = {
    // Generic fetch wrapper
    async fetch(endpoint) {
        try {
            const response = await fetch(`${CONFIG.apiBase}/${endpoint}`);
            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            return await response.json();
        } catch (error) {
            console.error(`API Error (${endpoint}):`, error);
            throw error;
        }
    },

    // Get all cuisines
    async getCuisines() {
        return await this.fetch('cuisines.php');
    },

    // Get dishes by cuisine
    async getDishesByCuisine(cuisine) {
        return await this.fetch(`dishes.php?cuisine=${encodeURIComponent(cuisine)}`);
    },

    // Get dish details
    async getDishDetails(dishId) {
        return await this.fetch(`dishes.php?id=${dishId}`);
    },

    // Get restaurants where dish is available
    async getRestaurantsForDish(dishId) {
        return await this.fetch(`dish_restaurants.php?dish_id=${dishId}`);
    },

    // Get restaurant types
    async getRestaurantTypes() {
        return await this.fetch('restaurant_types.php');
    },

    // Get restaurants by type
    async getRestaurantsByType(type) {
        return await this.fetch(`restaurants_by_type.php?type=${encodeURIComponent(type)}`);
    },

    // Get restaurant details
    async getRestaurantDetails(id) {
        return await this.fetch(`restaurants.php?id=${id}`);
    },

    // Get restaurant menu
    async getRestaurantMenu(restaurantId) {
        return await this.fetch(`restaurant_menu.php?restaurant_id=${restaurantId}`);
    }
};

// ===== VIEW MANAGER =====
const ViewManager = {
    // Switch between views (erb/restaurants)
    switchView(viewName) {
        // Update state
        AppState.currentView = viewName;

        // Update navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
            if (link.dataset.view === viewName) {
                link.classList.add('active');
            }
        });

        // Show/hide sections
        document.querySelectorAll('.view-section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById(`view-${viewName}`)?.classList.add('active');

        // Hide welcome section
        document.getElementById('welcomeSection').style.display = 'none';

        // Scroll to top
        Utils.scrollToTop();

        // Load initial data for the view
        if (viewName === 'erb') {
            ERBView.init();
        } else if (viewName === 'restaurants') {
            RestaurantsView.init();
        }
    },

    // Go back in navigation
    navigateBack(action) {
        if (action === 'back-to-cuisines') {
            ERBView.showCuisines();
        } else if (action === 'back-to-dishes') {
            ERBView.showDishes(AppState.currentCuisine);
        } else if (action === 'back-to-types') {
            RestaurantsView.showTypes();
        } else if (action === 'back-to-restaurants') {
            RestaurantsView.showRestaurantsByType(AppState.currentType);
        }
    }
};

// ===== ERB VIEW =====
const ERBView = {
    // Initialize ERB view
    async init() {
        await this.showCuisines();
    },

    // Show cuisines grid
    async showCuisines() {
        const grid = document.getElementById('cuisinesGrid');
        const dishesSection = document.getElementById('dishesSection');
        const dishDetailSection = document.getElementById('dishDetailSection');

        // Hide other sections
        dishesSection.classList.add('hidden');
        dishDetailSection.classList.add('hidden');

        // Show loading
        Utils.showLoading();

        try {
            const cuisines = await API.getCuisines();
            AppState.cuisines = cuisines;

            // Clear grid
            grid.innerHTML = '';

            // Render cuisines
            cuisines.forEach(cuisine => {
                const cuisineName = cuisine.name || cuisine;
                const card = this.createCuisineCard(cuisineName);
                grid.appendChild(card);
            });

            Utils.hideLoading();
        } catch (error) {
            console.error('Error loading cuisines:', error);
            grid.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-secondary);">
                    <p>Ошибка загрузки кухонь</p>
                    <button onclick="ERBView.showCuisines()" style="margin-top: 1rem; padding: 0.5rem 1rem; background: var(--green-primary); color: white; border: none; border-radius: 8px; cursor: pointer;">
                        Попробовать снова
                    </button>
                </div>
            `;
            Utils.hideLoading();
        }
    },

    // Create cuisine card element
    createCuisineCard(cuisineName) {
        const card = document.createElement('div');
        card.className = 'cuisine-card';
        card.innerHTML = `
            <div class="cuisine-icon">${Utils.getCuisineIcon(cuisineName)}</div>
            <div class="cuisine-name">${cuisineName}</div>
        `;
        card.addEventListener('click', () => this.showDishes(cuisineName));
        return card;
    },

    // Show dishes for selected cuisine
    async showDishes(cuisine) {
        AppState.currentCuisine = cuisine;

        const cuisinesGrid = document.getElementById('cuisinesGrid');
        const dishesSection = document.getElementById('dishesSection');
        const dishDetailSection = document.getElementById('dishDetailSection');
        const dishesGrid = document.getElementById('dishesGrid');
        const cuisineNameEl = document.getElementById('selectedCuisineName');

        // Hide other sections, show dishes section
        cuisinesGrid.style.display = 'none';
        dishDetailSection.classList.add('hidden');
        dishesSection.classList.remove('hidden');

        // Update breadcrumb
        cuisineNameEl.textContent = cuisine;

        // Show loading
        Utils.showLoading();

        try {
            const dishes = await API.getDishesByCuisine(cuisine);
            AppState.dishes = dishes;

            // Clear grid
            dishesGrid.innerHTML = '';

            if (dishes.length === 0) {
                dishesGrid.innerHTML = `
                    <div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-secondary);">
                        <p>Блюда не найдены для кухни "${cuisine}"</p>
                    </div>
                `;
            } else {
                // Render dishes
                dishes.forEach(dish => {
                    const card = this.createDishCard(dish);
                    dishesGrid.appendChild(card);
                });
            }

            Utils.hideLoading();
            Utils.scrollToTop();
        } catch (error) {
            console.error('Error loading dishes:', error);
            dishesGrid.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-secondary);">
                    <p>Ошибка загрузки блюд</p>
                </div>
            `;
            Utils.hideLoading();
        }
    },

    // Create dish card element
    createDishCard(dish) {
        const card = document.createElement('div');
        card.className = 'dish-card';
        
        const imageUrl = Utils.getImageUrl(dish.image_url, 'dish');
        const category = dish.category || 'Основное блюдо';
        const cuisine = dish.cuisine || '';

        card.innerHTML = `
            <div class="dish-photo">
                <img src="${imageUrl}" alt="${dish.name}" loading="lazy">
            </div>
            <div class="dish-details">
                <div class="dish-name">${dish.name}</div>
                <div class="dish-category">${category}</div>
                ${cuisine ? `<div class="dish-cuisine">Кухня: ${cuisine}</div>` : ''}
                ${dish.description ? `<div class="dish-description">${dish.description}</div>` : ''}
            </div>
        `;

        card.addEventListener('click', () => this.showDishDetail(dish.id));
        return card;
    },

    // Show dish details with price comparison
    async showDishDetail(dishId) {
        const dishesSection = document.getElementById('dishesSection');
        const dishDetailSection = document.getElementById('dishDetailSection');
        const dishDetail = document.getElementById('dishDetail');
        const priceComparison = document.getElementById('priceComparison');
        const restaurantsList = document.getElementById('restaurantsList');

        // Hide dishes section, show detail section
        dishesSection.classList.add('hidden');
        dishDetailSection.classList.remove('hidden');

        // Show loading
        Utils.showLoading();

        try {
            // Get dish details
            const dish = await API.getDishDetails(dishId);
            AppState.currentDish = dish;

            // Render dish details
            const imageUrl = Utils.getImageUrl(dish.image_url, 'dish');
            dishDetail.innerHTML = `
                <div class="dish-card" style="max-width: 600px; margin: 0 auto;">
                    <div class="dish-photo" style="height: 300px;">
                        <img src="${imageUrl}" alt="${dish.name}">
                    </div>
                    <div class="dish-details">
                        <div class="dish-name" style="font-size: 1.5rem;">${dish.name}</div>
                        <div class="dish-category">${dish.category || 'Основное блюдо'}</div>
                        ${dish.cuisine ? `<div class="dish-cuisine">Кухня: ${dish.cuisine}</div>` : ''}
                        ${dish.description ? `<div class="dish-description">${dish.description}</div>` : ''}
                    </div>
                </div>
            `;

            // Get restaurants where dish is available
            const restaurants = await API.getRestaurantsForDish(dishId);

            // Render price comparison
            restaurantsList.innerHTML = '';

            if (restaurants.length === 0) {
                restaurantsList.innerHTML = `
                    <div style="text-align: center; padding: 2rem; color: var(--text-secondary);">
                        Цены пока не добавлены ни в одном ресторане
                    </div>
                `;
            } else {
                restaurants.forEach(restaurant => {
                    const item = document.createElement('div');
                    item.className = 'restaurant-item';
                    item.innerHTML = `
                        <div class="restaurant-item-info">
                            <div class="restaurant-item-name">${restaurant.restaurant_name || restaurant.name}</div>
                            <div class="restaurant-item-address">${restaurant.address || ''}</div>
                        </div>
                        <div class="restaurant-item-price">${Utils.formatPrice(restaurant.price)}</div>
                    `;
                    item.addEventListener('click', () => {
                        ViewManager.switchView('restaurants');
                        RestaurantsView.showRestaurantDetail(restaurant.restaurant_id || restaurant.id);
                    });
                    restaurantsList.appendChild(item);
                });
            }

            Utils.hideLoading();
            Utils.scrollToTop();
        } catch (error) {
            console.error('Error loading dish details:', error);
            dishDetail.innerHTML = `
                <div style="text-align: center; padding: 2rem; color: var(--text-secondary);">
                    <p>Ошибка загрузки информации о блюде</p>
                </div>
            `;
            Utils.hideLoading();
        }
    }
};

// ===== RESTAURANTS VIEW =====
const RestaurantsView = {
    // Initialize restaurants view
    async init() {
        await this.showTypes();
    },

    // Show restaurant types grid
    async showTypes() {
        const grid = document.getElementById('restaurantTypesGrid');
        const byTypeSection = document.getElementById('restaurantsByTypeSection');
        const detailSection = document.getElementById('restaurantDetailSection');

        // Hide other sections
        byTypeSection.classList.add('hidden');
        detailSection.classList.add('hidden');

        // Show loading
        Utils.showLoading();

        try {
            const types = await API.getRestaurantTypes();
            AppState.types = types;

            // Clear grid
            grid.innerHTML = '';

            // Render types
            types.forEach(typeObj => {
                const typeName = typeObj.type || typeObj;
                const card = this.createTypeCard(typeName);
                grid.appendChild(card);
            });

            Utils.hideLoading();
        } catch (error) {
            console.error('Error loading types:', error);
            grid.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-secondary);">
                    <p>Ошибка загрузки типов заведений</p>
                    <button onclick="RestaurantsView.showTypes()" style="margin-top: 1rem; padding: 0.5rem 1rem; background: var(--green-primary); color: white; border: none; border-radius: 8px; cursor: pointer;">
                        Попробовать снова
                    </button>
                </div>
            `;
            Utils.hideLoading();
        }
    },

    // Create restaurant type card element
    createTypeCard(typeName) {
        const card = document.createElement('div');
        card.className = 'restaurant-type-card';
        card.innerHTML = `
            <div class="type-icon">${Utils.getTypeIcon(typeName)}</div>
            <div class="type-name">${typeName}</div>
        `;
        card.addEventListener('click', () => this.showRestaurantsByType(typeName));
        return card;
    },

    // Show restaurants by type
    async showRestaurantsByType(type) {
        AppState.currentType = type;

        const typesGrid = document.getElementById('restaurantTypesGrid');
        const byTypeSection = document.getElementById('restaurantsByTypeSection');
        const detailSection = document.getElementById('restaurantDetailSection');
        const restaurantsGrid = document.getElementById('restaurantsGrid');
        const typeNameEl = document.getElementById('selectedTypeName');

        // Hide other sections, show by type section
        typesGrid.style.display = 'none';
        detailSection.classList.add('hidden');
        byTypeSection.classList.remove('hidden');

        // Update breadcrumb
        typeNameEl.textContent = type;

        // Show loading
        Utils.showLoading();

        try {
            const restaurants = await API.getRestaurantsByType(type);
            AppState.restaurants = restaurants;

            // Clear grid
            restaurantsGrid.innerHTML = '';

            if (restaurants.length === 0) {
                restaurantsGrid.innerHTML = `
                    <div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-secondary);">
                        <p>Заведения не найдены для типа "${type}"</p>
                    </div>
                `;
            } else {
                // Render restaurants
                restaurants.forEach(restaurant => {
                    const card = this.createRestaurantCard(restaurant);
                    restaurantsGrid.appendChild(card);
                });
            }

            Utils.hideLoading();
            Utils.scrollToTop();
        } catch (error) {
            console.error('Error loading restaurants:', error);
            restaurantsGrid.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: var(--text-secondary);">
                    <p>Ошибка загрузки заведений</p>
                </div>
            `;
            Utils.hideLoading();
        }
    },

    // Create restaurant card element
    createRestaurantCard(restaurant) {
        const card = document.createElement('div');
        card.className = 'restaurant-card';
        
        const imageUrl = Utils.getImageUrl(restaurant.image_url, 'restaurant');
        const type = restaurant.type || 'Заведение';
        const cuisine = restaurant.cuisines || restaurant.cuisine || '';
        const address = restaurant.address || '';

        card.innerHTML = `
            <div class="restaurant-image">
                <img src="${imageUrl}" alt="${restaurant.name}" loading="lazy">
            </div>
            <div class="restaurant-info">
                <h3 class="restaurant-title">${restaurant.name}</h3>
                <span class="restaurant-type">${type}</span>
                ${restaurant.description ? `<p class="restaurant-description">${restaurant.description}</p>` : ''}
                <div class="restaurant-meta">
                    ${cuisine ? `<span>🍽️ ${cuisine}</span>` : ''}
                    ${address ? `<span>📍 ${address}</span>` : ''}
                </div>
            </div>
        `;

        card.addEventListener('click', () => this.showRestaurantDetail(restaurant.id));
        return card;
    },

    // Show restaurant details with menu
    async showRestaurantDetail(restaurantId) {
        const byTypeSection = document.getElementById('restaurantsByTypeSection');
        const detailSection = document.getElementById('restaurantDetailSection');
        const restaurantDetail = document.getElementById('restaurantDetail');
        const menuSection = document.getElementById('restaurantMenuSection');
        const menuGrid = document.getElementById('restaurantMenuGrid');

        // Hide by type section, show detail section
        byTypeSection.classList.add('hidden');
        detailSection.classList.remove('hidden');

        // Show loading
        Utils.showLoading();

        try {
            // Get restaurant details
            const restaurant = await API.getRestaurantDetails(restaurantId);
            AppState.currentRestaurant = restaurant;

            // Render restaurant details
            const imageUrl = Utils.getImageUrl(restaurant.image_url, 'restaurant');
            restaurantDetail.innerHTML = `
                <div class="restaurant-card" style="max-width: 800px; margin: 0 auto;">
                    <div class="restaurant-image" style="height: 350px;">
                        <img src="${imageUrl}" alt="${restaurant.name}">
                    </div>
                    <div class="restaurant-info">
                        <h3 class="restaurant-title" style="font-size: 2rem;">${restaurant.name}</h3>
                        <span class="restaurant-type">${restaurant.type || 'Заведение'}</span>
                        ${restaurant.description ? `<p class="restaurant-description" style="-webkit-line-clamp: none;">${restaurant.description}</p>` : ''}
                        <div class="restaurant-meta">
                            ${restaurant.cuisines ? `<span>🍽️ ${restaurant.cuisines}</span>` : ''}
                            ${restaurant.address ? `<span>📍 ${restaurant.address}</span>` : ''}
                            ${restaurant.phone ? `<span>📞 ${restaurant.phone}</span>` : ''}
                        </div>
                    </div>
                </div>
            `;

            // Get restaurant menu
            const menu = await API.getRestaurantMenu(restaurantId);

            // Render menu
            menuGrid.innerHTML = '';

            if (menu.length === 0) {
                menuGrid.innerHTML = `
                    <div style="text-align: center; padding: 2rem; color: var(--text-secondary);">
                        Меню пока не добавлено
                    </div>
                `;
            } else {
                menu.forEach(item => {
                    const menuCard = document.createElement('div');
                    menuCard.className = 'dish-card';
                    menuCard.innerHTML = `
                        <div class="dish-details">
                            <div class="dish-name">${item.name}</div>
                            ${item.description ? `<div class="dish-description">${item.description}</div>` : ''}
                            ${item.price ? `<div class="restaurant-item-price" style="margin-top: 1rem;">${Utils.formatPrice(item.price)}</div>` : ''}
                        </div>
                    `;
                    menuGrid.appendChild(menuCard);
                });
            }

            Utils.hideLoading();
            Utils.scrollToTop();
        } catch (error) {
            console.error('Error loading restaurant details:', error);
            restaurantDetail.innerHTML = `
                <div style="text-align: center; padding: 2rem; color: var(--text-secondary);">
                    <p>Ошибка загрузки информации о заведении</p>
                </div>
            `;
            Utils.hideLoading();
        }
    }
};

// ===== EVENT HANDLERS =====
function initEventHandlers() {
    // Navigation links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const view = link.dataset.view;
            if (view) ViewManager.switchView(view);
        });
    });

    // Welcome buttons
    document.querySelectorAll('.welcome-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const action = btn.dataset.action;
            if (action) ViewManager.switchView(action);
        });
    });

    // Language switcher
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            AppState.language = btn.dataset.lang;
            // TODO: Implement actual language switching
        });
    });

    // Mobile menu toggle
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const headerNav = document.getElementById('headerNav');
    
    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', () => {
            headerNav.classList.toggle('mobile-open');
            mobileMenuBtn.classList.toggle('active');
        });
    }

    // Breadcrumb navigation
    document.addEventListener('click', (e) => {
        if (e.target.matches('.breadcrumb-link')) {
            const action = e.target.dataset.action;
            if (action) ViewManager.navigateBack(action);
        }
    });
}

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
    console.log('🍽️ Restor-One Beta initialized');
    
    // Initialize event handlers
    initEventHandlers();
    
    // Check if there's a hash in URL
    const hash = window.location.hash.slice(1);
    if (hash === 'erb' || hash === 'restaurants') {
        ViewManager.switchView(hash);
    }
});

// Handle browser back/forward
window.addEventListener('popstate', () => {
    const hash = window.location.hash.slice(1);
    if (hash === 'erb' || hash === 'restaurants') {
        ViewManager.switchView(hash);
    }
});

// Export for debugging
window.App = {
    Config: CONFIG,
    State: AppState,
    Utils,
    API,
    ViewManager,
    ERBView,
    RestaurantsView
};
