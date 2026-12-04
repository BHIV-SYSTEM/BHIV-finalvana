/**
 * VANA i18n: Supported Languages Registry
 * Adapted from Gov-Ops (src/i18n/languages.ts) for vanilla JS / browser + Node.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.VanaLanguages = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function () {
  "use strict";

  const DEFAULT_LANGUAGE = "en";

  const LANGUAGES = Object.freeze([
    Object.freeze({
      code: "en",
      name: "English",
      dir: "ltr",
      locale: "en-IN",
      dashboardStrings: true,
      backend: true
    }),
    Object.freeze({
      code: "hi",
      name: "हिन्दी",
      dir: "ltr",
      locale: "hi-IN",
      dashboardStrings: true,
      backend: true
    }),
    Object.freeze({
      code: "mr",
      name: "मराठी",
      dir: "ltr",
      locale: "mr-IN",
      dashboardStrings: true,
      backend: true
    })
  ]);

  function normalizeLanguageCode(code) {
    if (typeof code !== "string") return DEFAULT_LANGUAGE;
    const raw = code.trim().toLowerCase();
    if (!raw) return DEFAULT_LANGUAGE;
    const base = raw.split(/[-_]/)[0];
    const match = LANGUAGES.find((l) => l.code === base);
    return match ? match.code : DEFAULT_LANGUAGE;
  }

  function languageByCode(code) {
    const normalized = normalizeLanguageCode(code);
    return LANGUAGES.find((l) => l.code === normalized) || LANGUAGES[0];
  }

  function isSupportedLanguage(code) {
    if (typeof code !== "string") return false;
    const raw = code.trim().toLowerCase().split(/[-_]/)[0];
    return LANGUAGES.some((l) => l.code === raw);
  }

  function selectableLanguages() {
    return LANGUAGES.slice();
  }

  return {
    DEFAULT_LANGUAGE,
    LANGUAGES,
    normalizeLanguageCode,
    languageByCode,
    isSupportedLanguage,
    selectableLanguages
  };
});
