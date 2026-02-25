// ========== API CONFIGURATION ==========
const API_CONFIG = {
    baseURL: '/api',
    endpoints: {
        cuisines: '/cuisines.php',
        dishes: '/dishes.php',
        dishRestaurants: '/dish_restaurants.php',
        restaurants: '/restaurants.php',
        restaurantTypes: '/restaurant_types.php',
        restaurantsByType: '/restaurants_by_type.php',
        restaurantMenu: '/restaurant_menu.php'
    },
    placeholders: {
        dish: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDIwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIyMDAiIGhlaWdodD0iMjAwIiBmaWxsPSIjRjNGNEY2Ii8+CjxwYXRoIGQ9Ik0xMDAgMTAwSDE2MEwxNjAgMTYwSDEwMFYxMDAiIGZpbGw9IiM5Q0E0QUYiLz4KPHBhdGggZD0iTTEwMCAxMDBIMTQwVjE0MEgxMDBWMTAwWiIgZmlsbD0iI0Q0RDVERCIvPgo8Y2lyY2xlIGN4PSIxMjAiIGN5PSIxMjAiIHI9IjEwIiBmaWxsPSIjOUNBNEFBIi8+Cjwvc3ZnPgo=',
        restaurant: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDIwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIyMDAiIGhlaWdodD0iMjAwIiBmaWxsPSIjRjNGNEY2Ii8+CjxwYXRoIGQ9Ik0xMDAgMTAwSDE2MEwxNjAgMTYwSDEwMFYxMDAiIGZpbGw9IiM5Q0E0QUYiLz4KPHBhdGggZD0iTTEwMCAxMDBIMTQwVjE0MEgxMDBWMTAwWiIgZmlsbD0iI0Q0RDVERCIvPgo8Y2lyY2xlIGN4PSIxMjAiIGN5PSIxMjAiIHI9IjEwIiBmaWxsPSIjOUNBNEFBIi8+Cjx0ZXh0IHg9IjEwMCIgeT0iMTgwIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjNkI3MjgwIiBmb250LXNpemU9IjE0IiBmb250LWZhbWlseT0iQXJpYWwiPk5ldCBmb3VuZDwvdGV4dD4KPC9zdmc+Cg=='
    }
};

// ========== API HELPER FUNCTIONS ==========
/**
 * Универсальная функция для запросов к API
 * @param {string} endpoint - Путь к endpoint API
 * @param {Object} params - Параметры запроса
 * @returns {Promise<Object|null>} - Данные от API или null при ошибке
 * 
 * i18n-ready: Функция готова для мультиязычности через параметр ?lang=ru/en/kz
 * TODO: Добавить параметр lang в запросы после реализации i18n на backend
 */
async function fetchAPI(endpoint, params = {}) {
    try {
        // i18n: можно добавить params.lang = currentLanguage
        const url = new URL(`${API_CONFIG.baseURL}${endpoint}`, window.location.origin);
        Object.keys(params).forEach(key => url.searchParams.append(key, params[key]));
        
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
            const data = await response.json();
            return data;
    } catch (error) {
        console.error('API Error:', error);
        return null;
    }
}

// Safely parse JSON from a fetch Response, even if body is empty.
// Returns null if response body is empty or invalid JSON.
async function readJsonSafe(response) {
    const text = await response.text();
    if (!text) return null;
    try {
        return JSON.parse(text);
    } catch (e) {
        return null;
    }
}

/**
 * Получает URL изображения или placeholder
 * @param {string} url - URL изображения
 * @param {string} type - Тип placeholder ('dish' или 'restaurant')
 * @returns {string} - URL изображения или placeholder
 */
function getImageUrl(url, type = 'dish') {
    if (!url || url === '' || url === 'null') {
        return API_CONFIG.placeholders[type];
    }
    
    // Для локальной разработки заменяем продакшен URL на localhost
    if (window.location.hostname === 'localhost' && url.startsWith('https://www.restor-one.com/')) {
        return url.replace('https://www.restor-one.com/', 'http://localhost:3000/');
    }
    
    return url;
}

// ========== DATA STORAGE ==========
let currentUser = null;
let businessUsers = JSON.parse(localStorage.getItem('restor1_business_users')) || [];
let regularUsers = JSON.parse(localStorage.getItem('restor1_regular_users')) || [];
let reviews = JSON.parse(localStorage.getItem('restor1_reviews')) || [];
let currentLanguage = localStorage.getItem('restor1_language') || 'ru';
let currentRestaurantForReview = null;

// Загрузка currentUser из localStorage с преобразованием
const storedUser = localStorage.getItem('restor1_currentUser');
if (storedUser) {
    currentUser = JSON.parse(storedUser);
    // Преобразование restaurant_id в restaurantId для совместимости
    if (currentUser && currentUser.restaurant_id && !currentUser.restaurantId) {
        currentUser.restaurantId = currentUser.restaurant_id;
    }
}

// ========== TRANSLATIONS ==========
const translations = {
    ru: {
        logo: 'Restor-1',
        nav_erb: 'Единый Реестр Блюд',
        nav_restaurants: 'Заведения',
        nav_dashboard: 'Панель управления',
        btn_register: 'Регистрация',
        btn_login: 'Вход',
        btn_cabinet: 'Бизнес-кабинет',
        btn_logout: 'Выйти',
        hero_title: 'Добро пожаловать в Restor-1!',
        hero_subtitle: 'Единая платформа для поиска блюд и управления меню ресторанов. Найдите любимые блюда по лучшим ценам или зарегистрируйте свое заведение!',
        hero_view_dishes: 'Посмотреть блюда',
        hero_register_business: 'Зарегистрировать заведение',
        feature1_title: 'Единый Реестр Блюд',
        feature1_desc: 'Более 30 блюд из разных кухонь мира. Сравнивайте цены в разных заведениях и выбирайте лучшее предложение!',
        feature2_title: 'Заведения города',
        feature2_desc: 'Рестораны, кафе, кофейни и другие места. Узнайте меню и цены перед визитом!',
        feature3_title: 'Для бизнеса',
        feature3_desc: 'Зарегистрируйте свое заведение, управляйте меню и привлекайте клиентов!',
        feature4_title: 'Отзывы',
        feature4_desc: 'Читайте отзывы других пользователей и делитесь своим опытом!',
        erb_title: 'Единый Реестр Блюд',
        erb_subtitle: 'Выберите кухню, чтобы увидеть все блюда с ценами по заведениям',
        restaurants_title: 'Заведения',
        restaurants_subtitle: 'Список всех зарегистрированных заведений',
        register_title: 'Регистрация',
        tab_business: 'Для бизнеса',
        tab_user: 'Для пользователей',
        label_owner_name: 'ФИО владельца/доверенного лица',
        label_restaurant_name: 'Название заведения',
        label_restaurant_type: 'Тип заведения',
        option_select_type: 'Выберите тип',
        type_restaurant: 'Ресторан',
        type_cafe: 'Кафе',
        type_coffee: 'Кофейня',
        type_bar: 'Бар',
        type_fastfood: 'Фастфуд',
        label_cuisines: 'Кухни (выберите все, что готовите)',
        label_address: 'Адрес',
        label_phone: 'Телефон',
        label_password: 'Пароль',
        label_confirm_password: 'Подтверждение пароля',
        label_founding_doc: 'Учредительный документ',
        upload_click: 'Нажмите для загрузки файла',
        btn_register_submit: 'Зарегистрироваться',
        already_have_account: 'Уже есть аккаунт?',
        login: 'Войти',
        label_full_name: 'ФИО',
        login_title: 'Войдите в систему',
        btn_login_submit: 'Войти',
        no_account: 'Нет аккаунта?',
        register: 'Зарегистрироваться',
        dashboard_title: 'Бизнес-кабинет',
        cabinet_overview: 'Обзор',
        cabinet_my_restaurant: 'Моё заведение',
        cabinet_my_menu: 'Моё меню',
        cabinet_reviews: 'Отзывы',
        cabinet_edit: 'Редактировать',
        welcome: 'Добро пожаловать!',
        dashboard_description: 'Управляйте своим заведением в одном месте. Добавляйте блюда из Единого Реестра Блюд, устанавливайте свои цены и привлекайте новых клиентов!',
        stats: 'Статистика',
        dishes_in_menu: 'Блюд в меню: ',
        menu_management: 'Управление меню',
        add_dishes_description: 'Добавляйте блюда из ЕРБ и устанавливайте цены',
        reviews: 'Отзывы',
        total_reviews: 'Всего отзывов: ',
        my_menu_title: 'Моё меню',
        view_my_menu: 'Просмотр меню',
        import_menu: 'Импорт меню',
        add_dishes_from_erb: 'Добавить блюда из ЕРБ',
                add_dishes_from_file: 'Импорт через GPT',
        import_menu_title: 'Импорт меню через GPT',
        import_menu_desc: 'Загрузите меню из Word/PDF и отправьте в GPT прямо в личном кабинете',
        open_full_import_page: 'Открыть полноэкранно',
        import_menu_hint: 'После отправки откроется предпросмотр и подтверждение добавления блюд.',
        import_menu_launch: 'Откройте https://<ваш_домен>/registr_login/Registr_login_profile_mainPage.html#dashboard на хостинге, перейдите в «Моё меню» и загрузите файл.',
        restaurant_reviews: 'Отзывы о заведении',
        edit_restaurant_info: 'Редактировать информацию о заведении',
        save_changes: 'Сохранить изменения',
        select_dishes_from_erb: 'Выберите блюда из Единого Реестра Блюд',
        select_dishes_instruction: 'Отметьте нужные блюда галочками и укажите цены для вашего заведения',
        add_selected_dishes: 'Добавить выбранные блюда',
        cancel: 'Отмена',
        write_review: 'Написать отзыв',
        rating: 'Оценка',
        your_review: 'Ваш отзыв',
        publish_review: 'Опубликовать отзыв',
        back: 'Назад',
        leave_review: 'Оставить отзыв',
        view_menu: 'Посмотреть меню',
        no_reviews: 'Пока нет отзывов',
        dishes_count: 'Блюд в меню: ',
        btn_map: 'На Карту',
        view_restaurants: 'Посмотреть заведения',
        back_to_cuisines: 'Назад к кухням'
    },
    kz: {
        logo: 'Restor-1',
        nav_erb: 'Тағамдардың Бірыңғай Тізілімі',
        nav_restaurants: 'Мекемелер',
        nav_dashboard: 'Басқару панелі',
        btn_register: 'Тіркелу',
        btn_login: 'Кіру',
        btn_cabinet: 'Бизнес-кабинет',
        btn_logout: 'Шығу',
        hero_title: 'Restor-1-ге қош келдіңіз!',
        hero_subtitle: 'Тағамдарды іздеу және мейрамханалардың мәзірін басқару үшін бірыңғай платформа. Сүйікті тағамдарыңызды ең жақсы бағаларда табыңыз немесе өз мекемеңізді тіркеңіз!',
        hero_view_dishes: 'Тағамдарды қарау',
        hero_register_business: 'Мекемені тіркеу',
        feature1_title: 'Тағамдардың Бірыңғай Тізілімі',
        feature1_desc: 'Әлемнің әртүрлі ас мәдениеттерінен 30-дан астам тағам. Әртүрлі мекемелердегі бағаларды салыстырыңыз және ең жақсы ұсынысты таңдаңыз!',
        feature2_title: 'Қаланың мекемелері',
        feature2_desc: 'Мейрамханалар, кафелер, кофейнялар және басқа орындар. Барардан бұрын мәзір мен бағаларды біліңіз!',
        feature3_title: 'Бизнес үшін',
        feature3_desc: 'Өз мекемеңізді тіркеңіз, мәзірді басқарыңыз және клиенттерді тартыңыз!',
        feature4_title: 'Пікірлер',
        feature4_desc: 'Басқа пайдаланушылардың пікірлерін оқыңыз және өз тәжірибеңізбен бөлісіңіз!',
        erb_title: 'Тағамдардың Бірыңғай Тізілімі',
        erb_subtitle: 'Барлық тағамдарды мекемелер бойынша бағаларымен көру үшін ас мәдениетін таңдаңыз',
        restaurants_title: 'Мекемелер',
        restaurants_subtitle: 'Барлық тіркелген мекемелердің тізімі',
        register_title: 'Тіркелу',
        tab_business: 'Бизнес үшін',
        tab_user: 'Пайдаланушылар үшін',
        label_owner_name: 'Иесінің/сенімгердің ТАӘ',
        label_restaurant_name: 'Мекеменің атауы',
        label_restaurant_type: 'Мекеме түрі',
        option_select_type: 'Түрін таңдаңыз',
        type_restaurant: 'Мейрамхана',
        type_cafe: 'Кафе',
        type_coffee: 'Кофейня',
        type_bar: 'Бар',
        type_fastfood: 'Фастфуд',
        label_cuisines: 'Ас мәдениеттері (дайындайтын барлығын таңдаңыз)',
        label_address: 'Мекенжай',
        label_phone: 'Телефон',
        label_password: 'Құпия сөз',
        label_confirm_password: 'Құпия сөзді растау',
        label_founding_doc: 'Құрылтай құжаты',
        upload_click: 'Файлды жүктеу үшін басыңыз',
        btn_register_submit: 'Тіркелу',
        already_have_account: 'Аккаунт бар ма?',
        login: 'Кіру',
        label_full_name: 'ТАӘ',
        login_title: 'Жүйеге кіріңіз',
        btn_login_submit: 'Кіру',
        no_account: 'Аккаунт жоқ па?',
        register: 'Тіркелу',
        dashboard_title: 'Бизнес-кабинет',
        cabinet_overview: 'Шолу',
        cabinet_my_restaurant: 'Менің мекемем',
        cabinet_my_menu: 'Менің мәзірім',
        cabinet_reviews: 'Пікірлер',
        cabinet_edit: 'Өңдеу',
        welcome: 'Қош келдіңіз!',
        dashboard_description: 'Өз мекемеңізді бір жерден басқарыңыз. ТБТ-дан тағамдар қосыңыз, бағаларды белгілеңіз және жаңа клиенттерді тартыңыз!',
        stats: 'Статистика',
        dishes_in_menu: 'Мәзірдегі тағамдар: ',
        menu_management: 'Мәзірді басқару',
        add_dishes_description: 'ТБТ-дан тағамдар қосыңыз және бағаларды белгілеңіз',
        reviews: 'Пікірлер',
        total_reviews: 'Барлығы пікірлер: ',
        my_menu_title: 'Менің мәзірім',
        add_dishes_from_erb: 'ТБТ-дан тағамдар қосу',
        add_dishes_from_file: 'GPT арқылы импорт',
        import_menu_title: 'GPT арқылы мәзір импорттау',
        import_menu_desc: 'Word/PDF файлдағы мәзірді осы кабинеттен GPT-ке жіберіңіз',
        open_full_import_page: 'Толық экранда ашу',
        import_menu_hint: 'Жібергеннен кейін алдын ала қарау және растау парағы ашылады.',
        import_menu_launch: 'Хостингте https://<сайтыңыз>/registr_login/Registr_login_profile_mainPage.html#dashboard сілтемесін ашып, «Менің мәзірім» бөліміне өтіп файлды жүктеңіз.',
        restaurant_reviews: 'Мекеме туралы пікірлер',
        edit_restaurant_info: 'Мекеме туралы ақпаратты өңдеу',
        save_changes: 'Өзгерістерді сақтау',
        select_dishes_from_erb: 'Тағамдардың Бірыңғай Тізілімінен тағамдарды таңдаңыз',
        select_dishes_instruction: 'Қажетті тағамдарды белгілеңіз және өз мекемеңіз үшін бағаларды көрсетіңіз',
        add_selected_dishes: 'Таңдалған тағамдарды қосу',
        cancel: 'Болдырмау',
        write_review: 'Пікір жазу',
        rating: 'Бағалау',
        your_review: 'Сіздің пікіріңіз',
        publish_review: 'Пікірді жариялау',
        back: 'Артқа',
        leave_review: 'Пікір қалдыру',
        view_menu: 'Мәзірді қарау',
        no_reviews: 'Әзірге пікірлер жоқ',
        dishes_count: 'Мәзірдегі тағамдар: ',
        btn_map: 'Картаға',
        view_restaurants: 'Мекемелерді қарау',
        back_to_cuisines: 'Ас мәдениеттеріне қайту'
    },
    en: {
        logo: 'Restor-1',
        nav_erb: 'Unified Dishes Registry',
        nav_restaurants: 'Restaurants',
        nav_dashboard: 'Dashboard',
        btn_register: 'Register',
        btn_login: 'Login',
        btn_cabinet: 'Business Cabinet',
        btn_logout: 'Logout',
        hero_title: 'Welcome to Restor-1!',
        hero_subtitle: 'Unified platform for finding dishes and managing restaurant menus. Find your favorite dishes at the best prices or register your establishment!',
        hero_view_dishes: 'View Dishes',
        hero_register_business: 'Register Establishment',
        feature1_title: 'Unified Dishes Registry',
        feature1_desc: 'More than 30 dishes from different world cuisines. Compare prices in different establishments and choose the best offer!',
        feature2_title: 'City Establishments',
        feature2_desc: 'Restaurants, cafes, coffee shops and other places. Learn about menu and prices before visiting!',
        feature3_title: 'For Business',
        feature3_desc: 'Register your establishment, manage menu and attract customers!',
        feature4_title: 'Reviews',
        feature4_desc: 'Read reviews from other users and share your experience!',
        erb_title: 'Unified Dishes Registry',
        erb_subtitle: 'Select cuisine to see all dishes with prices by establishments',
        restaurants_title: 'Establishments',
        restaurants_subtitle: 'List of all registered establishments',
        register_title: 'Registration',
        tab_business: 'For Business',
        tab_user: 'For Users',
        label_owner_name: 'Owner/Authorized Person Full Name',
        label_restaurant_name: 'Establishment Name',
        label_restaurant_type: 'Establishment Type',
        option_select_type: 'Select Type',
        type_restaurant: 'Restaurant',
        type_cafe: 'Cafe',
        type_coffee: 'Coffee Shop',
        type_bar: 'Bar',
        type_fastfood: 'Fast Food',
        label_cuisines: 'Cuisines (select all you cook)',
        label_address: 'Address',
        label_phone: 'Phone',
        label_password: 'Password',
        label_confirm_password: 'Confirm Password',
        label_founding_doc: 'Founding Document',
        upload_click: 'Click to upload file',
        btn_register_submit: 'Register',
        already_have_account: 'Already have an account?',
        login: 'Login',
        label_full_name: 'Full Name',
        login_title: 'Log in to the system',
        btn_login_submit: 'Login',
        no_account: 'No account?',
        register: 'Register',
        dashboard_title: 'Business Cabinet',
        cabinet_overview: 'Overview',
        cabinet_my_restaurant: 'My Establishment',
        cabinet_my_menu: 'My Menu',
        cabinet_reviews: 'Reviews',
        cabinet_edit: 'Edit',
        welcome: 'Welcome!',
        dashboard_description: 'Manage your establishment in one place. Add dishes from the Unified Dishes Registry, set your prices and attract new customers!',
        stats: 'Statistics',
        dishes_in_menu: 'Dishes in menu: ',
        menu_management: 'Menu Management',
        add_dishes_description: 'Add dishes from UDR and set prices',
        reviews: 'Reviews',
        total_reviews: 'Total reviews: ',
        my_menu_title: 'My Menu',
        view_my_menu: 'View Menu',
        import_menu: 'Import Menu',
        add_dishes_from_erb: 'Add Dishes from UDR',
        add_dishes_from_file: 'Import with GPT',
        import_menu_title: 'Import menu with GPT',
        import_menu_desc: 'Upload a Word/PDF menu and send it to GPT right inside the cabinet',
        open_full_import_page: 'Open full page',
        import_menu_hint: 'After submitting you will see a preview page to confirm adding dishes.',
        import_menu_launch: 'On hosting open https://<your_domain>/registr_login/Registr_login_profile_mainPage.html#dashboard, go to "My Menu" and upload the file.',
        restaurant_reviews: 'Establishment Reviews',
        edit_restaurant_info: 'Edit Establishment Information',
        save_changes: 'Save Changes',
        select_dishes_from_erb: 'Select Dishes from Unified Dishes Registry',
        select_dishes_instruction: 'Check the dishes you need and specify prices for your establishment',
        add_selected_dishes: 'Add Selected Dishes',
        cancel: 'Cancel',
        write_review: 'Write Review',
        rating: 'Rating',
        your_review: 'Your Review',
        publish_review: 'Publish Review',
        back: 'Back',
        leave_review: 'Leave Review',
        view_menu: 'View Menu',
        no_reviews: 'No reviews yet',
        dishes_count: 'Dishes in menu: ',
        btn_map: 'To Map',
        view_restaurants: 'View Restaurants',
        back_to_cuisines: 'Back to Cuisines'
    }
};

