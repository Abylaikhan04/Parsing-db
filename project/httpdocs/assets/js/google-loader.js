// google-loader.js
// Robust dynamic loader for Google Maps JavaScript API
(function (window) {
  function normalizeArgs(arg1, arg2, arg3) {
    if (typeof arg1 === 'string') {
      return {
        apiKey: arg1,
        callbackName: arg2 || 'initMap',
        libraries: arg3 || []
      };
    }
    const opts = arg1 || {};
    return {
      apiKey: opts.apiKey || opts.key || '',
      callbackName: opts.callbackName || arg2 || 'initMap',
      libraries: opts.libraries || opts.libs || [],
      version: opts.version || 'weekly',
      language: opts.language,
      region: opts.region
    };
  }

  function buildSrc({ apiKey, libraries, version, callbackName, language, region }) {
    const params = new URLSearchParams();
    params.set('key', apiKey);
    if (version) params.set('v', version);
    if (libraries && libraries.length) params.set('libraries', Array.isArray(libraries) ? libraries.join(',') : libraries);
    if (language) params.set('language', language);
    if (region) params.set('region', region);
    params.set('callback', callbackName);
    return 'https://maps.googleapis.com/maps/api/js?' + params.toString();
  }

  function loadGoogleMaps(arg1, arg2, arg3) {
    const opts = normalizeArgs(arg1, arg2, arg3);

    if (!opts.apiKey || typeof opts.apiKey !== 'string') {
      console.warn('loadGoogleMaps: expected string API key, got', typeof opts.apiKey);
      return Promise.reject(new Error('Google Maps API key must be a non-empty string'));
    }

    if (window.google && window.google.maps) return Promise.resolve(window.google.maps);

    // Allow retry if a previous attempt failed by clearing on error
    if (window._gmaps_loader_promise) return window._gmaps_loader_promise;

    window._gmaps_loader_promise = new Promise(function (resolve, reject) {
      let timeoutId = null;

      function cleanup(err) {
        try { delete window[opts.callbackName]; } catch (e) {}
        if (timeoutId) clearTimeout(timeoutId);
        if (err) {
          try { delete window._gmaps_loader_promise; } catch (e) {}
          reject(err);
        }
      }

      window[opts.callbackName] = function () {
        resolve(window.google.maps);
        cleanup();
      };

      const script = document.createElement('script');
      script.async = true;
      script.defer = true;
      script.loading = 'lazy';
      script.src = buildSrc(opts);
      script.onerror = function () {
        cleanup(new Error('Failed to load Google Maps script'));
      };
      document.head.appendChild(script);

      // Timeout to fail fast and allow retry
      timeoutId = setTimeout(function () {
        if (window.google && window.google.maps) return;
        cleanup(new Error('Google Maps load timed out'));
      }, 20000);
    });

    return window._gmaps_loader_promise;
  }

  window.loadGoogleMaps = loadGoogleMaps;
})(window);
