/**
 * ERB (Единый Реестр Блюд) - Frontend Logic
 * 
 * Этот модуль управляет загрузкой и отображением:
 * - Категорий кухонь (cuisines)
 * - Блюд по выбранной категории (dishes)
 * - Ресторанов с ценами по выбранному блюду (restaurants)
 * 
 * API Endpoints:
 * - GET /api/get_cuisines.php - получить список категорий
 * - GET /api/get_dishes.php?category=Итальянская - получить блюда по категории
 * - GET /api/get_dish_restaurants.php?dish_id=5 - получить рестораны с ценами
 */

const ERB = {
    // Конфигурация API endpoints
    API: {
        cuisines: '/api/get_cuisines.php',
        dishes: '/api/get_dishes.php',
        restaurants: '/api/get_dish_restaurants.php'
    },
    
    // Текущее состояние приложения
    state: {
        currentCuisine: null,
        currentDish: null
    },
    
    // DOM элементы (кэшируем для производительности)
    elements: {
        cuisinesContainer: null,
        dishesContainer: null,
        restaurantsContainer: null,
        dishesGrid: null,
        cuisinesEmpty: null,
        dishesEmpty: null,
        restaurantsEmpty: null,
        selectedCuisineName: null,
        selectedDishName: null
    },
    
    /**
     * Инициализация модуля ERB
     * Вызывается при загрузке DOM
     */
    init() {
        console.log('🍽️ Инициализация ERB...');
        
        // Кэшируем DOM элементы
        this.elements.cuisinesContainer = document.getElementById('erb-cuisines-container');
        this.elements.dishesContainer = document.getElementById('erb-dishes-container');
        this.elements.restaurantsContainer = document.getElementById('erb-restaurants-container');
        this.elements.dishesGrid = document.getElementById('erb-dishes-grid');
        this.elements.cuisinesEmpty = document.getElementById('erb-cuisines-empty');
        this.elements.dishesEmpty = document.getElementById('erb-dishes-empty');
        this.elements.restaurantsEmpty = document.getElementById('erb-restaurants-empty');
        this.elements.selectedCuisineName = document.getElementById('erb-selected-cuisine');
        this.elements.selectedDishName = document.getElementById('erb-selected-dish');
        
        // Проверяем что все элементы найдены
        if (!this.elements.cuisinesContainer) {
             // console.error('❌ ERB: Контейнеры не найдены. Убедитесь что HTML содержит элементы с ID erb-cuisines-container');
            return;
        }
        
        // Загружаем все блюда при инициализации
        this.loadAllDishes();
        
        console.log('✅ ERB инициализирован');
    },
    
    /**
     * Универсальная функция для fetch запросов с обработкой ошибок
     * Всегда возвращает объект (не null!), чтобы не ломать код
     */
    async fetchAPI(url, errorMessage) {
        try {
            const response = await fetch(url);
            
            // Пытаемся распарсить JSON даже если HTTP код не 2xx
            // Потому что наш API возвращает HTTP 200 даже при ошибках
            let data;
            try {
                data = await response.json();
            } catch (parseError) {
                console.error(`❌ Ошибка парсинга JSON от ${url}:`, parseError);
                return {
                    success: false,
                    error: 'Некорректный ответ от сервера'
                };
            }
            
            // Если success === false, это контролируемая ошибка от API
            if (!data.success) {
                console.warn(`⚠️ ${errorMessage}: ${data.error || 'Неизвестная ошибка'}`);
                // Не вызываем showError здесь - пусть вызывающая функция решает
                return data;  // Возвращаем объект с success: false
            }
            
            return data;
        } catch (error) {
            // Сетевая ошибка или другая критическая проблема
            console.error(`❌ ${errorMessage}:`, error);
            return {
                success: false,
                error: error.message || 'Ошибка соединения с сервером'
            };
        }
    },
    
    /**
     * Загрузка списка кухонь (категорий)
     */
    async loadCuisines() {
        console.log('📥 Загрузка кухонь...');
        
        const data = await this.fetchAPI(this.API.cuisines, 'Ошибка загрузки кухонь');
        
        // Проверяем успешность ответа
        if (!data.success) {
            console.error('❌ Не удалось загрузить кухни:', data.error);
            this.showEmptyState('cuisines', data.error || 'Категории кухонь не найдены');
            this.showError('Не удалось загрузить кухни: ' + (data.error || 'Неизвестная ошибка'));
            return;
        }
        
        // Проверяем что массив кухонь существует и не пустой
        if (!data.cuisines || !Array.isArray(data.cuisines) || data.cuisines.length === 0) {
            console.warn('⚠️ База данных не содержит кухонь');
            this.showEmptyState('cuisines', 'В базе данных пока нет категорий кухонь');
            return;
        }
        
        console.log(`✅ Загружено кухонь: ${data.cuisines.length}`);
        this.renderCuisines(data.cuisines);
    },
    
    /**
     * Загрузка всех блюд для отображения в виде карточек
     */
    async loadAllDishes() {
        console.log('📥 Загрузка всех блюд...');
        
        const data = await this.fetchAPI('/api/dishes.php', 'Ошибка загрузки блюд');
        
        // Проверяем успешность ответа
        if (!data || !Array.isArray(data) || data.length === 0) {
            console.warn('⚠️ База данных не содержит блюд');
            this.showEmptyState('dishes', 'В базе данных пока нет блюд');
            return;
        }
        
        console.log(`✅ Загружено блюд: ${data.length}`);
        this.renderDishesAsCards(data);
    },

    /**
     * Отображение карточек кухонь
     */
    renderCuisines(cuisines) {
        this.elements.cuisinesContainer.innerHTML = '';
        this.elements.cuisinesEmpty.classList.add('hidden');
        
        cuisines.forEach(cuisine => {
            const card = document.createElement('div');
            card.className = 'erb-cuisine-card';
            card.textContent = cuisine;
            card.addEventListener('click', () => this.selectCuisine(cuisine));
            
            this.elements.cuisinesContainer.appendChild(card);
        });
    },
    
    /**
     * Обработчик выбора кухни
     */
    async selectCuisine(cuisine) {
        console.log(`👉 Выбрана кухня: ${cuisine}`);
        
        this.state.currentCuisine = cuisine;
        this.state.currentDish = null; // Сбрасываем выбранное блюдо
        
        // Обновляем заголовок
        if (this.elements.selectedCuisineName) {
            this.elements.selectedCuisineName.textContent = cuisine;
        }
        
        // Скрываем рестораны при выборе новой кухни
        if (this.elements.restaurantsContainer) {
            this.elements.restaurantsContainer.innerHTML = '';
            this.elements.restaurantsEmpty.classList.add('hidden');
        }
        
        // Загружаем блюда по выбранной кухне
        await this.loadDishes(cuisine);
    },
    
    /**
     * Загрузка блюд по категории
     */
    async loadDishes(cuisine) {
        console.log(`📥 Загрузка блюд для кухни: ${cuisine}`);
        
        const url = `${this.API.dishes}?category=${encodeURIComponent(cuisine)}`;
        const data = await this.fetchAPI(url, 'Ошибка загрузки блюд');
        
        if (!data || !data.dishes || data.dishes.length === 0) {
            this.showEmptyState('dishes', `Блюда категории "${cuisine}" не найдены`);
            return;
        }
        
        console.log(`✅ Загружено блюд: ${data.dishes.length}`);
        this.renderDishes(data.dishes);
    },
    
    /**
     * Отображение карточек блюд
     */
    renderDishes(dishes) {
        this.elements.dishesContainer.innerHTML = '';
        this.elements.dishesEmpty.classList.add('hidden');
        
        dishes.forEach(dish => {
            const card = document.createElement('div');
            card.className = 'erb-dish-card';
            
            // Изображение блюда (или placeholder)
            const image = dish.image_url || '/images/placeholder_dish.jpg';
            const imageEl = document.createElement('img');
            imageEl.src = image;
            imageEl.alt = dish.name;
            imageEl.className = 'erb-dish-image';
            imageEl.onerror = function() {
                this.src = '/images/placeholder_dish.jpg';
            };
            
            // Название блюда
            const name = document.createElement('h4');
            name.className = 'erb-dish-name';
            name.textContent = dish.name;
            
            // Описание блюда (если есть)
            let descEl = null;
            if (dish.description && dish.description.trim()) {
                descEl = document.createElement('p');
                descEl.className = 'erb-dish-description';
                descEl.textContent = dish.description;
            }
            
            // Собираем карточку
            card.appendChild(imageEl);
            card.appendChild(name);
            if (descEl) card.appendChild(descEl);
            
            // Обработчик клика
            card.addEventListener('click', () => this.selectDish(dish));
            
            this.elements.dishesContainer.appendChild(card);
        });
    },
    
    /**
     * Отображение блюд в виде карточек (как заведения)
     */
    renderDishesAsCards(dishes) {
        this.elements.dishesGrid.innerHTML = '';
        
        dishes.forEach(dish => {
            const card = document.createElement('div');
            card.className = 'dish-card';
            
            // Изображение блюда
            const imageUrl = dish.image_url || `https://source.unsplash.com/400x300/?food,dish&sig=${dish.id}`;
            const imageDiv = document.createElement('div');
            imageDiv.className = 'dish-image';
            const imageEl = document.createElement('img');
            imageEl.src = imageUrl;
            imageEl.alt = dish.name || 'Фото блюда';
            imageEl.loading = 'lazy';
            imageEl.onerror = function() {
                this.src = 'https://source.unsplash.com/400x300/?food';
            };
            imageDiv.appendChild(imageEl);
            
            // Информация о блюде
            const infoDiv = document.createElement('div');
            infoDiv.className = 'dish-info';
            
            const title = document.createElement('h3');
            title.className = 'dish-title';
            title.textContent = dish.name || 'Название не указано';
            
            const type = document.createElement('span');
            type.className = 'dish-type';
            type.textContent = dish.cuisine || 'Кухня не указана';
            
            const description = document.createElement('p');
            description.className = 'dish-description';
            description.textContent = dish.description || 'Описание не доступно.';
            
            // Мета информация
            const metaDiv = document.createElement('div');
            metaDiv.className = 'dish-meta';
            
            if (dish.price && dish.price > 0) {
                const priceSpan = document.createElement('span');
                priceSpan.innerHTML = `💰 ${dish.price} ₽`;
                metaDiv.appendChild(priceSpan);
            }
            
            if (dish.restaurants && dish.restaurants.length > 0) {
                const restaurantsSpan = document.createElement('span');
                restaurantsSpan.innerHTML = `🏪 Доступно в ${dish.restaurants.length} заведени${dish.restaurants.length === 1 ? 'и' : dish.restaurants.length < 5 ? 'ях' : 'ях'}`;
                metaDiv.appendChild(restaurantsSpan);
            }
            
            // Собираем карточку
            infoDiv.appendChild(title);
            infoDiv.appendChild(type);
            infoDiv.appendChild(description);
            if (metaDiv.children.length > 0) {
                infoDiv.appendChild(metaDiv);
            }
            
            card.appendChild(imageDiv);
            card.appendChild(infoDiv);
            
            // Обработчик клика - перейти к сравнению цен
            card.addEventListener('click', () => this.selectDish(dish));
            
            this.elements.dishesGrid.appendChild(card);
        });
    },

    /**
     * Обработчик выбора блюда
     */
    async selectDish(dish) {
        console.log(`👉 Выбрано блюдо: ${dish.name} (ID: ${dish.id})`);
        
        this.state.currentDish = dish;
        
        // Обновляем заголовок
        if (this.elements.selectedDishName) {
            this.elements.selectedDishName.textContent = dish.name;
        }
        
        // Переходим к секции сравнения цен
        showSection('erb-prices');
        
        // Загружаем рестораны с ценами
        await this.loadRestaurants(dish.id);
    },
    
    /**
     * Загрузка ресторанов с ценами по блюду
     */
    async loadRestaurants(dishId) {
        console.log(`📥 Загрузка ресторанов для блюда ID: ${dishId}`);
        
        const url = `${this.API.restaurants}?dish_id=${dishId}`;
        const data = await this.fetchAPI(url, 'Ошибка загрузки ресторанов');
        
        if (!data || !data.restaurants || data.restaurants.length === 0) {
            this.showEmptyState('restaurants', `Рестораны с блюдом "${this.state.currentDish.name}" не найдены`);
            return;
        }
        
        console.log(`✅ Загружено ресторанов: ${data.restaurants.length}`);
        this.renderPriceComparison(data.restaurants);
    },
    
    /**
     * Отображение списка ресторанов с ценами
     */
    renderRestaurants(restaurants) {
        this.elements.restaurantsContainer.innerHTML = '';
        this.elements.restaurantsEmpty.classList.add('hidden');
        
        restaurants.forEach(restaurant => {
            const card = document.createElement('div');
            card.className = 'erb-restaurant-card';
            
            // Название ресторана
            const name = document.createElement('h4');
            name.className = 'erb-restaurant-name';
            name.textContent = restaurant.restaurant_name;
            
            // Цена (выделяем крупно)
            const price = document.createElement('div');
            price.className = 'erb-restaurant-price';
            price.textContent = `${restaurant.price} ₽`;
            
            // Адрес (если есть)
            let addressEl = null;
            if (restaurant.address && restaurant.address.trim()) {
                addressEl = document.createElement('p');
                addressEl.className = 'erb-restaurant-address';
                addressEl.innerHTML = `<span>📍</span> ${restaurant.address}`;
            }
            
            // Телефон (если есть)
            let phoneEl = null;
            if (restaurant.phone && restaurant.phone.trim()) {
                phoneEl = document.createElement('p');
                phoneEl.className = 'erb-restaurant-phone';
                phoneEl.innerHTML = `<span>📞</span> ${restaurant.phone}`;
            }
            
            // Кухни (если есть)
            let cuisineEl = null;
            if (restaurant.cuisine_types && restaurant.cuisine_types.trim()) {
                cuisineEl = document.createElement('p');
                cuisineEl.className = 'erb-restaurant-cuisine';
                cuisineEl.innerHTML = `<span>🍽️</span> ${restaurant.cuisine_types}`;
            }
            
            // Кнопка "Перейти к ресторану"
            const button = document.createElement('button');
            button.className = 'btn btn-primary erb-restaurant-btn';
            button.textContent = 'Перейти к ресторану';
            button.addEventListener('click', (e) => {
                e.stopPropagation();
                this.goToRestaurant(restaurant.restaurant_id);
            });
            
            // Собираем карточку
            card.appendChild(name);
            card.appendChild(price);
            if (addressEl) card.appendChild(addressEl);
            if (phoneEl) card.appendChild(phoneEl);
            if (cuisineEl) card.appendChild(cuisineEl);
            card.appendChild(button);
            
            this.elements.restaurantsContainer.appendChild(card);
        });
    },
   
    /**
     * Отображение сравнения цен по блюду
     */
    renderPriceComparison(restaurants) {
        const pricesGrid = document.getElementById('erb-prices-grid');
        if (!pricesGrid) return;
        
        pricesGrid.innerHTML = '';
        
        // Заголовок с названием блюда
        const title = document.createElement('h1');
        title.className = 'section-title';
        title.innerHTML = `🍽️ <span data-lang="price_comparison">Сравнение цен</span>: ${this.state.currentDish.name}`;
        pricesGrid.appendChild(title);
        
        // Сортируем рестораны по цене
        restaurants.sort((a, b) => a.price - b.price);
        
        restaurants.forEach(restaurant => {
            const card = document.createElement('div');
            card.className = 'restaurant-card';
            
            // Изображение ресторана (placeholder)
            const imageUrl = `https://source.unsplash.com/400x300/?restaurant,food&sig=${restaurant.restaurant_id}`;
            const imageDiv = document.createElement('div');
            imageDiv.className = 'restaurant-image';
            const imageEl = document.createElement('img');
            imageEl.src = imageUrl;
            imageEl.alt = restaurant.restaurant_name || 'Фото заведения';
            imageEl.loading = 'lazy';
            imageEl.onerror = function() {
                this.src = 'https://source.unsplash.com/400x300/?food';
            };
            imageDiv.appendChild(imageEl);
            
            // Информация о ресторане
            const infoDiv = document.createElement('div');
            infoDiv.className = 'restaurant-info';
            
            const name = document.createElement('h3');
            name.className = 'restaurant-title';
            name.textContent = restaurant.restaurant_name || 'Название не указано';
            
            const type = document.createElement('span');
            type.className = 'restaurant-type';
            type.textContent = restaurant.type || 'Тип не указан';
            
            const description = document.createElement('p');
            description.className = 'restaurant-description';
            description.textContent = `Цена блюда: ${restaurant.price} ₽`;
            
            // Мета информация
            const metaDiv = document.createElement('div');
            metaDiv.className = 'restaurant-meta';
            
            if (restaurant.address) {
                const addressSpan = document.createElement('span');
                addressSpan.innerHTML = `📍 ${restaurant.address}`;
                metaDiv.appendChild(addressSpan);
            }
            
            if (restaurant.phone) {
                const phoneSpan = document.createElement('span');
                phoneSpan.innerHTML = `📞 ${restaurant.phone}`;
                metaDiv.appendChild(phoneSpan);
            }
            
            // Собираем карточку
            infoDiv.appendChild(name);
            infoDiv.appendChild(type);
            infoDiv.appendChild(description);
            if (metaDiv.children.length > 0) {
                infoDiv.appendChild(metaDiv);
            }
            
            card.appendChild(imageDiv);
            card.appendChild(infoDiv);
            
            // Обработчик клика - перейти к ресторану
            card.addEventListener('click', () => this.goToRestaurant(restaurant.restaurant_id));
            
            pricesGrid.appendChild(card);
        });
    },

    /**
     * Переход к странице ресторана
     */
    goToRestaurant(restaurantId) {
        console.log(`🏪 Переход к ресторану ID: ${restaurantId}`);
        
        // Здесь можно реализовать переход к профилю ресторана
        // Например, открыть модальное окно или перейти на другую страницу
        
        // Вариант 1: Переход на страницу ресторана
        // window.location.href = `/restaurant.html?id=${restaurantId}`;
        
        // Вариант 2: Показать информацию в модальном окне
        alert(`Открытие страницы ресторана ID: ${restaurantId}\n\nЗдесь будет переход к профилю ресторана.`);
    },
    
    /**
     * Показать пустое состояние (когда нет данных)
     */
    showEmptyState(type, message) {
        console.warn(`⚠️ Пустое состояние: ${type} - ${message}`);
        
        const containers = {
            'cuisines': {
                container: this.elements.cuisinesContainer,
                empty: this.elements.cuisinesEmpty
            },
            'dishes': {
                container: this.elements.dishesContainer,
                empty: this.elements.dishesEmpty
            },
            'restaurants': {
                container: this.elements.restaurantsContainer,
                empty: this.elements.restaurantsEmpty
            }
        };
        
        const target = containers[type];
        if (target && target.container && target.empty) {
            target.container.innerHTML = '';
            target.empty.textContent = message;
            target.empty.classList.remove('hidden');
        }
    },
    
    /**
     * Показать сообщение об ошибке
     */
    showError(message) {
        console.error('❌ ERB Error:', message);
        
        // Можно показать toast уведомление или alert
        // Для простоты используем alert, но лучше заменить на красивое уведомление
        // alert(`Ошибка: ${message}`);
    }
};

// Инициализация при загрузке DOM
document.addEventListener('DOMContentLoaded', () => {
    ERB.init();
});

// Экспортируем для возможности использования в консоли для отладки
window.ERB = ERB;
