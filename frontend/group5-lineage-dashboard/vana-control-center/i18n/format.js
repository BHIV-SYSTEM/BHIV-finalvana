/**
 * VANA i18n: Locale-Aware Date, Time & Number Formatters
 * Adapted from Gov-Ops (src/i18n/format.ts).
 * Always enforces Latin numerals (-u-nu-latn) and 24-hour clock (h23) for hi-IN / mr-IN.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.VanaFormat = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function () {
  "use strict";

  function withLatinDigits(locale) {
    const loc = typeof locale === "string" && locale.trim() ? locale.trim() : "en-IN";
    if (loc.includes("-u-")) {
      return loc.includes("-nu-") ? loc : loc + "-nu-latn";
    }
    return loc + "-u-nu-latn";
  }

  function parseDateValue(value) {
    if (value === null || value === undefined || value === "" || typeof value === "boolean") {
      return null;
    }
    const d = value instanceof Date ? new Date(value.getTime()) : new Date(value);
    if (Number.isNaN(d.getTime())) {
      return null;
    }
    return d;
  }

  function formatDate(value, locale, options) {
    const d = parseDateValue(value);
    if (!d) return "";
    const loc = withLatinDigits(locale || "en-IN");
    const opts = Object.assign(
      { day: "2-digit", month: "short", year: "numeric" },
      options || {}
    );
    try {
      return new Intl.DateTimeFormat(loc, opts).format(d);
    } catch (_) {
      return new Intl.DateTimeFormat("en-IN-u-nu-latn", opts).format(d);
    }
  }

  function formatDateTime(value, locale, options) {
    const d = parseDateValue(value);
    if (!d) return "";
    const baseLocale = typeof locale === "string" && locale.trim() ? locale.trim() : "en-IN";
    const loc = withLatinDigits(baseLocale);
    const isIndic24h = baseLocale.startsWith("hi") || baseLocale.startsWith("mr");
    const opts = Object.assign(
      {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hourCycle: isIndic24h ? "h23" : "h23"
      },
      options || {}
    );
    try {
      return new Intl.DateTimeFormat(loc, opts).format(d);
    } catch (_) {
      return new Intl.DateTimeFormat("en-IN-u-nu-latn", opts).format(d);
    }
  }

  function formatTime(value, locale, options) {
    const d = parseDateValue(value);
    if (!d) return "";
    const loc = withLatinDigits(locale || "en-IN");
    const opts = Object.assign(
      {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hourCycle: "h23"
      },
      options || {}
    );
    try {
      return new Intl.DateTimeFormat(loc, opts).format(d);
    } catch (_) {
      return new Intl.DateTimeFormat("en-IN-u-nu-latn", opts).format(d);
    }
  }

  function formatNumber(n, locale, options) {
    if (n === null || n === undefined || typeof n === "boolean" || n === "") {
      return null;
    }
    const num = typeof n === "number" ? n : Number(String(n).trim());
    if (!Number.isFinite(num)) {
      return null;
    }
    const loc = withLatinDigits(locale || "en-IN");
    try {
      return new Intl.NumberFormat(loc, options || {}).format(num);
    } catch (_) {
      return new Intl.NumberFormat("en-IN-u-nu-latn", options || {}).format(num);
    }
  }

  return {
    withLatinDigits,
    formatDate,
    formatDateTime,
    formatTime,
    formatNumber
  };
});