// ========== ЕДИНЫЙ РЕЕСТР БЛЮД (ДАННЫЕ ЗАГРУЖАЮТСЯ С СЕРВЕРА) ==========
// const ERB_DATABASE = { ... }; // Удалено для перехода на динамическую загрузку


// ========== INITIALIZATION ==========
window.onload = function() {
    // Восстанавливаем секцию из URL hash ДО рендеринга (убирает мигание)
    const hash = window.location.hash.substring(1);
    if (hash) {
        const sectionElement = document.getElementById(hash);
        if (sectionElement) {
            // Быстро показываем нужную секцию до полной инициализации
            document.querySelectorAll('.section').forEach(section => {
                section.classList.remove('active');
            });
            sectionElement.classList.add('active');
        }
    }
    
    // Помечаем что JS загружен (убирает дополнительное скрытие из CSS)
    document.body.classList.add('js-loaded');
    
    checkAuth();
	setupGptImportLinks();
    renderCuisines();
    renderRestaurantTypes(); // Changed from renderRestaurants()
    renderCuisinesCheckboxes();
    changeLanguage(); // Apply saved language
    document.getElementById('languageSelector').value = currentLanguage;
    
    // Инициализируем секцию если нужно
    if (hash === 'dashboard' && currentUser && currentUser.type === 'business') {
        updateDashboardInfo();
    }
};

