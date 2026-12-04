/**
 * VANA i18n: Dictionary Flattener & Message Translator
 * Adapted from Gov-Ops (src/i18n/translate.ts & loader.ts).
 */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.VanaTranslate = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function () {
  "use strict";

  function flattenMessages(nestedMessages, prefix) {
    const out = {};
    if (!nestedMessages || typeof nestedMessages !== "object") {
      return out;
    }
    const basePrefix = prefix ? String(prefix) : "";
    const keys = Object.keys(nestedMessages);
    for (let i = 0; i < keys.length; i++) {
      const k = keys[i];
      const val = nestedMessages[k];
      const fullKey = basePrefix ? basePrefix + "." + k : k;
      if (val !== null && typeof val === "object" && !Array.isArray(val)) {
        const nested = flattenMessages(val, fullKey);
        const nestedKeys = Object.keys(nested);
        for (let j = 0; j < nestedKeys.length; j++) {
          out[nestedKeys[j]] = nested[nestedKeys[j]];
        }
      } else if (val !== undefined) {
        out[fullKey] = String(val);
      }
    }
    return out;
  }

  function interpolate(template, variables) {
    if (typeof template !== "string") return String(template || "");
    if (!variables || typeof variables !== "object") return template;
    return template.replace(/\{([a-zA-Z0-9_]+)\}/g, function (match, varName) {
      if (!Object.prototype.hasOwnProperty.call(variables, varName)) {
        return match;
      }
      const val = variables[varName];
      return val === null || val === undefined ? "" : String(val);
    });
  }

  function translate(stringsMap, lang, key, variables, fallback) {
    const map = stringsMap || {};
    const langDict = lang && map[lang] ? map[lang] : null;
    const enDict = map.en ? map.en : null;

    let raw = null;
    if (langDict && Object.prototype.hasOwnProperty.call(langDict, key)) {
      raw = langDict[key];
    } else if (enDict && Object.prototype.hasOwnProperty.call(enDict, key)) {
      raw = enDict[key];
    } else if (fallback !== undefined && fallback !== null) {
      raw = String(fallback);
    } else {
      raw = String(key);
    }

    return interpolate(raw, variables);
  }

  return {
    flattenMessages,
    interpolate,
    translate
  };
});
