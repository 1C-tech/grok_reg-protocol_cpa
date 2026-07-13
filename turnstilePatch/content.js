// Turnstile Patch v1.1 - MV3
// Hides automation fingerprints at document_start

(function () {
    "use strict";

    // 1. Hide navigator.webdriver (critical for Turnstile)
    try {
        Object.defineProperty(navigator, "webdriver", {
            get: function () { return undefined; },
            configurable: true,
        });
    } catch (e) {}

    // 2. Patch chrome.runtime
    try {
        if (window.chrome && window.chrome.runtime) {
            delete window.chrome.runtime.onConnect;
            delete window.chrome.runtime.onMessage;
        }
    } catch (e) {}

    // 3. Patch permissions.query for notifications
    try {
        var origQuery = navigator.permissions.query.bind(navigator.permissions);
        navigator.permissions.query = function (params) {
            if (params.name === "notifications") {
                return Promise.resolve({ state: Notification.permission });
            }
            return origQuery(params);
        };
    } catch (e) {}

    // 4. Patch plugins array
    try {
        Object.defineProperty(navigator, "plugins", {
            get: function () { return [1, 2, 3, 4, 5]; },
            configurable: true,
        });
    } catch (e) {}

    // 5. Patch languages
    try {
        Object.defineProperty(navigator, "languages", {
            get: function () { return ["en-US", "en"]; },
            configurable: true,
        });
    } catch (e) {}

    // 6. Auto-solve Turnstile by polling for the iframe
    function autoClickTurnstile() {
        var checkCount = 0;
        var maxChecks = 600; // extended from 200 to cover all page transitions
        var timer = setInterval(function () {
            checkCount++;
            if (checkCount > maxChecks) {
                clearInterval(timer);
                return;
            }
            try {
                // Try reading token directly via Turnstile API
                if (window.turnstile && typeof window.turnstile.getResponse === "function") {
                    var resp = window.turnstile.getResponse();
                    if (resp && resp.length >= 80) {
                        clearInterval(timer);
                        return;
                    }
                }

                // Try clicking Turnstile iframe checkbox
                var iframes = document.querySelectorAll(
                    'iframe[src*="challenges.cloudflare.com"], iframe[src*="turnstile"]'
                );
                for (var i = 0; i < iframes.length; i++) {
                    try {
                        var doc = iframes[i].contentDocument || iframes[i].contentWindow.document;
                        var checkbox = doc.querySelector(
                            'input[type="checkbox"], .mark, #cf-chl-widget-nomu1_resp'
                        );
                        if (checkbox && !checkbox.checked) {
                            checkbox.click();
                        }
                    } catch (e) {}
                }

                // Also try direct API call
                if (window.turnstile && typeof window.turnstile.execute === "function") {
                    window.turnstile.execute();
                }
            } catch (e) {}
        }, 300);
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", autoClickTurnstile);
    } else {
        autoClickTurnstile();
    }
})();
