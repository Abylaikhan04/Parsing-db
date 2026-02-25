/**
 * Geocode Module для RESTOR-ONE
 * 
 * Модуль для работы с геокодированием адресов
 * Автоматически получает координаты по адресу через API
 * 
 * @module geocode
 * @version 1.0.0
 */

const GeocodeModule = (function() {
    'use strict';

    // API endpoint
    const API_ENDPOINT = '/api/geocode.php';

    /**
     * Основная функция геокодирования адреса
     * 
     * @param {string} address - Адрес для геокодирования
     * @returns {Promise<Object>} - Объект с координатами { lat, lng, formatted_address }
     * @throws {Error} - Если геокодирование не удалось
     */
    async function geocodeAddress(address) {
        if (!address || typeof address !== 'string') {
            throw new Error('Адрес должен быть непустой строкой');
        }

        const trimmedAddress = address.trim();
        
        if (trimmedAddress.length < 3) {
            throw new Error('Адрес слишком короткий');
        }

        try {
            // Формируем URL с параметрами
            const url = `${API_ENDPOINT}?${new URLSearchParams({
                address: trimmedAddress
            })}`;

            // Отправляем запрос
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'Accept': 'application/json'
                }
            });

            // Парсим JSON
            const data = await response.json();

            // Проверяем успешность
            if (!data.success) {
                throw new Error(data.error || 'Не удалось получить координаты');
            }

            // Возвращаем результат
            return {
                lat: parseFloat(data.lat),
                lng: parseFloat(data.lng),
                formatted_address: data.formatted_address,
                place_id: data.place_id || null
            };

        } catch (error) {
            // Если это ошибка сети
            if (error.name === 'TypeError' && error.message.includes('fetch')) {
                throw new Error('Ошибка сети. Проверьте подключение к интернету.');
            }
            
            // Пробрасываем ошибку дальше
            throw error;
        }
    }

    /**
     * Геокодирование с POST запросом (альтернативный метод)
     * 
     * @param {string} address - Адрес для геокодирования
     * @returns {Promise<Object>} - Объект с координатами
     */
    async function geocodeAddressPost(address) {
        if (!address || typeof address !== 'string') {
            throw new Error('Адрес должен быть непустой строкой');
        }

        try {
            const response = await fetch(API_ENDPOINT, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify({ address: address.trim() })
            });

            const data = await response.json();

            if (!data.success) {
                throw new Error(data.error || 'Не удалось получить координаты');
            }

            return {
                lat: parseFloat(data.lat),
                lng: parseFloat(data.lng),
                formatted_address: data.formatted_address,
                place_id: data.place_id || null
            };

        } catch (error) {
            if (error.name === 'TypeError' && error.message.includes('fetch')) {
                throw new Error('Ошибка сети. Проверьте подключение к интернету.');
            }
            throw error;
        }
    }

    /**
     * Автозаполнение координат в форме
     * Привязывается к полям ввода и автоматически заполняет lat/lng
     * 
     * @param {Object} config - Конфигурация
     * @param {string} config.addressInputId - ID поля адреса
     * @param {string} config.latInputId - ID поля широты
     * @param {string} config.lngInputId - ID поля долготы
     * @param {Function} [config.onSuccess] - Callback при успехе
     * @param {Function} [config.onError] - Callback при ошибке
     */
    function setupAutofill(config) {
        const {
            addressInputId,
            latInputId,
            lngInputId,
            onSuccess,
            onError
        } = config;

        const addressInput = document.getElementById(addressInputId);
        const latInput = document.getElementById(latInputId);
        const lngInput = document.getElementById(lngInputId);

        if (!addressInput || !latInput || !lngInput) {
            console.error('Geocode: не найдены элементы формы', {
                addressInput: !!addressInput,
                latInput: !!latInput,
                lngInput: !!lngInput
            });
            return;
        }

        // Добавляем индикатор загрузки
        let loadingIndicator = null;

        addressInput.addEventListener('blur', async function() {
            const address = this.value.trim();
            
            // Пропускаем если адрес пустой или уже есть координаты
            if (!address) {
                return;
            }

            // Показываем индикатор загрузки
            showLoading(addressInput);

            try {
                // Выполняем геокодирование
                const result = await geocodeAddress(address);

                // Заполняем поля координат
                latInput.value = result.lat.toFixed(8);
                lngInput.value = result.lng.toFixed(8);

                // Можем также обновить адрес форматированным вариантом
                if (result.formatted_address) {
                    addressInput.setAttribute('title', result.formatted_address);
                }

                // Убираем индикатор
                hideLoading();

                // Показываем успех
                showSuccess(addressInput, 'Координаты получены ✓');

                // Вызываем callback
                if (typeof onSuccess === 'function') {
                    onSuccess(result);
                }

            } catch (error) {
                // Убираем индикатор
                hideLoading();

                // Показываем ошибку
                showError(addressInput, error.message);

                // Очищаем координаты при ошибке
                latInput.value = '';
                lngInput.value = '';

                // Вызываем callback
                if (typeof onError === 'function') {
                    onError(error);
                }

                console.error('Geocode error:', error);
            }
        });

        // Вспомогательные функции для UI
        function showLoading(element) {
            hideLoading(); // Убираем предыдущий индикатор
            
            loadingIndicator = document.createElement('div');
            loadingIndicator.className = 'geocode-loading';
            loadingIndicator.textContent = '🔍 Поиск координат...';
            loadingIndicator.style.cssText = `
                position: absolute;
                background: #4CAF50;
                color: white;
                padding: 8px 12px;
                border-radius: 4px;
                font-size: 12px;
                z-index: 1000;
                animation: fadeIn 0.3s;
            `;
            
            const rect = element.getBoundingClientRect();
            loadingIndicator.style.top = (rect.bottom + window.scrollY + 5) + 'px';
            loadingIndicator.style.left = rect.left + 'px';
            
            document.body.appendChild(loadingIndicator);
        }

        function hideLoading() {
            if (loadingIndicator && loadingIndicator.parentNode) {
                loadingIndicator.remove();
                loadingIndicator = null;
            }
        }

        function showSuccess(element, message) {
            element.style.borderColor = '#4CAF50';
            setTimeout(() => {
                element.style.borderColor = '';
            }, 2000);
            
            showTemporaryMessage(element, message, '#4CAF50');
        }

        function showError(element, message) {
            element.style.borderColor = '#f44336';
            setTimeout(() => {
                element.style.borderColor = '';
            }, 3000);
            
            showTemporaryMessage(element, message, '#f44336');
        }

        function showTemporaryMessage(element, message, color) {
            const msg = document.createElement('div');
            msg.textContent = message;
            msg.style.cssText = `
                position: absolute;
                background: ${color};
                color: white;
                padding: 8px 12px;
                border-radius: 4px;
                font-size: 12px;
                z-index: 1000;
                animation: fadeIn 0.3s;
            `;
            
            const rect = element.getBoundingClientRect();
            msg.style.top = (rect.bottom + window.scrollY + 5) + 'px';
            msg.style.left = rect.left + 'px';
            
            document.body.appendChild(msg);
            
            setTimeout(() => {
                msg.style.animation = 'fadeOut 0.3s';
                setTimeout(() => msg.remove(), 300);
            }, 3000);
        }
    }

    /**
     * Проверка доступности API
     * 
     * @returns {Promise<boolean>} - true если API доступен
     */
    async function checkApiAvailability() {
        try {
            const response = await fetch(API_ENDPOINT + '?address=test', {
                method: 'GET'
            });
            return response.ok || response.status === 400; // 400 тоже нормально (invalid address)
        } catch (error) {
            return false;
        }
    }

    /**
     * Пакетное геокодирование нескольких адресов
     * 
     * @param {string[]} addresses - Массив адресов
     * @param {number} delay - Задержка между запросами (мс)
     * @returns {Promise<Object[]>} - Массив результатов
     */
    async function batchGeocode(addresses, delay = 1000) {
        const results = [];
        
        for (const address of addresses) {
            try {
                const result = await geocodeAddress(address);
                results.push({ address, success: true, data: result });
            } catch (error) {
                results.push({ address, success: false, error: error.message });
            }
            
            // Задержка чтобы не превысить лимит API
            if (delay > 0) {
                await new Promise(resolve => setTimeout(resolve, delay));
            }
        }
        
        return results;
    }

    // Public API
    return {
        geocodeAddress,
        geocodeAddressPost,
        setupAutofill,
        checkApiAvailability,
        batchGeocode
    };
})();

// Экспорт для использования как модуль
if (typeof module !== 'undefined' && module.exports) {
    module.exports = GeocodeModule;
}

// Добавляем стили для анимации
if (typeof document !== 'undefined') {
    const style = document.createElement('style');
    style.textContent = `
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(-10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        @keyframes fadeOut {
            from { opacity: 1; }
            to { opacity: 0; }
        }
    `;
    document.head.appendChild(style);
}
