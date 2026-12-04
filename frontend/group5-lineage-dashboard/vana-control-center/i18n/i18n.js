/**
 * VANA i18n: Core Runtime State, DOM Translator & Event Bus
 * Adapted from Gov-Ops (src/i18n/LanguageContext.tsx).
 */
(function (root, factory) {
  let langMod = null;
  let transMod = null;
  if (typeof module !== "undefined" && module.exports) {
    langMod = require("./languages");
    transMod = require("./translate");
  } else {
    langMod = root.VanaLanguages;
    transMod = root.VanaTranslate;
  }
  const api = factory(root, langMod, transMod);
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.VanaI18n = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function (root, VanaLanguages, VanaTranslate) {
  "use strict";

  const STORAGE_KEY = "vana.lang";
  const listeners = new Set();

  function getStringsMap() {
    if (root && root.VANA_STRINGS) {
      return root.VANA_STRINGS;
    }
    return {};
  }

  function readStoredLanguage() {
    try {
      if (typeof localStorage !== "undefined") {
        const stored = localStorage.getItem(STORAGE_KEY);
        if (stored) {
          return VanaLanguages.normalizeLanguageCode(stored);
        }
      }
    } catch (_) {}
    return VanaLanguages.DEFAULT_LANGUAGE;
  }

  let currentLang = readStoredLanguage();

  function syncHtmlAttributes(langMeta) {
    if (typeof document !== "undefined" && document.documentElement && langMeta) {
      document.documentElement.lang = langMeta.code;
      document.documentElement.dir = langMeta.dir || "ltr";
    }
  }

  // Apply <html lang> immediately on script load to avoid language flash
  syncHtmlAttributes(VanaLanguages.languageByCode(currentLang));

  function getLanguage() {
    return currentLang;
  }

  function getLocale() {
    return VanaLanguages.languageByCode(currentLang).locale;
  }

  function t(key, variables, fallback) {
    return VanaTranslate.translate(getStringsMap(), currentLang, key, variables, fallback);
  }

  function parseVarsAttr(raw) {
    if (!raw) return undefined;
    try {
      return JSON.parse(raw);
    } catch (_) {
      return undefined;
    }
  }

  function applyDomTranslations(targetRoot) {
    if (typeof document === "undefined") return;
    const scope = targetRoot || document;
    if (!scope || typeof scope.querySelectorAll !== "function") return;

    const textNodes = scope.querySelectorAll("[data-i18n]");
    for (let i = 0; i < textNodes.length; i++) {
      const el = textNodes[i];
      const key = el.getAttribute("data-i18n");
      if (!key) continue;
      const vars = parseVarsAttr(el.getAttribute("data-i18n-vars"));
      const fallback = el.getAttribute("data-i18n-fallback") || el.textContent;
      el.textContent = t(key, vars, fallback);
    }

    const phNodes = scope.querySelectorAll("[data-i18n-placeholder]");
    for (let i = 0; i < phNodes.length; i++) {
      const el = phNodes[i];
      const key = el.getAttribute("data-i18n-placeholder");
      if (!key) continue;
      const vars = parseVarsAttr(el.getAttribute("data-i18n-vars"));
      const fallback = el.getAttribute("placeholder") || "";
      el.setAttribute("placeholder", t(key, vars, fallback));
    }

    const titleNodes = scope.querySelectorAll("[data-i18n-title]");
    for (let i = 0; i < titleNodes.length; i++) {
      const el = titleNodes[i];
      const key = el.getAttribute("data-i18n-title");
      if (!key) continue;
      const vars = parseVarsAttr(el.getAttribute("data-i18n-vars"));
      const fallback = el.getAttribute("title") || "";
      el.setAttribute("title", t(key, vars, fallback));
    }

    const ariaNodes = scope.querySelectorAll("[data-i18n-aria-label]");
    for (let i = 0; i < ariaNodes.length; i++) {
      const el = ariaNodes[i];
      const key = el.getAttribute("data-i18n-aria-label");
      if (!key) continue;
      const vars = parseVarsAttr(el.getAttribute("data-i18n-vars"));
      const fallback = el.getAttribute("aria-label") || "";
      el.setAttribute("aria-label", t(key, vars, fallback));
    }

    // Fallback/complete phrase translation for remaining UI copy & dynamically injected fragments
    var phraseMod = (root && root.VanaPhraseTranslator) || (typeof require !== "undefined" ? require("./phrase-map") : null);
    if (phraseMod && typeof phraseMod.apply === "function") {
      phraseMod.apply(scope, currentLang);
    }
  }

  function setLanguage(code) {
    const normalized = VanaLanguages.normalizeLanguageCode(code);
    const meta = VanaLanguages.languageByCode(normalized);
    currentLang = meta.code;

    try {
      if (typeof localStorage !== "undefined") {
        localStorage.setItem(STORAGE_KEY, currentLang);
      }
    } catch (_) {}

    syncHtmlAttributes(meta);
    applyDomTranslations(typeof document !== "undefined" ? document : null);

    listeners.forEach(function (fn) {
      try {
        fn(currentLang, meta);
      } catch (err) {
        if (typeof console !== "undefined" && console.warn) {
          console.warn("[VanaI18n] listener error:", err);
        }
      }
    });

    return currentLang;
  }

  function onChange(listener) {
    if (typeof listener !== "function") {
      return function () {};
    }
    listeners.add(listener);
    return function unsubscribe() {
      listeners.delete(listener);
    };
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", function () {
        applyDomTranslations(document);
      });
    } else {
      applyDomTranslations(document);
    }
  }

  return {
    STORAGE_KEY,
    getLanguage,
    getLocale,
    setLanguage,
    t,
    applyDomTranslations,
    onChange
  };
});