// Обработчик для кнопки "Назад/Вперед" браузера
window.addEventListener('hashchange', function() {
    const hash = window.location.hash.substring(1);
    if (hash) {
        const sectionElement = document.getElementById(hash);
        if (sectionElement) {
            // Показываем секцию без добавления нового hash (чтобы не дублировать в истории)
            document.querySelectorAll('.section').forEach(section => {
                section.classList.remove('active');
            });
            sectionElement.classList.add('active');
            
            // Инициализация секций если нужно
            if (hash === 'dashboard' && currentUser && currentUser.type === 'business') {
                updateDashboardInfo();
            }
            if (hash === 'erb') {
                renderCuisines();
            }
            if (hash === 'restaurants') {
                renderRestaurantTypes();
            }
            
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    } else {
        // Если hash пустой, показываем home
        document.querySelectorAll('.section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById('home').classList.add('active');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
});

// ========== TRANSLATION ==========
function changeLanguage() {
    const lang = document.getElementById('languageSelector').value;
    applyTranslations(lang);
}

// Apply translations for a given language (used on init and when selector changes)
function applyTranslations(lang) {
    if (!translations[lang]) lang = 'ru';
    currentLanguage = lang;
    localStorage.setItem('restor1_language', currentLanguage);

    // Update all elements with data-lang attribute
    document.querySelectorAll('[data-lang]').forEach(element => {
        const key = element.getAttribute('data-lang');
        const text = translations[currentLanguage][key];
        if (typeof text === 'undefined') return;

        if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA' || element.tagName === 'SELECT') {
            element.placeholder = text;
        } else {
            element.textContent = text;
        }
    });

    // Refresh stats if in dashboard
    if (currentUser && currentUser.type === 'business') {
        updateDashboardInfo();
    }
}

// ========== AUTH TAB SWITCHING ==========
function switchTab(type) {
    const tabs = document.querySelectorAll('.auth-tab');
    tabs.forEach(tab => tab.classList.remove('active'));
    event.target.classList.add('active');
    
    if (type === 'business') {
        document.getElementById('businessRegisterForm').classList.remove('hidden');
        document.getElementById('userRegisterForm').classList.add('hidden');
    } else {
        document.getElementById('businessRegisterForm').classList.add('hidden');
        document.getElementById('userRegisterForm').classList.remove('hidden');
    }
}

// ========== CUISINES CHECKBOXES ==========
async function renderCuisinesCheckboxes() {
    const containers = [
        document.getElementById('cuisinesCheckboxes'),
        document.getElementById('editCuisinesCheckboxes')
    ];

    try {
        const response = await fetch('../api/get_cuisines.php');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        // API возвращает { success: true, cuisines: [...] } — поддерживаем оба варианта
        const cuisines = Array.isArray(data) ? data : (Array.isArray(data.cuisines) ? data.cuisines : []);

        containers.forEach(container => {
            if (!container) return;
            container.innerHTML = '';
                cuisines.forEach(cuisine => {
                    const value = (typeof cuisine === 'string') ? cuisine : (cuisine.name || '');
                    if (!value) return;
                    const safeId = `${container.id}_${value}`.replace(/[^a-zA-Z0-9_-]/g, '_');
                    const item = document.createElement('div');
                    item.className = 'checkbox-item';
                    item.innerHTML = `
                        <input type="checkbox" name="cuisines" value="${value}" id="${safeId}">
                        <label for="${safeId}">${value}</label>
                    `;
                    container.appendChild(item);
                });
        });
    } catch (error) {
        console.error("Failed to load cuisines for checkboxes:", error);
        containers.forEach(container => {
            if (container) {
                container.innerHTML = '<p style="color: red;">Ошибка загрузки кухонь</p>';
            }
        });
    }
}

// ========== NAVIGATION FUNCTIONS ==========
function showCuisineDishes(cuisineName) {
    // Переход к секции erb-dishes
    showSection('erb-dishes');
    document.getElementById('erbDishesTitle').textContent = `Блюда кухни: ${cuisineName}`;
    // TODO: Загрузить блюда для выбранной кухни
}

function showRestaurantsByType(typeName) {
    // Переход к секции restaurants с фильтром по типу
    showSection('restaurants');
    // Фильтруем по типу через поиск
    const searchEl = document.getElementById('search-input') || document.getElementById('restaurantSearchInput');
    if (searchEl) searchEl.value = typeName;
    renderRestaurants(typeName);
}

// ========== HELPER FUNCTIONS ==========
function getCuisineIcon(cuisineName) {
    const icons = {
        'Итальянская кухня': '🍝',
        'Японская кухня': '🍱',
        'Русская кухня': '🥔',
        'Китайская кухня': '🥢',
        'Французская кухня': '🥖',
        'Мексиканская кухня': '🌮',
        'Индийская кухня': '🍛',
        'Грузинская кухня': '🥘',
        'Узбекская кухня': '🥙',
        'Казахская кухня': '🍖'
    };
    return icons[cuisineName] || '🍽️';
}

function getTypeDescription(cuisineName) {
    const descriptions = {
        'Итальянская кухня': 'Вкусные блюда этой кухни',
        'Японская кухня': 'Вкусные блюда этой кухни',
        'Русская кухня': 'Вкусные блюда этой кухни',
        'Китайская кухня': 'Вкусные блюда этой кухни',
        'Французская кухня': 'Вкусные блюда этой кухни',
        'Мексиканская кухня': 'Вкусные блюда этой кухни',
        'Индийская кухня': 'Вкусные блюда этой кухни',
        'Грузинская кухня': 'Вкусные блюда этой кухни',
        'Узбекская кухня': 'Вкусные блюда этой кухни',
        'Казахская кухня': 'Вкусные блюда этой кухни'
    };
    return descriptions[cuisineName] || 'Вкусные блюда этой кухни';
}

function getTypeIcon(typeName) {
    const icons = {
        'Ресторан': '🏪',
        'Кафе': '☕',
        'Бар': '🍸',
        'Фастфуд': '🍔',
        'Кофейня': '🧁',
        'Столовая': '🍽️',
        'Пиццерия': '🍕',
        'Суши-бар': '🍱'
    };
    return icons[typeName] || '🏪';
}

function getTypeDescription(typeName) {
    const descriptions = {
        'Ресторан': 'Полноценное заведение с разнообразным меню',
        'Кафе': 'Уютное место для кофе и легких закусок',
        'Бар': 'Место для напитков и вечернего отдыха',
        'Фастфуд': 'Быстрая еда на вынос',
        'Кофейня': 'Специализируется на кофе и десертах',
        'Столовая': 'Домашняя кухня по доступным ценам',
        'Пиццерия': 'Итальянская кухня и пицца',
        'Суши-бар': 'Японская кухня и суши'
    };
    return descriptions[typeName] || 'Заведение общественного питания';
}

// ========== RENDER FUNCTIONS ==========
async function renderCuisinesLegacy() {
    const container = document.getElementById('cuisines-grid');
    if (!container) {
        console.error('cuisines-grid element not found');
        return;
    }

    try {
        container.innerHTML = '<p>Загрузка кухонь...</p>';
        const response = await fetch('../api/get_cuisines.php');
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        const data = await response.json();
        
        if (!data.success || !Array.isArray(data.cuisines)) {
            container.innerHTML = '<p>Ошибка загрузки кухонь</p>';
            return;
        }

        container.innerHTML = '';
        data.cuisines.forEach(cuisineName => {
            const card = document.createElement('div');
            card.className = 'cuisine-card';
            card.innerHTML = `
                <div class="cuisine-icon">${getCuisineIcon(cuisineName)}</div>
                <h3>${cuisineName}</h3>
                <p>${getCuisineDescription(cuisineName)}</p>
            `;
            card.addEventListener('click', () => showCuisineDishes(cuisineName));
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error rendering cuisines:', error);
        container.innerHTML = '<p>Ошибка загрузки кухонь</p>';
    }
}

async function renderRestaurantTypes() {
    const container = document.getElementById('restaurant-types-grid');
    if (!container) {
        console.error('restaurant-types-grid element not found');
        return;
    }

    try {
        container.innerHTML = '<p>Загрузка типов заведений...</p>';
        const response = await fetch('../api/restaurant_types.php');
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        const types = await response.json();
        
        if (!Array.isArray(types)) {
            container.innerHTML = '<p>Ошибка загрузки типов заведений</p>';
            return;
        }

        container.innerHTML = '';
        types.forEach(typeObj => {
            const typeName = typeObj.type;
            const card = document.createElement('div');
            card.className = 'restaurant-type-card';
            card.innerHTML = `
                <div class="type-icon">${getTypeIcon(typeName)}</div>
                <h3>${typeName}</h3>
                <p>${getTypeDescription(typeName)}</p>
            `;
            card.addEventListener('click', () => showRestaurantsByType(typeName, typeName));
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error rendering restaurant types:', error);
        container.innerHTML = '<p>Ошибка загрузки типов заведений</p>';
    }
}

async function renderRestaurants(searchQuery = '') {
    const container = document.getElementById('restaurants-grid');
    const loadingIndicator = document.getElementById('loadingIndicator');
    
    if (!container) {
        console.error('restaurants-grid element not found');
        return;
    }

    try {
        loadingIndicator.style.display = 'block';
        container.innerHTML = '';
        
        const params = new URLSearchParams();
        if (searchQuery.trim()) {
            params.append('search', searchQuery.trim());
        }
        
        const response = await fetch(`../api/restaurants.php?${params}`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        const data = await response.json();
        const restaurants = data.data || [];
        
        if (restaurants.length === 0) {
            container.innerHTML = '<p>Рестораны не найдены</p>';
            return;
        }

        restaurants.forEach(restaurant => {
            const card = document.createElement('div');
            card.className = 'restaurant-card';
            card.innerHTML = `
                <div class="restaurant-image">
                    <img src="${getImageUrl(restaurant.image_url || restaurant.img_url, 'restaurant')}" alt="${restaurant.name}" onerror="this.src='${API_CONFIG.placeholders.restaurant}'">
                </div>
                <div class="restaurant-info">
                    <h3 class="restaurant-name">${restaurant.name}</h3>
                    <p class="restaurant-cuisine">${restaurant.type || 'Не указан'}</p>
                    <p class="restaurant-address">${restaurant.address || 'Адрес не указан'}</p>
                    <div class="restaurant-rating">
                        ⭐ ${restaurant.rating || 'Н/Д'}
                    </div>
                    <div class="restaurant-actions">
                        <button class="btn-details" onclick="showRestaurantDetail(${restaurant.id})">Подробнее</button>
                        <button class="btn-route" onclick="buildRoute(${restaurant.latitude || 0}, ${restaurant.longitude || 0})">Маршрут</button>
                    </div>
                </div>
            `;
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error rendering restaurants:', error);
        container.innerHTML = '<p>Ошибка загрузки ресторанов</p>';
    } finally {
        loadingIndicator.style.display = 'none';
    }
}

// ========== SEARCH FUNCTIONALITY ==========
// ========== RESTAURANT DETAIL ==========
async function showRestaurantDetail(restaurantId) {
    // Переход к секции restaurant-detail
    showSection('restaurant-detail');
    const container = document.getElementById('restaurantDetailContent');
    if (!container) return;
    
    container.innerHTML = '<p>Загрузка информации о ресторане...</p>';
    
    try {
        const response = await fetch(`../api/restaurant_details.php?id=${restaurantId}`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        const data = await response.json();
        
        if (data.error) {
            container.innerHTML = `<p>Ошибка: ${data.error}</p>`;
            return;
        }
        
        const restaurant = data.restaurant || data;
        const menu = data.menu || [];
        
        container.innerHTML = `
            <div class="restaurant-detail-header">
                <h2>${restaurant.name}</h2>
                <div class="restaurant-detail-meta">
                    <span class="restaurant-type">${restaurant.type || 'Не указан'}</span>
                    <span class="restaurant-rating">⭐ ${restaurant.rating || 'Н/Д'}</span>
                </div>
            </div>
            
            <div class="restaurant-detail-info">
                <div class="info-item">
                    <strong>Адрес:</strong> ${restaurant.address || 'Не указан'}
                </div>
                <div class="info-item">
                    <strong>Телефон:</strong> ${restaurant.phone || 'Не указан'}
                </div>
                <div class="info-item">
                    <strong>Email:</strong> ${restaurant.email || 'Не указан'}
                </div>
                <div class="info-item">
                    <strong>Кухни:</strong> ${restaurant.cuisines || 'Не указаны'}
                </div>
                <div class="info-item">
                    <strong>Средний чек:</strong> ${restaurant.avg_price ? restaurant.avg_price + ' ₸' : 'Не указан'}
                </div>
            </div>
            
            ${menu.length > 0 ? `
                <div class="restaurant-menu">
                    <h3>Меню</h3>
                    <div class="menu-grid">
                        ${menu.map(dish => `
                            <div class="menu-item">
                                <div class="menu-item-image">
                                    <img src="${getImageUrl(dish.image, 'dish')}" alt="${dish.name}" onerror="this.src='${API_CONFIG.placeholders.dish}'">
                                </div>
                                <div class="menu-item-info">
                                    <h4>${dish.name}</h4>
                                    <p class="menu-item-description">${dish.description || ''}</p>
                                    <p class="menu-item-price">${dish.price} ₸</p>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            ` : '<p>Меню пока не добавлено</p>'}
        `;
    } catch (error) {
        console.error('Error loading restaurant details:', error);
        container.innerHTML = '<p>Ошибка загрузки информации о ресторане</p>';
    }
}

// ========== AUTHENTICATION ==========
function checkAuth() {
    const savedUser = localStorage.getItem('restor1_currentUser');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        if (currentUser.type === 'business') {
            showBusinessState();
        } else {
            showUserState();
        }
    }
}

function showBusinessState() {
    document.getElementById('authButtons').classList.add('hidden');
    document.getElementById('businessButtons').classList.remove('hidden');
    document.getElementById('userButtons').classList.add('hidden');
    document.getElementById('publicNav').classList.add('hidden');
    document.getElementById('cabinetNav').classList.remove('hidden');
    document.getElementById('userNav').classList.add('hidden');
    
    // Показываем иконку профиля
    const profileIconBtn = document.getElementById('profileIconBtn');
    if (profileIconBtn) {
        profileIconBtn.classList.remove('hidden');
        const firstLetter = (currentUser.name || 'B')[0].toUpperCase();
        document.getElementById('profileIconLetter').textContent = firstLetter;
    }
}

function showUserState() {
    document.getElementById('authButtons').classList.add('hidden');
    document.getElementById('businessButtons').classList.add('hidden');
    document.getElementById('userButtons').classList.remove('hidden');
    document.getElementById('publicNav').classList.add('hidden');
    document.getElementById('cabinetNav').classList.add('hidden');
    document.getElementById('userNav').classList.remove('hidden');
    
    // Показываем иконку профиля
    const profileIconBtn = document.getElementById('profileIconBtn');
    if (profileIconBtn) {
        profileIconBtn.classList.remove('hidden');
        const firstLetter = (currentUser.name || 'U')[0].toUpperCase();
        document.getElementById('profileIconLetter').textContent = firstLetter;
    }
}

function showLoggedOutState() {
    document.getElementById('authButtons').classList.remove('hidden');
    document.getElementById('businessButtons').classList.add('hidden');
    document.getElementById('userButtons').classList.add('hidden');
    document.getElementById('publicNav').classList.remove('hidden');
    document.getElementById('cabinetNav').classList.add('hidden');
    document.getElementById('userNav').classList.add('hidden');
    
    // Скрываем иконку профиля
    const profileIconBtn = document.getElementById('profileIconBtn');
    if (profileIconBtn) {
        profileIconBtn.classList.add('hidden');
    }
}

async function handleBusinessRegister(event) {
    event.preventDefault();
    
    const password = document.getElementById('regPassword').value;
    const confirmPassword = document.getElementById('regConfirmPassword').value;
    
    if (password !== confirmPassword) {
        showAlert('Пароли не совпадают!', 'error');
        return;
    }
    
    const email = document.getElementById('regEmail').value;
    
    // Get selected cuisines
    const selectedCuisines = Array.from(document.querySelectorAll('input[name="cuisines"]:checked'))
        .map(cb => cb.value);
    
    if (selectedCuisines.length === 0) {
        showAlert('Выберите хотя бы одну кухню!', 'error');
        return;
    }
    
    const newUser = {
        type: 'business',
        ownerName: document.getElementById('regOwnerName').value,
        email: email,
        restaurantName: document.getElementById('regRestaurantName').value,
        restaurantType: document.getElementById('regRestaurantType').value,
        cuisines: selectedCuisines,
        address: document.getElementById('regAddress').value,
        phone: document.getElementById('regPhone').value,
        password: password
    };
    
    try {
        const response = await fetch('/api/auth.php?action=register', {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify({
                email: newUser.email,
                password: newUser.password,
                name: newUser.ownerName,
                phone: newUser.phone,
                type: 'business',
                restaurantName: newUser.restaurantName,
                restaurantAddress: newUser.address,
                restaurantPhone: newUser.phone,
                restaurantType: newUser.restaurantType,
                cuisines: newUser.cuisines
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || 'Не удалось зарегистрироваться');
        }

        showAlert('✅ Регистрация успешна! Теперь вы можете войти в систему.', 'success');
        document.getElementById('businessRegisterForm').reset();
        setTimeout(() => showSection('login'), 2000);
        // renderRestaurants(); // Removed - function doesn't exist
    } catch (error) {
        console.error('Ошибка регистрации:', error);
        showAlert('Ошибка регистрации: ' + error.message, 'error');
    }
}

async function handleUserRegister(event) {
    event.preventDefault();
    
    const password = document.getElementById('userRegPassword').value;
    const confirmPassword = document.getElementById('userRegConfirmPassword').value;
    
    if (password !== confirmPassword) {
        showAlert('Пароли не совпадают!', 'error');
        return;
    }
    
    const email = document.getElementById('userRegEmail').value;
    const name = document.getElementById('userRegName').value;
    
    try {
        const response = await fetch('/api/auth.php?action=register', {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify({
                email: email,
                password: password,
                name: name,
                phone: '',
                type: 'regular'
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || 'Не удалось зарегистрироваться');
        }

        showAlert('✅ Регистрация успешна! Теперь вы можете войти в систему.', 'success');
        document.getElementById('userRegisterForm').reset();
        setTimeout(() => showSection('login'), 2000);
    } catch (error) {
        console.error('Ошибка регистрации:', error);
        showAlert('Ошибка регистрации: ' + error.message, 'error');
    }
}

async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch('/api/auth.php?action=login', {
            method: 'POST',
            credentials: 'include', // important: allow cookies (session) to be set by server
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        // Safely parse JSON; if server returned empty or invalid JSON, show body text
        let data = {};
        const text = await response.text();
        try {
            data = text ? JSON.parse(text) : {};
        } catch (e) {
            console.error('Invalid JSON from login:', text);
            throw new Error('Сервер вернул некорректный ответ при авторизации');
        }

        if (!response.ok || !data.success) {
            // If server provided details, include them for debugging
            const errMsg = data.error || 'Неверный email или пароль';
            const details = data.details ? `: ${data.details}` : '';
            throw new Error(errMsg + details);
        }

        currentUser = data.user;
        // Сохраняем токен (если backend вернул его) для запросов с Bearer-схемой
        if (data.access_token) {
            localStorage.setItem('restor1_auth_token', String(data.access_token));
        }
        // Преобразование restaurant_id в restaurantId для совместимости
        if (currentUser.restaurant_id) {
            currentUser.restaurantId = currentUser.restaurant_id;
        }
        localStorage.setItem('restor1_currentUser', JSON.stringify(currentUser));
        
        if (currentUser.type === 'business') {
            showBusinessState();
            showSection('dashboard');
            updateDashboardInfo();
            setupGptImportLinks();
        } else {
            showUserState();
            showSection('home');
        }
        
        document.getElementById('loginForm').reset();
        showAlert('✅ Вход выполнен успешно!', 'success');
    } catch (error) {
        console.error('Ошибка входа:', error);
        showAlert('❌ ' + error.message, 'error');
    }
}

async function logout() {
    if (!confirm('Вы уверены, что хотите выйти?')) return;

    try {
        await fetch('/api/auth.php?action=logout', {
            method: 'POST',
            credentials: 'include',
            headers: { 'Accept': 'application/json' }
        });
    } catch (e) {
        // даже если сервер недоступен — чистим локальное состояние
        console.warn('Logout request failed:', e);
    }

    currentUser = null;
    localStorage.removeItem('restor1_currentUser');
    localStorage.removeItem('restor1_auth_token');
    localStorage.removeItem('auth_token');
    showLoggedOutState();
    showSection('home');
    showAlert('Вы успешно вышли из системы', 'success');
}

// ========== EDIT RESTAURANT ==========
async function handleEditRestaurant(event) {
    event.preventDefault();
    
    if (!currentUser || !currentUser.restaurantId) {
        showAlert('Ошибка: ресторан не определён', 'error');
        return;
    }
    
    const selectedCuisines = Array.from(document.querySelectorAll('#editCuisinesCheckboxes input:checked'))
        .map(cb => cb.value);
    
    if (selectedCuisines.length === 0) {
        showAlert('Выберите хотя бы одну кухню!', 'error');
        return;
    }
    
    const restaurantData = {
        update: true,
        restaurant_id: currentUser.restaurantId,
        name: document.getElementById('editRestaurantName').value,
        type: document.getElementById('editRestaurantType').value,
        cuisines: selectedCuisines.join(', '),
        address: document.getElementById('editAddress').value,
        phone: document.getElementById('editPhone').value
    };
            const data = await response.json();
            // API возвращает { success: true, cuisines: [...] } — поддерживаем оба варианта
            const cuisines = Array.isArray(data) ? data : (Array.isArray(data.cuisines) ? data.cuisines : []);
    try {
        const headers = { 'Content-Type': 'application/json', 'Accept': 'application/json' };
        const token = localStorage.getItem('restor1_auth_token') || localStorage.getItem('auth_token') || null;
        if (token) headers['Authorization'] = `Bearer ${token}`;

        const response = await fetch('/api/business_profile.php', {
            method: 'POST',
            credentials: 'include',
            headers,
            body: JSON.stringify(restaurantData)
        });

        const data = await response.json();
        console.log('API Response:', data);
        
        if (data.success) {
            // Обновляем данные ресторана в currentUser
            if (data.restaurant) {
                console.log('Обновляем данные ресторана:', data.restaurant);
                currentUser.restaurant = data.restaurant;
                localStorage.setItem('restor1_currentUser', JSON.stringify(currentUser));
            }
            
            showAlert('✅ Информация обновлена успешно!', 'success');
            
            // Перезагружаем информацию о ресторане
            updateDashboardInfo();
        } else {
            showAlert('❌ Ошибка: ' + (data.error || 'Не удалось обновить информацию'), 'error');
        }
    } catch (error) {
        console.error('Ошибка обновления ресторана:', error);
        showAlert('❌ Ошибка при сохранении изменений', 'error');
    }
}

// ========== NAVIGATION ==========
function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    const targetSection = document.getElementById(sectionId);
    if (!targetSection) {
        console.error(`Секция ${sectionId} не найдена`);
        return;
    }
    
    targetSection.classList.add('active');
    
    // Сохраняем текущую секцию в URL hash
    window.location.hash = sectionId;
    
    // Загружаем контент для каждой секции
    if (sectionId === 'dashboard') {
        if (!currentUser || currentUser.type !== 'business') {
            showSection('login');
            showAlert('Пожалуйста, войдите как владелец заведения', 'error');
            return;
        }
        updateDashboardInfo();
    }
    
    // Загружаем кухни для выбора в главной секции ERB
    if (sectionId === 'erb') {
        loadCuisinesForERB();
    }
    
    // Загружаем кухни для выбора (альтернативная секция)
    if (sectionId === 'erb-cuisines') {
        if (typeof loadCuisines === 'function') {
            loadCuisines();
        }
    }
    
    // Загружаем все рестораны
    if (sectionId === 'restaurants') {
        renderRestaurants();
    }
    
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function showCabinetSection(sectionId) {
    document.querySelectorAll('.cabinet-section').forEach(section => {
        section.classList.remove('active');
    });
    document.querySelectorAll('.cabinet-nav-item').forEach(item => {
        item.classList.remove('active');
    });
    
    document.getElementById(sectionId).classList.add('active');
    event.target.classList.add('active');
    
    if (sectionId === 'reviews') {
        renderRestaurantReviews();
    }
}

// ========== ERB DISPLAY ==========

// Загрузка кухонь для главной страницы ERB (#erb)
async function loadCuisinesForERB() {
    const container = document.getElementById('cuisinesGridMain');
    const loadingIndicator = document.getElementById('erbCuisinesLoading');
    
    if (!container) {
        console.error('❌ Элемент cuisinesGridMain не найден');
        return;
    }
    
    // Загружаем опции фильтра кухни
    await loadCuisineFilterOptions();
    
    if (loadingIndicator) loadingIndicator.style.display = 'block';
    container.innerHTML = '';
    
    try {
        const response = await fetch('../api/erb_load_cuisines.php');
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const data = await response.json();
        const cuisines = Array.isArray(data.cuisines) ? data.cuisines : [];
        
        if (cuisines.length === 0) {
            container.innerHTML = '<p style="text-align: center; padding: 3rem; color: var(--text-gray);">Кухни не найдены. Добавьте блюда в базу данных.</p>';
            if (loadingIndicator) loadingIndicator.style.display = 'none';
            return;
        }
        
        // Маппинг категорий на иконки (как в beta.html)
        const cuisineIconMap = {
            // Основные кухни
            'Казахская кухня': { code: 'KZ', flag: '🇰🇿' },
            'Кавказская кухня': { code: 'GE', flag: '🇬🇪' },
            'Восточный кухня': { code: 'EA', flag: '🌏' },
            'Японская кухня': { code: 'JP', flag: '🇯🇵' },
            'гавайская кухня': { code: 'HW', flag: '🏝️' },
            'азиатская + европейская кухня': { code: 'MX', flag: '🌍' },
            
            // Дополнительные кухни
            'Узбекская кухня': { code: 'UZ', flag: '🇺🇿' },
            'Турецкая кухня': { code: 'TR', flag: '🇹🇷' },
            'Грузинская кухня': { code: 'GE', flag: '🇬🇪' },
            'Итальянская кухня': { code: 'IT', flag: '🇮🇹' },
            'Китайская кухня': { code: 'CN', flag: '🇨🇳' },
            'Корейская кухня': { code: 'KR', flag: '🇰🇷' },
            'Французская кухня': { code: 'FR', flag: '🇫🇷' },
            'Мексиканская кухня': { code: 'MX', flag: '🇲🇽' },
            'Индийская кухня': { code: 'IN', flag: '🇮🇳' },
            'Тайская кухня': { code: 'TH', flag: '🇹🇭' },
            'Русская кухня': { code: 'RU', flag: '🇷🇺' },
            'Американская кухня': { code: 'US', flag: '🇺🇸' },
            'Европейская кухня': { code: 'EU', flag: '🇪🇺' },
            'Азиатская кухня': { code: 'AS', flag: '🌏' },
            'Восточная кухня': { code: 'EA', flag: '🍅' }
        };
        
        // Рендерим карточки кухонь (как в beta.html)
        cuisines.forEach(cuisineName => {
            const card = document.createElement('div');
            card.className = 'erb-cuisine-card';
            
            // Получаем иконку или используем дефолтную
            const cuisineInfo = cuisineIconMap[cuisineName] || { code: '??', flag: '🍽️' };
            const displayIcon = `${cuisineInfo.flag} ${cuisineInfo.code}`;
            
            card.innerHTML = `
                <div class="cuisine-icon-large">${displayIcon}</div>
                <div class="cuisine-name-large">${cuisineName}</div>
            `;
            
            card.addEventListener('click', () => {
                showDishesFromCuisine(cuisineName);
            });
            
            container.appendChild(card);
        });
        
    } catch (error) {
        console.error('Ошибка загрузки кухонь:', error);
        container.innerHTML = '<p style="text-align: center; padding: 3rem; color: red;">❌ Ошибка загрузки кухонь. Проверьте подключение к API.</p>';
    } finally {
        if (loadingIndicator) loadingIndicator.style.display = 'none';
    }
}

// Загрузка опций фильтра кухни из БД
async function loadCuisineFilterOptions() {
    const filterCuisine = document.getElementById('filterCuisine');
    if (!filterCuisine) return;
    
    try {
        const response = await fetch('../api/erb_load_cuisines.php');
        const data = await response.json();
        const cuisines = Array.isArray(data.cuisines) ? data.cuisines : [];
        
        // Очищаем существующие опции (кроме "Все кухни")
        filterCuisine.innerHTML = '<option value="">Все кухни</option>';
        
        // Добавляем опции из БД
        cuisines.forEach(cuisine => {
            const option = document.createElement('option');
            option.value = cuisine;
            option.textContent = cuisine;
            filterCuisine.appendChild(option);
        });
    } catch (error) {
        console.error('Ошибка загрузки опций фильтра:', error);
    }
}

// Применение фильтров для ERB
async function applyERBFilters() {
    const searchName = document.getElementById('searchName')?.value.trim() || '';
    const filterCuisine = document.getElementById('filterCuisine')?.value || '';
    
    const container = document.getElementById('cuisinesGridMain');
    const loadingIndicator = document.getElementById('erbCuisinesLoading');
    
    if (!container) return;
    
    if (loadingIndicator) loadingIndicator.style.display = 'block';
    container.innerHTML = '';
    
    try {
        const response = await fetch('../api/erb_load_cuisines.php');
        const data = await response.json();
        let cuisines = Array.isArray(data.cuisines) ? data.cuisines : [];
        
        // Фильтрация по выбранной кухне
        if (filterCuisine) {
            cuisines = cuisines.filter(c => c.includes(filterCuisine) || filterCuisine.includes(c.replace(' кухня', '')));
        }
        
        // Если есть поиск по названию, ищем блюда и показываем только те кухни, где есть совпадения
        if (searchName) {
            const dishesResponse = await fetch(`../api/erb_load_dishes.php?search=${encodeURIComponent(searchName)}`);
            const dishesData = await dishesResponse.json();
            const dishes = Array.isArray(dishesData.dishes) ? dishesData.dishes : [];
            
            // Получаем уникальные кухни из найденных блюд
            const dishCuisines = [...new Set(dishes.map(d => d.category).filter(Boolean))];
            cuisines = cuisines.filter(c => dishCuisines.includes(c));
            
            // Если найдены блюда, показываем их напрямую
            if (dishes.length > 0) {
                showFilteredDishes(dishes, searchName);
                if (loadingIndicator) loadingIndicator.style.display = 'none';
                return;
            }
        }
        
        if (cuisines.length === 0) {
            container.innerHTML = '<p style="text-align: center; padding: 3rem; color: var(--text-gray);">По вашему запросу ничего не найдено</p>';
            if (loadingIndicator) loadingIndicator.style.display = 'none';
            return;
        }
        
        // Рендерим отфильтрованные кухни
        const cuisineIconMap = {
            'Казахская кухня': { code: 'KZ', flag: '🇰🇿' },
            'Кавказская кухня': { code: 'GE', flag: '🇬🇪' },
            'Восточный кухня': { code: 'EA', flag: '🌏' },
            'Японская кухня': { code: 'JP', flag: '🇯🇵' },
            'гавайская кухня': { code: 'HW', flag: '🏝️' },
            'азиатская + европейская кухня': { code: 'MX', flag: '🌍' },
        };
        
        cuisines.forEach(cuisineName => {
            const card = document.createElement('div');
            card.className = 'erb-cuisine-card';
            const cuisineInfo = cuisineIconMap[cuisineName] || { code: '??', flag: '🍽️' };
            const displayIcon = `${cuisineInfo.flag} ${cuisineInfo.code}`;
            
            card.innerHTML = `
                <div class="cuisine-icon-large">${displayIcon}</div>
                <div class="cuisine-name-large">${cuisineName}</div>
            `;
            
            card.addEventListener('click', () => {
                showDishesFromCuisine(cuisineName);
            });
            
            container.appendChild(card);
        });
        
    } catch (error) {
        console.error('Ошибка применения фильтров:', error);
        container.innerHTML = '<p style="text-align: center; padding: 3rem; color: red;">❌ Ошибка применения фильтров</p>';
    } finally {
        if (loadingIndicator) loadingIndicator.style.display = 'none';
    }
}

// Показать отфильтрованные блюда
function showFilteredDishes(dishes, searchQuery) {
    showSection('erb-cuisine-dishes');
    const titleEl = document.getElementById('cuisineTitle');
    if (titleEl) titleEl.textContent = `Результаты поиска: "${searchQuery}"`;
    
    const dishesGrid = document.getElementById('dishesGrid');
    if (!dishesGrid) return;
    
    dishesGrid.innerHTML = dishes.map(dish => {
        const img = dish.image_url || API_CONFIG.placeholders.dish;
        const safeDish = JSON.stringify(dish).replace(/</g,'&lt;');
        return `
            <div class="dish-card" onclick='window.showPrices(${safeDish})'>
                <div class="dish-photo">
                    <img src="${img}" alt="${dish.name || ''}" loading="lazy">
                </div>
                <div class="dish-details">
                    <div class="dish-name">${dish.name || '—'}</div>
                    <div class="dish-category">${dish.category || ''}</div>
                </div>
            </div>
        `;
    }).join('');
}

// Показать блюда выбранной кухни
async function showDishesFromCuisine(cuisineName) {
    showSection('erb-cuisine-dishes');
    const titleEl = document.getElementById('cuisineTitle');
    if (titleEl) titleEl.textContent = cuisineName;
    
    // Вызываем встроенную функцию showDishes из HTML
    if (typeof window.showDishes === 'function') {
        window.showDishes(cuisineName);
    }
}

// Загрузка ВСЕХ блюд для главной страницы ERB (#erb)
async function loadAllDishes(page = 1, searchQuery = '') {
    const container = document.getElementById('erb-dishes-cards-grid');
    const loadingIndicator = document.getElementById('erbLoadingIndicator');
    const pagination = document.getElementById('erb-pagination');
    const pageInfo = document.getElementById('erb-page-info');
    
    if (!container) {
        console.error('❌ Элемент erb-dishes-cards-grid не найден');
        return;
    }
    
    // Показываем загрузку
    if (loadingIndicator) loadingIndicator.style.display = 'block';
    container.innerHTML = '';
    
    try {
        const params = new URLSearchParams({ page, per_page: 50 });
        if (searchQuery) params.append('search', searchQuery);
        
        const response = await fetch(`../api/dishes.php?${params}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const data = await response.json();
        const dishes = Array.isArray(data.data) ? data.data : (Array.isArray(data) ? data : []);
        
        if (dishes.length === 0) {
            container.innerHTML = '<p style="text-align: center; padding: 3rem; color: var(--text-gray); font-size: 1.2rem;">Блюда не найдены</p>';
            if (loadingIndicator) loadingIndicator.style.display = 'none';
            if (pagination) pagination.style.display = 'none';
            return;
        }
        
        // Рендерим карточки блюд
        dishes.forEach(dish => {
            const card = document.createElement('div');
            card.className = 'dish-card';
            const imgUrl = dish.image_url || API_CONFIG.placeholders.dish;
            
            card.innerHTML = `
                <div class="dish-photo">
                    <img src="${imgUrl}" alt="${dish.name || 'Блюдо'}" loading="lazy" onerror="this.src='${API_CONFIG.placeholders.dish}'">
                </div>
                <div class="dish-details">
                    <div class="dish-name">${dish.name || '—'}</div>
                    <div class="dish-category">${dish.category || 'Категория не указана'}</div>
                    ${dish.price ? `<div class="dish-price">${Number(dish.price).toLocaleString('ru-RU')} ₸</div>` : ''}
                </div>
            `;
            
            // При клике показываем рестораны с ценами
            card.style.cursor = 'pointer';
            card.addEventListener('click', () => {
                if (typeof showDishRestaurants === 'function') {
                    showDishRestaurants(dish);
                }
            });
            
            container.appendChild(card);
        });
        
        // Обрабатываем пагинацию
        if (data.pagination && pagination && pageInfo) {
            const { page: currentPage, total, total_pages } = data.pagination;
            pageInfo.textContent = `Страница ${currentPage} из ${total_pages} (Всего блюд: ${total})`;
            pagination.style.display = 'flex';
            setupPagination(currentPage, total_pages, searchQuery);
        } else if (pagination) {
            pagination.style.display = 'none';
        }
        
    } catch (error) {
        console.error('Ошибка загрузки блюд:', error);
        container.innerHTML = '<p style="text-align: center; padding: 3rem; color: red; font-size: 1.2rem;">❌ Ошибка загрузки блюд. Проверьте подключение к API.</p>';
    } finally {
        if (loadingIndicator) loadingIndicator.style.display = 'none';
    }
}

// Настройка кнопок пагинации
function setupPagination(currentPage, totalPages, searchQuery) {
    const firstBtn = document.getElementById('erb-first-page');
    const prevBtn = document.getElementById('erb-prev-page');
    const nextBtn = document.getElementById('erb-next-page');
    const lastBtn = document.getElementById('erb-last-page');
    
    if (firstBtn) {
        firstBtn.disabled = currentPage === 1;
        firstBtn.onclick = () => loadAllDishes(1, searchQuery);
    }
    if (prevBtn) {
        prevBtn.disabled = currentPage === 1;
        prevBtn.onclick = () => loadAllDishes(currentPage - 1, searchQuery);
    }
    if (nextBtn) {
        nextBtn.disabled = currentPage === totalPages;
        nextBtn.onclick = () => loadAllDishes(currentPage + 1, searchQuery);
    }
    if (lastBtn) {
        lastBtn.disabled = currentPage === totalPages;
        lastBtn.onclick = () => loadAllDishes(totalPages, searchQuery);
    }
}

// Показать рестораны с ценами для выбранного блюда
async function showDishRestaurants(dish) {
    if (typeof showSection === 'function') showSection('erb-prices');
    const container = document.getElementById('erb-prices-grid');
    if (!container) return;
    
    container.innerHTML = '<p style="text-align: center; padding: 2rem;">Загрузка цен...</p>';
    
    try {
        const response = await fetch(`../api/dish_restaurants.php?dish_id=${dish.id}`);
        if (!response.ok) throw new Error('Ошибка загрузки');
        
        const data = await response.json();
        const restaurants = Array.isArray(data) ? data : (data.restaurants || []);
        
        const imgUrl = dish.image_url || API_CONFIG.placeholders.dish;
        let html = `
            <div class="dish-header">
                <div class="dish-header-image">
                    <img src="${imgUrl}" alt="${dish.name}">
                </div>
                <div class="dish-header-info">
                    <h2>${dish.name}</h2>
                    <div class="dish-category">${dish.category || ''}</div>
                </div>
            </div>
            <h3 style="margin: 2rem 0 1.5rem; font-size: 1.5rem;">Цены в заведениях:</h3>
            <div class="restaurant-prices">
        `;
        
        if (restaurants.length === 0) {
            html += '<p style="color: var(--text-gray); padding: 2rem; text-align: center;">Это блюдо пока не добавлено ни в одно заведение</p>';
        } else {
            restaurants.forEach(r => {
                const hasCoords = r.latitude && r.longitude;
                const mapLink = hasCoords ? `../index.php?lat=${r.latitude}&lng=${r.longitude}&zoom=16&restaurant_id=${r.id}` : '#';
                html += `
                    <div class="restaurant-item" ${hasCoords ? `onclick="window.location.href='${mapLink}'" style="cursor: pointer;"` : ''} title="${hasCoords ? 'Показать на карте' : 'Координаты не указаны'}">
                        <div>
                            <div class="restaurant-name">${r.name || '—'} ${hasCoords ? '📍' : ''}</div>
                            <div class="restaurant-address">${r.address || ''}</div>
                        </div>
                        <div class="restaurant-price">${r.price ? Number(r.price).toLocaleString('ru-RU') + ' ₸' : '—'}</div>
                    </div>
                `;
            });
        }
        
        html += '</div>';
        container.innerHTML = html;
        
    } catch (error) {
        console.error('Ошибка загрузки ресторанов:', error);
        container.innerHTML = '<p style="text-align: center; padding: 2rem; color: red;">❌ Ошибка загрузки</p>';
    }
}

async function renderCuisines() {
    const cuisineGrid = document.getElementById('cuisinesGrid');
    const dishesSection = document.getElementById('dishesSection');
    
    // Проверяем существование элементов перед использованием (защита от null)
    if (!cuisineGrid) {
        console.error('❌ Элемент cuisinesGrid не найден в DOM');
        return;
    }
    
    // Clear previous state (только если элементы существуют)
    if (dishesSection) {
        dishesSection.style.display = 'none';
    }
    cuisineGrid.style.display = 'grid';

    cuisineGrid.innerHTML = '<p style="text-align: center; padding: 2rem;">Загрузка кухонь...</p>';
    
    // Иконки для кухонь в стиле Yandex-Eda
    const cuisineIcons = {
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
    };
    
    try {
        const response = await fetch('../api/get_cuisines.php');
        const data = await readJsonSafe(response);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        if (!data) {
            throw new Error('Некорректный ответ от сервера');
        }
        cuisineGrid.innerHTML = '';

        // Normalize API response: accept array or { success, cuisines }
        let cuisines = [];
        if (Array.isArray(data)) {
            cuisines = data;
        } else if (data && Array.isArray(data.cuisines)) {
            cuisines = data.cuisines;
        } else if (data && data.success && Array.isArray(data.cuisines)) {
            cuisines = data.cuisines;
        }

        if (!cuisines || cuisines.length === 0) {
            cuisineGrid.innerHTML = '<p style="text-align: center; padding: 2rem; color: var(--text-gray);">Пока нет доступных кухонь</p>';
            return;
        }

        cuisines.forEach(cuisineItem => {
            // cuisineItem may be a string or object { name: '...' }
            const cuisineName = (typeof cuisineItem === 'string') ? cuisineItem : (cuisineItem.name || 'Неизвестно');
            const card = document.createElement('div');
            card.className = 'cuisine-card';
            const icon = cuisineIcons[cuisineName] || '🍽️';
            card.innerHTML = `
                <div style="font-size: 3rem; margin-bottom: 0.5rem;">${icon}</div>
                <div style="font-size: 1.2rem; font-weight: 600;">${cuisineName}</div>
            `;
            card.onclick = () => showDishes(cuisineName);
            cuisineGrid.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading cuisines:', error);
        cuisineGrid.innerHTML = '<p style="text-align: center; padding: 2rem; color: red;">Ошибка загрузки кухонь</p>';
    }
}

async function showDishes(cuisine) {
    window.currentCuisine = cuisine; // Save current cuisine for breadcrumbs
    const dishesSection = document.getElementById('dishesSection');
    const dishesGrid = document.getElementById('dishesGrid');
    const cuisineTitle = document.getElementById('selectedCuisineTitle');
    
    // Hide cuisines, show dishes
    document.getElementById('cuisinesGrid').style.display = 'none';
    dishesSection.style.display = 'block';

    cuisineTitle.textContent = cuisine;
    dishesGrid.innerHTML = '<p style="text-align: center; padding: 2rem;">Загрузка блюд...</p>';
    
    try {
        const response = await fetch(`../api/dishes_by_cuisine.php?cuisine=${encodeURIComponent(cuisine)}`);
        const dishes = await readJsonSafe(response);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        if (!Array.isArray(dishes)) {
            throw new Error('Некорректный ответ от сервера');
        }
        dishesGrid.innerHTML = '';
        
        if (dishes.length === 0) {
            dishesGrid.innerHTML = '<p style="text-align: center; padding: 2rem; color: var(--text-gray);">Нет блюд для этой кухни</p>';
            return;
        }
        
        const grid = document.createElement('div');
        grid.className = 'dishes-grid';
        
        for (const dish of dishes) {
            const card = document.createElement('div');
            card.className = 'dish-card';
            card.style.cursor = 'pointer';
            card.onclick = () => showDishRestaurants(dish.id, dish.name);
            
            card.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                    <h3 style="margin: 0; flex: 1;">${dish.name}</h3>
                    ${dish.price > 0 ? `<div style="background: var(--green-light); color: var(--green-primary); padding: 0.5rem 1rem; border-radius: 8px; font-weight: 600; white-space: nowrap; margin-left: 1rem;">от ${dish.price} ₸</div>` : ''}
                </div>
                <p style="color: var(--text-gray); margin-bottom: 1rem; line-height: 1.6;">${dish.description || ''}</p>
                <div style="display: flex; align-items: center; gap: 0.5rem; color: var(--green-primary); font-weight: 500;">
                    <span>🏪</span>
                    <span data-lang="view_restaurants">Посмотреть заведения</span>
                    <span style="margin-left: auto;">→</span>
                </div>
            `;
            grid.appendChild(card);
        }
        
        dishesGrid.appendChild(grid);
        
        dishesSection.scrollIntoView({ behavior: 'smooth' });
    } catch (error) {
        console.error('Error loading dishes:', error);
        dishesGrid.innerHTML = '<p style="text-align: center; padding: 2rem; color: red;">Ошибка загрузки блюд</p>';
    }
}

async function showDishRestaurants(dishId, dishName) {
    const dishesGrid = document.getElementById('dishesGrid');
    const cuisineTitle = document.getElementById('selectedCuisineTitle');
    
    dishesGrid.innerHTML = '<p style="text-align: center; padding: 2rem;">Загрузка заведений...</p>';
    
    try {
        const response = await fetch(`../api/dish_restaurants.php?dish_id=${dishId}`);
        const restaurants = await response.json();
        
        // Update title with breadcrumb navigation
        cuisineTitle.innerHTML = `<span onclick="showDishes('${window.currentCuisine}')" style="cursor: pointer; color: var(--text-gray); text-decoration: underline;">${window.currentCuisine}</span> → ${dishName}`;
        
        dishesGrid.innerHTML = '';
        
        if (restaurants.length === 0) {
            dishesGrid.innerHTML = '<p style="text-align: center; padding: 2rem; color: var(--text-gray);">Это блюдо пока не добавлено в меню заведений</p>';
            return;
        }
        
        const grid = document.createElement('div');
        grid.className = 'dishes-grid';
        
        restaurants.forEach(restaurant => {
            const card = document.createElement('div');
            card.className = 'restaurant-card';
            card.style.cursor = 'pointer';
            card.onclick = () => showRestaurantDetailById(restaurant.id);
            
            card.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                    <div style="flex: 1;">
                        <h3 style="margin: 0 0 0.5rem 0; font-size: 1.3rem;">🏪 ${restaurant.name}</h3>
                        <div style="display: inline-block; background: var(--primary-soft); color: var(--primary); padding: 0.3rem 0.8rem; border-radius: 6px; font-size: 0.85rem; font-weight: 500;">
                            ${restaurant.type || 'Ресторан'}
                        </div>
                    </div>
                    <div style="background: var(--green-light); color: var(--green-primary); padding: 0.5rem 1rem; border-radius: 8px; font-weight: 700; font-size: 1.3rem; white-space: nowrap;">
                        ${restaurant.price} ₸
                    </div>
                </div>
                <p style="color: var(--text-gray); margin-bottom: 1.5rem;">${restaurant.address}</p>
                <div style="display: flex; align-items: center; gap: 0.5rem; color: var(--green-primary); font-weight: 500;">
                    <span>📋</span>
                    <span data-lang="view_menu">Посмотреть меню</span>
                    <span style="margin-left: auto;">→</span>
                </div>
            `;
            grid.appendChild(card);
        });
        
        dishesGrid.appendChild(grid);
        
    } catch (error) {
        console.error('Error loading dish restaurants:', error);
        dishesGrid.innerHTML = '<p style="text-align: center; padding: 2rem; color: red;">Ошибка загрузки заведений</p>';
    }
}

// ========== RESTAURANTS DISPLAY (ESTABLISHMENTS) ==========

function showRestaurantTypes() {
    document.getElementById('restaurantTypesSection').style.display = 'block';
    document.getElementById('restaurantsListSection').style.display = 'none';
    renderRestaurantTypes();
}

async function renderRestaurantTypes() {
    const grid = document.getElementById('restaurantTypesGrid');
    if (!grid) {
        // Silently return if the element is not on the page
        return;
    }
    grid.innerHTML = '<p style="text-align: center; padding: 2rem;">Загрузка типов заведений...</p>';

    const typeIcons = {
        'Ресторан': '🍷',
        'Кафе': '☕',
        'Кофейня': '🍩',
        'Бар': '🍸',
        'Фастфуд': '🍔',
        'Столовая': '🍲'
    };

    try {
        const response = await fetch('../api/restaurant_types.php');
        if (!response.ok) throw new Error('Failed to fetch restaurant types');
        const types = await response.json();
        grid.innerHTML = '';

        if (!types || types.length === 0) {
            grid.innerHTML = '<p style="text-align: center; padding: 2rem; color: var(--text-gray);">Нет доступных типов заведений</p>';
            return;
        }

        types.forEach(type => {
            const typeName = typeof type === 'string' ? type : type?.type;
            if (!typeName) return;
            const card = document.createElement('div');
            card.className = 'cuisine-card'; // Re-using same style
            const icon = typeIcons[typeName] || '🏪';
            card.innerHTML = `
                <div style="font-size: 3rem; margin-bottom: 0.5rem;">${icon}</div>
                <div style="font-size: 1.2rem; font-weight: 600;">${typeName}</div>
            `;
            card.onclick = () => showRestaurantsByType(typeName);
            grid.appendChild(card);
        });

    } catch (error) {
        console.error('Error loading restaurant types:', error);
        grid.innerHTML = '<p style="text-align: center; padding: 2rem; color: red;">Ошибка загрузки типов заведений</p>';
    }
}

async function showRestaurantsByType(type) {
    document.getElementById('restaurantTypesSection').style.display = 'none';
    const listSection = document.getElementById('restaurantsListSection');
    const listContainer = document.getElementById('restaurantsList');
    const title = document.getElementById('selectedRestaurantTypeTitle');

    title.textContent = type;
    listSection.style.display = 'block';
    listContainer.innerHTML = '<p style="text-align: center; padding: 2rem;">Загрузка заведений...</p>';

    try {
        const response = await fetch(`../api/restaurants_by_type.php?type=${encodeURIComponent(type)}`);
        if (!response.ok) throw new Error('Failed to fetch restaurants');
        const restaurants = await response.json();
        listContainer.innerHTML = '';

        if (!restaurants || restaurants.length === 0) {
            listContainer.innerHTML = '<p style="text-align: center; padding: 2rem; color: var(--text-gray);">Нет заведений этого типа</p>';
            return;
        }

        const grid = document.createElement('div');
        grid.className = 'dishes-grid'; // Re-using style

        restaurants.forEach(restaurant => {
            const card = document.createElement('div');
            card.className = 'restaurant-card';
            card.style.cursor = 'pointer';
            card.onclick = () => showRestaurantDetailById(restaurant.id);

            const cuisineText = restaurant.cuisines ? restaurant.cuisines.split(',').join(' · ') : 'Кухни не указаны';

            card.innerHTML = `
                <h3 style="margin: 0 0 0.5rem 0; font-size: 1.3rem;">🏪 ${restaurant.name}</h3>
                <p style="color: var(--text-gray); margin-bottom: 1rem;">${cuisineText}</p>
                <p style="color: var(--text-gray); margin-bottom: 1.5rem;">${restaurant.address}</p>
                <div style="display: flex; align-items: center; gap: 0.5rem; color: var(--green-primary); font-weight: 500;">
                    <span>📋</span>
                    <span data-lang="view_menu">Посмотреть меню</span>
                    <span style="margin-left: auto;">→</span>
                </div>
            `;
            grid.appendChild(card);
        });
        listContainer.appendChild(grid);
        listSection.scrollIntoView({ behavior: 'smooth' });

    } catch (error) {
        console.error(`Error loading restaurants for type ${type}:`, error);
        listContainer.innerHTML = '<p style="text-align: center; padding: 2rem; color: red;">Ошибка загрузки заведений</p>';
    }
}

async function showRestaurantMenu(restaurantId, containerElement) {
    containerElement.innerHTML = '<p style="padding: 2rem; text-align: center;">Загрузка меню...</p>';
    try {
        const response = await fetch(`../api/restaurant_menu.php?restaurant_id=${restaurantId}`);
        if (!response.ok) throw new Error('Failed to fetch menu');
        const menuItems = await response.json();

        if (!menuItems || menuItems.length === 0) {
            containerElement.innerHTML = '<p style="padding: 2rem; text-align: center; color: var(--text-gray);">В этом заведении пока нет меню.</p>';
            return;
        }

        let html = '<h2 style="font-size: 2rem; margin-bottom: 1.5rem;">Меню</h2><div class="restaurant-menu-grid">';
        menuItems.forEach(item => {
            html += `
                <div class="menu-item-card">
                    <div class="menu-item-info">
                        <h4>${item.name}</h4>
                        <p>${item.description || ''}</p>
                    </div>
                    <div class="menu-item-price">${item.price} ₸</div>
                </div>
            `;
        });
        html += '</div>';
        containerElement.innerHTML = html;

    } catch (error) {
        console.error(`Error loading menu for restaurant ${restaurantId}:`, error);
        containerElement.innerHTML = '<p style="padding: 2rem; text-align: center; color: red;">Ошибка загрузки меню.</p>';
    }
}

// ========== RESTAURANT DETAIL ==========
async function showRestaurantDetailById(id) {
    const detailSection = document.getElementById('restaurant-detail');
    const content = document.getElementById('restaurantDetailContent');
    content.innerHTML = '<p style="text-align: center; padding: 2rem;">Загрузка информации о заведении...</p>';
    showSection('restaurant-detail');

    try {
        const response = await fetch(`../api/restaurants.php?id=${id}`);
        const restaurant = await response.json();

        if (!restaurant || restaurant.error) {
            throw new Error(restaurant.error || 'Заведение не найдено');
        }

        const cuisineText = restaurant.cuisines ? restaurant.cuisines.split(',').join(' · ') : 'Нет данных';
        const reviewButtonHtml = currentUser && currentUser.type === 'regular' 
            ? `<button class="btn btn-primary" onclick="promptReview(${id})">
                   ⭐ <span data-lang="leave_review">Оставить отзыв</span>
               </button>`
            : '';

        content.innerHTML = `
            <div class="restaurant-detail-header">
                <h1>${restaurant.name}</h1>
                <div class="restaurant-meta">
                    <span>${restaurant.type}</span> | <span>${cuisineText}</span>
                </div>
                <p>${restaurant.address}</p>
                <p><strong>${restaurant.phone}</strong></p>
                ${reviewButtonHtml}
            </div>
            
            <div id="restaurantMenuContainer" style="margin-top: 2rem;">
            </div>

            <div id="restaurantReviewsContainer" style="margin-top: 2rem;">
                <h2 style="font-size: 2rem; margin-bottom: 1.5rem;">Отзывы</h2>
                <div id="reviewsList"></div>
            </div>
        `;

        // Load menu (reviews functionality can be added later)
        showRestaurantMenu(id, document.getElementById('restaurantMenuContainer'));
        // TODO: Add reviews functionality
        // renderReviewsForRestaurant(id, document.getElementById('reviewsList'));

    } catch (error) {
        console.error('Error loading restaurant detail:', error);
        content.innerHTML = `<p style="text-align: center; padding: 2rem; color: red;">${error.message}</p>`;
    }
}

function promptReview(restaurantId) {
    if (!currentUser || currentUser.type !== 'user') {
        showAlert('Для оставления отзывов необходимо войти как пользователь', 'error');
        showSection('login');
        return;
    }
    
    currentRestaurantForReview = restaurantId;
    document.getElementById('reviewModal').classList.remove('hidden');
    document.getElementById('reviewForm').reset();
    document.getElementById('reviewRating').value = '';
    
    // Reset stars
    document.querySelectorAll('.star-rating').forEach(star => {
        star.textContent = '☆';
        star.style.color = '#fbbf24';
    });
}

function hideReviewModal() {
    document.getElementById('reviewModal').classList.add('hidden');
    currentRestaurantForReview = null;
}

function setRating(rating) {
    document.getElementById('reviewRating').value = rating;
    document.querySelectorAll('.star-rating').forEach((star, index) => {
        if (index < rating) {
            star.textContent = '★';
            star.style.color = '#fbbf24';
        } else {
            star.textContent = '☆';
            star.style.color = '#fbbf24';
        }
    });
}

function handleReview(event) {
    event.preventDefault();
    
    const rating = parseInt(document.getElementById('reviewRating').value);
    const text = document.getElementById('reviewText').value;
    
    if (!rating) {
        showAlert('Пожалуйста, поставьте оценку', 'error');
        return;
    }
    
    const newReview = {
        restaurantEmail: currentRestaurantForReview,
        userEmail: currentUser.email,
        rating: rating,
        text: text,
        date: new Date().toISOString()
    };
    
    reviews.push(newReview);
    localStorage.setItem('restor1_reviews', JSON.stringify(reviews));
    
    hideReviewModal();
    showAlert('✅ Отзыв опубликован!', 'success');
    
    // Refresh restaurant detail
    showRestaurantDetail(currentRestaurantForReview);
}

function getAverageRating(restaurantEmail) {
    const restaurantReviews = reviews.filter(r => r.restaurantEmail === restaurantEmail);
    if (restaurantReviews.length === 0) return 0;
    const sum = restaurantReviews.reduce((acc, r) => acc + r.rating, 0);
    return sum / restaurantReviews.length;
}

function getReviewsCount(restaurantEmail) {
    return reviews.filter(r => r.restaurantEmail === restaurantEmail).length;
}

function getStarsDisplay(rating) {
    const fullStars = Math.floor(rating);
    const halfStar = rating % 1 >= 0.5 ? 1 : 0;
    const emptyStars = 5 - fullStars - halfStar;
    
    return '★'.repeat(fullStars) + (halfStar ? '½' : '') + '☆'.repeat(emptyStars);
}

function renderRestaurantReviews() {
    const container = document.getElementById('restaurantReviews');
    const restaurantReviews = reviews.filter(r => r.restaurantEmail === currentUser.email);
    
    if (restaurantReviews.length === 0) {
        container.innerHTML = '<p style="color: var(--text-gray);">Пока нет отзывов о вашем заведении</p>';
        return;
    }
    
    container.innerHTML = restaurantReviews.map(review => {
        const reviewer = regularUsers.find(u => u.email === review.userEmail);
        return `
            <div class="review-card">
                <div class="review-header">
                    <div>
                        <div class="review-author">${reviewer ? reviewer.name : 'Аноним'}</div>
                        <div class="stars">${getStarsDisplay(review.rating)}</div>
                    </div>
                    <div class="review-date">${new Date(review.date).toLocaleDateString()}</div>
                </div>
                <div class="review-text">${review.text}</div>
            </div>
        `;
    }).join('');
}

// ========== DASHBOARD ==========
function updateDashboardInfo() {
    if (!currentUser || currentUser.type !== 'business') return;
    
    // Получить данные ресторана из currentUser.restaurant или создать заглушку
    const restaurant = currentUser.restaurant || {};
    
    // Update stats
    const dishesCount = currentUser.menu ? currentUser.menu.length : 0;
    const reviewsCount = getReviewsCount(currentUser.email);
    const avgRating = getAverageRating(currentUser.email);
    
    document.getElementById('statsInfo').textContent = `${translations[currentLanguage].dishes_in_menu}${dishesCount}`;
    document.getElementById('reviewsInfo').textContent = `${translations[currentLanguage].total_reviews}${reviewsCount} | ⭐ ${avgRating.toFixed(1)}`;
    
    // Update restaurant info
    const restaurantInfoCard = document.getElementById('restaurantInfoCard');
    restaurantInfoCard.innerHTML = `
        <h2>🏪 ${restaurant.name || 'Не указано'}</h2>
        <div class="info-row">
            <span class="info-label">Владелец:</span>
            <span class="info-value">${restaurant.owner_name || currentUser.name || 'Не указан'}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Тип заведения:</span>
            <span class="info-value">${restaurant.type ? getRestaurantTypeText(restaurant.type) : 'Не указан'}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Кухни:</span>
            <span class="info-value">${restaurant.cuisines ? (Array.isArray(restaurant.cuisines) ? restaurant.cuisines.join(', ') : restaurant.cuisines) : 'Не указаны'}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Адрес:</span>
            <span class="info-value">${restaurant.address || 'Не указан'}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Телефон:</span>
            <span class="info-value">${restaurant.phone || currentUser.phone || 'Не указан'}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Email:</span>
            <span class="info-value">${currentUser.email}</span>
        </div>
        <div class="info-row">
            <span class="info-label">БИН:</span>
            <span class="info-value">${restaurant.bin || 'Не указан'}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Рейтинг:</span>
            <span class="info-value">${getStarsDisplay(avgRating)} ${avgRating.toFixed(1)} (${reviewsCount})</span>
        </div>
    `;
    
    // Update edit form
    document.getElementById('editRestaurantName').value = restaurant.name || '';
    document.getElementById('editRestaurantType').value = restaurant.type || 'restaurant';
    document.getElementById('editAddress').value = restaurant.address || '';
    document.getElementById('editPhone').value = currentUser.phone || restaurant.phone || '';
    
    // Update cuisines checkboxes - СНАЧАЛА СБРАСЫВАЕМ ВСЕ
    document.querySelectorAll('#editCuisinesCheckboxes input[type="checkbox"]').forEach(cb => {
        cb.checked = false;
    });
    
    // Затем отмечаем нужные
    if (restaurant.cuisines) {
        const cuisinesArray = typeof restaurant.cuisines === 'string' 
            ? restaurant.cuisines.split(',').map(c => c.trim())
            : restaurant.cuisines;
        
        cuisinesArray.forEach(cuisine => {
            const checkbox = document.getElementById(`editCuisinesCheckboxes_${cuisine}`);
            if (checkbox) checkbox.checked = true;
        });
    }
    
    // Update menu
    renderMyMenu();
	
	setupGptImportLinks();
	
	// Устанавливаем режим просмотра по умолчанию
	const viewMode = document.getElementById('menuViewMode');
	const importMode = document.getElementById('menuImportMode');
	if (viewMode && importMode) {
		viewMode.style.display = 'block';
		importMode.style.display = 'none';
	}
}

// Вспомогательная функция: нормализует/переводит код типа заведения в человекочитаемый текст
function getRestaurantTypeText(type) {
    if (!type) return '';
    const map = {
        'Ресторан': 'Ресторан',
        'Кафе': 'Кафе',
        'Бар': 'Бар',
        'Гастро бар': 'Гастро бар',
        'Кофейня': 'Кофейня'
    };
    return map[type] || type;
}

// ========== MENU MANAGEMENT ==========
async function showErbModal() {
    const modal = document.getElementById('erbModal');
    const container = document.getElementById('erbDishesForSelection');
    container.innerHTML = '<p style="text-align:center;padding:2rem;">Загрузка блюд...</p>';
    
    modal.classList.remove('hidden');
    
    try {
        // Fetch cuisines from API
        const cuisinesResponse = await fetch('../api/cuisines.php');
        const cuisines = await cuisinesResponse.json();
        
        container.innerHTML = '';
        
        // For each cuisine, fetch dishes
        for (const cuisine of cuisines) {
            const cuisineName = cuisine.name || cuisine; // Handle both object and string formats
            const dishesResponse = await fetch(`../api/dishes.php?cuisine=${encodeURIComponent(cuisineName)}`);
            const dishesJson = await dishesResponse.json();
            // Support both shapes: API may return an array or { data: [...] }
            const dishes = Array.isArray(dishesJson) ? dishesJson : (Array.isArray(dishesJson && dishesJson.data) ? dishesJson.data : []);

            if (dishes && dishes.length > 0) {
                const section = document.createElement('div');
                section.className = 'erb-cuisine-section';
                section.innerHTML = `<h3 class="erb-cuisine-title">${cuisineName}</h3>`;
                
                dishes.forEach(dish => {
                    const inMenu = currentUser.menu && currentUser.menu.find(item => item.dishId === dish.id);
                    
                    const dishItem = document.createElement('div');
                    dishItem.className = 'erb-dish-item';
                    if (inMenu) dishItem.classList.add('selected');
                    
                    dishItem.innerHTML = `
                        <input type="checkbox" 
                               class="erb-dish-checkbox" 
                               id="dish_${dish.id}" 
                               ${inMenu ? 'checked disabled' : ''}
                               onchange="toggleDishSelection(this, ${dish.id})"
                               data-cuisine="${cuisineName}"
                               data-name="${dish.name.replace(/"/g, '&quot;')}"
                               data-description="${(dish.description || '').replace(/"/g, '&quot;')}">
                        <div class="erb-dish-info">
                            <h4>${dish.name}</h4>
                            <p>${dish.description || ''}</p>
                        </div>
                        <input type="number" 
                               class="erb-price-input" 
                               id="price_${dish.id}" 
                               placeholder="Цена (₸)" 
                               min="0"
                               ${inMenu ? 'disabled' : ''}
                               ${inMenu ? `value="${inMenu.price}"` : ''}>
                        ${inMenu ? '<span class="dish-status">✓ В меню</span>' : ''}
                    `;
                    section.appendChild(dishItem);
                });
                
                container.appendChild(section);
            }
        }
        
        if (container.children.length === 0) {
            container.innerHTML = '<p style="text-align:center;padding:2rem;color:var(--text-gray);">Блюда не найдены</p>';
        }
        
    } catch (error) {
        console.error('Error loading dishes:', error);
        container.innerHTML = '<p style="text-align:center;padding:2rem;color:var(--danger);">Ошибка загрузки блюд</p>';
    }
}

function hideErbModal() {
    document.getElementById('erbModal').classList.add('hidden');
}

function toggleDishSelection(checkbox, dishId) {
    const item = checkbox.closest('.erb-dish-item');
    if (checkbox.checked) {
        item.classList.add('selected');
    } else {
        item.classList.remove('selected');
    }
}

function addSelectedDishes() {
    const selectedDishes = [];
    
    // Collect all checked checkboxes
    const checkboxes = document.querySelectorAll('.erb-dish-checkbox:checked:not([disabled])');
    
    checkboxes.forEach(checkbox => {
        const dishId = checkbox.id.replace('dish_', '');
        const priceInput = document.getElementById(`price_${dishId}`);
        const price = parseInt(priceInput.value);
        
        if (price && price > 0) {
            selectedDishes.push({
                dishId: parseInt(dishId),
                name: checkbox.dataset.name,
                description: checkbox.dataset.description,
                cuisine: checkbox.dataset.cuisine,
                price: price
            });
        }
    });
    
    if (selectedDishes.length === 0) {
        showAlert('Выберите блюда и укажите цены!', 'error');
        return;
    }
    
    if (!currentUser.menu) {
        currentUser.menu = [];
    }
    currentUser.menu.push(...selectedDishes);
    
    // Update storage
    const userIndex = businessUsers.findIndex(u => u.email === currentUser.email);
    businessUsers[userIndex] = currentUser;
    localStorage.setItem('restor1_business_users', JSON.stringify(businessUsers));
    localStorage.setItem('restor1_currentUser', JSON.stringify(currentUser));
    
    hideErbModal();
    renderMyMenu();
    updateDashboardInfo();
    // renderRestaurants(); // Removed - function doesn't exist
    showAlert(`✅ Добавлено блюд: ${selectedDishes.length}`, 'success');
}

function renderMyMenu() {
    const menuList = document.getElementById('myMenuList');
    
    if (!menuList) {
        console.error('Элемент myMenuList не найден');
        return;
    }
    
    menuList.innerHTML = '';
    
    if (!currentUser || !currentUser.restaurantId) {
        menuList.innerHTML = `
            <div class="info-card text-center">
                <h3>Ресторан не настроен</h3>
                <p style="color: var(--text-gray); margin-top: 1rem;">
                    Пожалуйста, зарегистрируйте ресторан сначала
                </p>
            </div>
        `;
        return;
    }
    
    console.log('Загрузка меню для ресторана:', currentUser.restaurantId);
    // Загружаем блюда из API
    loadRestaurantDishes(currentUser.restaurantId);
}

async function loadRestaurantDishes(restaurantId) {
    const menuList = document.getElementById('myMenuList');
    menuList.innerHTML = '<p style="text-align:center;padding:2rem;">Загрузка меню...</p>';
    
    try {
        // Prepare headers: include Authorization if token present
        const headers = {
            'Accept': 'application/json'
        };
        const token = localStorage.getItem('restor1_auth_token') || localStorage.getItem('auth_token') || null;
        if (token) headers['Authorization'] = `Bearer ${token}`;

        // First attempt: include credentials (cookies) and optional token header
        let response = await fetch(`/api/restaurant_dishes.php?restaurant_id=${restaurantId}`, {
            credentials: 'include', // send cookies
            headers
        });

        // If unauthorized and we didn't send token, try again with token if available
        if (response.status === 401 && !token) {
            const fallbackToken = localStorage.getItem('restor1_auth_token') || localStorage.getItem('auth_token');
            if (fallbackToken) {
                headers['Authorization'] = `Bearer ${fallbackToken}`;
                response = await fetch(`/api/restaurant_dishes.php?restaurant_id=${restaurantId}`, {
                    credentials: 'include',
                    headers
                });
            }
        }

        // Handle unauthorized explicitly
        if (response.status === 401) {
            console.warn('restaurant_dishes: 401 Unauthorized for restaurant_id=', restaurantId);
            menuList.innerHTML = `
                <div class="info-card text-center">
                    <h3 style="color: var(--danger);">Доступ запрещён</h3>
                    <p style="color: var(--text-gray); margin-top: 1rem;">Пожалуйста, выполните вход в аккаунт на хостинге, чтобы просмотреть меню.</p>
                    <p style="margin-top:1rem;"><a href="/registr_login/Registr_login_profile_mainPage.html#login">Перейти к входу</a></p>
                </div>
            `;
            return;
        }

        if (!response.ok) {
            const text = await response.text().catch(() => '');
            console.error(`Ошибка загрузки меню: HTTP ${response.status}`, text);
            throw new Error(`Ошибка загрузки меню (HTTP ${response.status})`);
        }

        const dishes = await response.json();
        
        if (!dishes || dishes.length === 0) {
            menuList.innerHTML = `
                <div class="info-card text-center">
                    <h3>Ваше меню пусто</h3>
                    <p style="color: var(--text-gray); margin-top: 1rem;">
                        Используйте кнопку "Импорт меню" для добавления блюд
                    </p>
                </div>
            `;
            return;
        }
        
        // Отображаем блюда
        menuList.innerHTML = '';
        dishes.forEach((dish) => {
            const menuItem = document.createElement('div');
            menuItem.className = 'my-menu-item';
            menuItem.id = `dish-${dish.id}`;
            menuItem.innerHTML = `
                <div class="my-menu-item-info">
                    <h4>${dish.name}</h4>
                    <p style="color: var(--text-gray);">${dish.category || 'Без категории'}</p>
                    <p>${dish.description || ''}</p>
                    ${dish.ingredients ? `<p style="color: var(--text-gray); font-size: 0.9rem;">🥘 ${dish.ingredients}</p>` : ''}
                    ${dish.time_to_prepare ? `<p style="color: var(--text-gray); font-size: 0.9rem;">⏱️ ${dish.time_to_prepare}</p>` : ''}
                </div>
                <div class="my-menu-item-actions">
                    <div class="price-display">${dish.price ? dish.price + ' ₸' : 'Нет цены'}</div>
                    <button class="btn btn-primary" style="padding: 0.5rem 1rem;" onclick="editDish(${dish.id})">✏️ Редактировать</button>
                    <button class="btn btn-danger" style="padding: 0.5rem 1rem;" onclick="deleteDish(${dish.id})">🗑️ Удалить</button>
                </div>
            `;
            menuList.appendChild(menuItem);
        });
        
    } catch (error) {
        console.error('Ошибка загрузки меню:', error);
        menuList.innerHTML = `
            <div class="info-card text-center">
                <h3 style="color: var(--danger);">Ошибка загрузки меню</h3>
                <p style="color: var(--text-gray); margin-top: 1rem;">
                    ${error.message}
                </p>
            </div>
        `;
    }
}

function deleteDishFromMenu(index) {
    if (confirm('Вы уверены, что хотите удалить это блюдо из меню?')) {
        currentUser.menu.splice(index, 1);
        
        const userIndex = businessUsers.findIndex(u => u.email === currentUser.email);
        businessUsers[userIndex] = currentUser;
        localStorage.setItem('restor1_business_users', JSON.stringify(businessUsers));
        localStorage.setItem('restor1_currentUser', JSON.stringify(currentUser));
        
        renderMyMenu();
        updateDashboardInfo();
        // renderRestaurants(); // Removed - function doesn't exist
        showAlert('Блюдо удалено из меню', 'success');
    }
}

function setupGptImportLinks() {
    if (!currentUser || currentUser.type !== 'business') return;
    if (!currentUser.restaurantId) return;

    const restaurantId = currentUser.restaurantId;

    const frame = document.getElementById('gptImportFrame');
    const link = document.getElementById('gptImportFullLink');

    if (frame) {
        frame.src = `/api/menu_import_form.php?embedded=1&restaurant_id=${encodeURIComponent(restaurantId)}`;
    }

    if (link) {
        link.href = `/api/menu_import_form.php?restaurant_id=${encodeURIComponent(restaurantId)}`;
    }
}

// ========== MENU MODE SWITCHING ==========
function switchMenuMode(mode) {
    const viewMode = document.getElementById('menuViewMode');
    const importMode = document.getElementById('menuImportMode');
    const viewBtn = document.getElementById('viewMenuBtn');
    const importBtn = document.getElementById('importMenuBtn');
    
    if (!viewMode || !importMode || !viewBtn || !importBtn) {
        console.error('Элементы меню не найдены');
        return;
    }
    
    if (mode === 'view') {
        viewMode.style.display = 'block';
        importMode.style.display = 'none';
        viewBtn.classList.add('active');
        importBtn.classList.remove('active');
        // Перезагружаем меню при переключении на просмотр
        if (currentUser && currentUser.restaurantId) {
            loadRestaurantDishes(currentUser.restaurantId);
        }
    } else if (mode === 'import') {
        viewMode.style.display = 'none';
        importMode.style.display = 'block';
        viewBtn.classList.remove('active');
        importBtn.classList.add('active');
    }
}

// ========== EDIT DISH ==========
async function editDish(dishId) {
    if (!currentUser || !currentUser.restaurantId) {
        showAlert('Ошибка: ресторан не определён', 'error');
        return;
    }
    
    // Получаем текущие данные блюда
    try {
        const response = await fetch(`/api/dishes.php?id=${dishId}`);
        if (!response.ok) throw new Error('Не удалось загрузить данные блюда');
        
        let dish = await response.json();
        // API might return { data: [ {...} ] } or the object directly
        if (Array.isArray(dish) && dish.length > 0) dish = dish[0];
        else if (dish && Array.isArray(dish.data) && dish.data.length > 0) dish = dish.data[0];
        
        // Создаём форму редактирования
        const dishElement = document.getElementById(`dish-${dishId}`);
        if (!dishElement) return;
        
        dishElement.innerHTML = `
            <div class="menu-edit-form">
                <div class="form-group">
                    <label>Название блюда</label>
                    <input type="text" id="edit-name-${dishId}" value="${dish.name || ''}" required>
                </div>
                <div class="form-group">
                    <label>Категория</label>
                    <input type="text" id="edit-category-${dishId}" value="${dish.category || ''}" placeholder="Горячее, Супы, Салаты...">
                </div>
                <div class="form-group">
                    <label>Цена (₸)</label>
                    <input type="number" id="edit-price-${dishId}" value="${dish.price || ''}" min="0" step="1">
                </div>
                <div class="form-group">
                    <label>Описание</label>
                    <textarea id="edit-description-${dishId}">${dish.description || ''}</textarea>
                </div>
                <div class="form-group">
                    <label>Ингредиенты</label>
                    <textarea id="edit-ingredients-${dishId}">${dish.ingredients || ''}</textarea>
                </div>
                <div class="form-group">
                    <label>Время приготовления</label>
                    <input type="text" id="edit-time-${dishId}" value="${dish.time_to_prepare || ''}" placeholder="15 минут">
                </div>
                <div class="menu-edit-actions">
                    <button class="btn btn-primary" onclick="saveDishEdit(${dishId})">💾 Сохранить</button>
                    <button class="btn btn-secondary" onclick="cancelDishEdit(${dishId})">❌ Отмена</button>
                </div>
            </div>
        `;
        
    } catch (error) {
        console.error('Ошибка загрузки блюда:', error);
        showAlert('Ошибка загрузки данных блюда', 'error');
    }
}

async function saveDishEdit(dishId) {
    if (!currentUser || !currentUser.restaurantId) return;
    
    const data = {
        dish_id: dishId,
        restaurant_id: currentUser.restaurantId,
        name: document.getElementById(`edit-name-${dishId}`).value.trim(),
        category: document.getElementById(`edit-category-${dishId}`).value.trim(),
        price: parseFloat(document.getElementById(`edit-price-${dishId}`).value) || 0,
        description: document.getElementById(`edit-description-${dishId}`).value.trim(),
        ingredients: document.getElementById(`edit-ingredients-${dishId}`).value.trim(),
        time_to_prepare: document.getElementById(`edit-time-${dishId}`).value.trim()
   
   
    };
    
    if (!data.name) {
        showAlert('Название блюда обязательно', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/manage_dish.php?action=update', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) throw new Error('Ошибка сохранения');
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('✅ Блюдо обновлено', 'success');
            loadRestaurantDishes(currentUser.restaurantId);
        } else {
            showAlert('Ошибка: ' + (result.error || 'Неизвестная ошибка'), 'error');
        }
        
    } catch (error) {
        console.error('Ошибка сохранения:', error);
        showAlert('Ошибка сохранения изменений', 'error');
    }
}

function cancelDishEdit(dishId) {
    if (currentUser && currentUser.restaurantId) {
        loadRestaurantDishes(currentUser.restaurantId);
    }
}

// ========== DELETE DISH ==========
async function deleteDish(dishId) {
    if (!currentUser || !currentUser.restaurantId) return;
    
    if (!confirm('Вы уверены, что хотите удалить это блюдо из меню?')) {
        return;
    }
    
    try {
        const response = await fetch('/api/manage_dish.php?action=delete', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                dish_id: dishId,
                restaurant_id: currentUser.restaurantId
            })
        });
        
        if (!response.ok) throw new Error('Ошибка удаления');
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('✅ Блюдо удалено из меню', 'success');
            loadRestaurantDishes(currentUser.restaurantId);
        } else {
            showAlert('Ошибка: ' + (result.error || 'Неизвестная ошибка'), 'error');
        }
        
    } catch (error) {
        console.error('Ошибка удаления:', error);
        showAlert('Ошибка удаления блюда', 'error');
    }
}



// ========== UTILITIES ==========
function handleFileSelect(input, nameId) {
    const file = input.files[0];
    if (!file) return;

    const nameEl = document.getElementById(nameId);
    if (nameEl) {
        nameEl.textContent = `✓ ${file.name}`;
    }

    let wrapper = input.closest('.file-upload');
    if (!wrapper && input.parentElement) {
        wrapper = input.parentElement.querySelector('.file-upload');
    }
    if (wrapper) {
        wrapper.classList.add('has-file');
    }
}

// Слушаем сообщения от iframe для обновления меню после импорта
window.addEventListener('message', function(event) {
    // Проверяем, что сообщение от нашего домена
    if (event.data && event.data.type === 'menuImported') {
        console.log('Получено сообщение об импорте меню');
        // Переключаемся на просмотр меню и обновляем его
        switchMenuMode('view');
        if (currentUser && currentUser.restaurantId) {
            loadRestaurantDishes(currentUser.restaurantId);
        }
        showAlert('✅ Меню успешно импортировано!', 'success');
    }
});



function showAlert(message, type) {
    document.querySelectorAll('.alert').forEach(alert => alert.remove());
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `
        <span class="alert-icon">${type === 'success' ? '✅' : '❌'}</span>
        <span>${message}</span>
    `;
    
    const activeSection = document.querySelector('.section.active');
    if (activeSection) {
        activeSection.insertBefore(alert, activeSection.firstChild);
    }
    
    setTimeout(() => alert.remove(), 5000);
}

// ========== EVENT DELEGATION ==========
// Глобальный обработчик для всех кликов с data-action
document.addEventListener('click', function(e) {
    const target = e.target.closest('[data-action]');
    if (!target) return;
    
    const action = target.dataset.action;
    
    switch(action) {
        case 'show-section':
            e.preventDefault();
            showSection(target.dataset.target);
            break;
        case 'navigate':
            e.preventDefault();
            window.location.href = target.dataset.url;
            break;
        case 'logout':
            e.preventDefault();
            logout();
            break;
        case 'back-to-cuisines':
            e.preventDefault();
            showSection('erb');
            document.getElementById('dishesSection').classList.add('hidden');
            break;
        case 'back-to-restaurant-types':
            e.preventDefault();
            showRestaurantTypes();
            break;
    }
});

// Mobile menu toggle
document.addEventListener('DOMContentLoaded', function() {
    const mobileToggle = document.getElementById('mobileMenuToggle');
    const navMenus = document.querySelectorAll('.nav-menu');
    
    if (mobileToggle) {
        mobileToggle.addEventListener('click', function(e) {
            e.stopPropagation();
            navMenus.forEach(menu => {
                if (!menu.classList.contains('hidden')) {
                    menu.classList.toggle('mobile-open');
                }
            });
        });
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!e.target.closest('.nav-menu') && !e.target.closest('.mobile-menu-toggle')) {
                navMenus.forEach(menu => menu.classList.remove('mobile-open'));
            }
        });
        
        // Close mobile menu when clicking nav item
        navMenus.forEach(menu => {
            menu.addEventListener('click', function(e) {
                if (e.target.classList.contains('nav-item')) {
                    menu.classList.remove('mobile-open');
                }
            });
        });
    }
    
    // Language selector
    const langSelector = document.getElementById('languageSelector');
    if (langSelector) {
        langSelector.addEventListener('change', function() {
            changeLanguage();
        });
    }
    
    // ERB Filters
    const applyFiltersBtn = document.getElementById('applyFiltersBtn');
    if (applyFiltersBtn) {
        applyFiltersBtn.addEventListener('click', function() {
            applyERBFilters();
        });
    }
    
    // Enter key on search input
    const searchName = document.getElementById('searchName');
    if (searchName) {
        searchName.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                applyERBFilters();
            }
        });
    }
});

// ========== ИНИЦИАЛИЗАЦИЯ ПРИ ЗАГРУЗКЕ ==========
function initializeApp() {
    console.log('Инициализация приложения...');
    console.log('currentUser:', currentUser);
    
    // Добавляем класс для предотвращения мигания
    document.body.classList.add('js-loaded');
    
    // Установить язык
    const savedLang = localStorage.getItem('restor1_language') || 'ru';
    const langSelector = document.getElementById('languageSelector');
    if (langSelector) {
        langSelector.value = savedLang;
    }
    if (typeof applyTranslations === 'function') {
        applyTranslations(savedLang);
    } else {
        // fallback if applyTranslations is not available (avoid runtime error)
        try { changeLanguage(); } catch (e) { /* ignore */ }
    }
    
    // Отрендерить начальные данные для разделов
    renderCuisines(); // Для раздела ЕРБ
    renderRestaurantTypes(); // Для раздела "Заведения"
    
    // Инициализировать поиск
    initializeSearch();
    initializeERBSearch(); // Поиск для ERB
    
    
    // Проверить авторизацию и установить UI
    if (currentUser) {
        if (currentUser.type === 'business') {
            showBusinessState();
            if (currentUser.restaurantId) {
                updateDashboardInfo();
                setupGptImportLinks();
            }
        } else {
            showUserState();
        }
    } else {
        showLoggedOutState();
        showSection('home');
    }
}

// Запуск при загрузке DOM
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeApp);
} else {
    initializeApp();
}

// ========================
//  ADDITIONAL RENDER FUNCTIONS
// ========================

// Функция рендеринга блюд ERB
async function renderERBDishes(dishes) {
    const container = document.getElementById('erb-dishes-grid');
    if (!container) return;
    
    container.innerHTML = '';
    
    if (!dishes || dishes.length === 0) {
        container.innerHTML = '<p>Блюда не найдены</p>';
        return;
    }
    
    dishes.forEach(dish => {
        const card = document.createElement('div');
        card.className = 'dish-card';
        card.innerHTML = `
            <div class="dish-image">
                <img src="${getImageUrl(dish.image_url, 'dish')}" alt="${dish.name}" onerror="this.src='${API_CONFIG.placeholders.dish}'">
            </div>
            <div class="dish-info">
                <h3>${dish.name}</h3>
                <p class="dish-description">${dish.description || 'Описание не доступно'}</p>
                <div class="dish-details">
                    <span class="dish-price">${dish.price ? dish.price + ' ₸' : 'Цена не указана'}</span>
                    <span class="dish-category">${dish.category || 'Категория не указана'}</span>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

// Функция рендеринга цен ERB
async function renderERBPrices(prices) {
    const container = document.getElementById('erb-prices-grid');
    if (!container) return;
    
    container.innerHTML = '';
    
    if (!prices || prices.length === 0) {
        container.innerHTML = '<p>Цены не найдены</p>';
        return;
    }
    
    prices.forEach(price => {
        const card = document.createElement('div');
        card.className = 'price-card';
        card.innerHTML = `
            <div class="price-header">
                <h3>${price.category}</h3>
                <span class="price-range">${price.min_price} - ${price.max_price} ₸</span>
            </div>
            <div class="price-info">
                <p>Средняя цена: ${price.avg_price} ₸</p>
                <p>Количество блюд: ${price.dish_count}</p>
            </div>
        `;
        container.appendChild(card);
    });
}

// Функция инициализации поиска
function initializeSearch() {
    const searchInput = document.getElementById('search-input');
    const searchButton = document.getElementById('search-button');
    
    if (!searchInput || !searchButton) return;
    
    // Обработчик клика по кнопке поиска
    searchButton.addEventListener('click', () => {
        const query = searchInput.value.trim();
        renderRestaurants(query);
    });
    
    // Обработчик нажатия Enter в поле поиска
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const query = searchInput.value.trim();
            renderRestaurants(query);
        }
    });
    
    // Обработчик ввода текста для фильтрации в реальном времени
    searchInput.addEventListener('input', debounce((e) => {
        const query = e.target.value.trim();
        renderRestaurants(query);
    }, 300));
}

// Функция инициализации поиска ERB
function initializeERBSearch() {
    const searchInput = document.getElementById('erb-search-input');
    const searchButton = document.getElementById('erb-search-button');
    
    if (!searchInput || !searchButton) {
        console.warn('⚠️ Элементы поиска ERB не найдены');
        return;
    }
    
    // Обработчик клика по кнопке поиска
    searchButton.addEventListener('click', () => {
        const query = searchInput.value.trim();
        loadAllDishes(1, query);
    });
    
    // Обработчик нажатия Enter
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            const query = searchInput.value.trim();
            loadAllDishes(1, query);
        }
    });
    
    // Поиск в реальном времени (опционально)
    searchInput.addEventListener('input', window.debounce((e) => {
        const query = e.target.value.trim();
        if (query.length >= 3 || query.length === 0) {
            loadAllDishes(1, query);
        }
    }, 500));
}

// Функция debounce для оптимизации поиска
// Определяем безопасно — только если ещё не определено в другом скрипте
if (typeof window.debounce === 'undefined') {
    window.debounce = function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    };
}
// Локальная ссылка для удобства вызовов в этом файле
var debounce = window.debounce;

// Функция построения маршрута
function buildRoute(lat, lng) {
    // Здесь можно реализовать построение маршрута
    console.log('Построение маршрута к:', lat, lng);
    // Можно интегрировать с картой
}
