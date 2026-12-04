const test = require("node:test");
const assert = require("node:assert/strict");

const VanaLanguages = require("./i18n/languages");
const VanaTranslate = require("./i18n/translate");
const VanaFormat = require("./i18n/format");
const VanaPhraseTranslator = require("./i18n/phrase-map");
const enStrings = require("./i18n/strings/en");
const hiStrings = require("./i18n/strings/hi");
const mrStrings = require("./i18n/strings/mr");

// Seed global VANA_STRINGS before loading i18n runtime
globalThis.VANA_STRINGS = {
  en: enStrings,
  hi: hiStrings,
  mr: mrStrings
};

const VanaI18n = require("./i18n/i18n");

test("VanaLanguages supports en, hi, mr with en-IN/hi-IN/mr-IN locales", () => {
  assert.equal(VanaLanguages.DEFAULT_LANGUAGE, "en");
  const selectable = VanaLanguages.selectableLanguages();
  assert.equal(selectable.length, 3);
  assert.deepEqual(selectable.map((l) => l.code), ["en", "hi", "mr"]);
  assert.deepEqual(selectable.map((l) => l.locale), ["en-IN", "hi-IN", "mr-IN"]);

  assert.equal(VanaLanguages.normalizeLanguageCode("hi-IN"), "hi");
  assert.equal(VanaLanguages.normalizeLanguageCode("mr_IN"), "mr");
  assert.equal(VanaLanguages.normalizeLanguageCode("fr-FR"), "en");
  assert.equal(VanaLanguages.languageByCode("hi-IN").name, "हिन्दी");
  assert.equal(VanaLanguages.languageByCode("mr").name, "मराठी");
});

test("VanaTranslate flattens dictionaries and resolves fallback + placeholders", () => {
  const flat = VanaTranslate.flattenMessages({
    nav: { dashboard: "Dashboard" },
    greet: "Hello {name}!"
  });
  assert.equal(flat["nav.dashboard"], "Dashboard");
  assert.equal(flat["greet"], "Hello {name}!");

  const map = {
    en: { a: "EN {x}", onlyEn: "Fallback {y}" },
    hi: { a: "HI {x}" }
  };
  assert.equal(VanaTranslate.translate(map, "hi", "a", { x: "42" }), "HI 42");
  assert.equal(VanaTranslate.translate(map, "hi", "onlyEn", { y: null }), "Fallback ");
  assert.equal(VanaTranslate.translate(map, "mr", "missing.key", null, "Custom Fallback"), "Custom Fallback");
  assert.equal(VanaTranslate.translate(map, "mr", "missing.key"), "missing.key");
});

test("VanaFormat uses Latin digits (-u-nu-latn) and 24h clock across en-IN, hi-IN, mr-IN", () => {
  assert.equal(VanaFormat.formatNumber(null, "hi-IN"), null);
  assert.equal(VanaFormat.formatNumber(undefined, "mr-IN"), null);
  assert.equal(VanaFormat.formatNumber(true, "en-IN"), null);
  assert.equal(VanaFormat.formatNumber("", "en-IN"), null);

  for (const loc of ["en-IN", "hi-IN", "mr-IN"]) {
    const numStr = VanaFormat.formatNumber(50858.53, loc);
    assert.ok(numStr && /[0-9]/.test(numStr), `Expected Latin digits for ${loc}, got ${numStr}`);
    assert.ok(!/[\u0966-\u096F]/.test(numStr), `Unexpected Devanagari digits in ${loc}: ${numStr}`);

    const sampleIso = "2026-08-25T15:08:09Z";
    const dt = VanaFormat.formatDateTime(sampleIso, loc, { timeZone: "UTC" });
    assert.ok(dt.includes("15:08"), `Expected 24-hour 15:08 in ${loc}, got ${dt}`);
    assert.ok(!/[\u0966-\u096F]/.test(dt), `Unexpected Devanagari digits in date for ${loc}: ${dt}`);
  }
});

test("en, hi, and mr dictionaries share exact key parity and non-empty strings", () => {
  const enKeys = Object.keys(enStrings).sort();
  const hiKeys = Object.keys(hiStrings).sort();
  const mrKeys = Object.keys(mrStrings).sort();

  assert.deepEqual(hiKeys, enKeys, "hi.js keys must match en.js keys");
  assert.deepEqual(mrKeys, enKeys, "mr.js keys must match en.js keys");

  for (const k of enKeys) {
    assert.equal(typeof enStrings[k], "string");
    assert.ok(enStrings[k].length > 0, `Empty en string for ${k}`);
    assert.ok(hiStrings[k].length > 0, `Empty hi string for ${k}`);
    assert.ok(mrStrings[k].length > 0, `Empty mr string for ${k}`);
  }
});

test("VanaI18n switches language, interpolates messages, and notifies listeners", () => {
  const events = [];
  const unsub = VanaI18n.onChange((lang, meta) => {
    events.push({ lang, locale: meta.locale });
  });

  VanaI18n.setLanguage("hi");
  assert.equal(VanaI18n.getLanguage(), "hi");
  assert.equal(VanaI18n.getLocale(), "hi-IN");
  assert.equal(VanaI18n.t("nav.dashboard"), hiStrings["nav.dashboard"]);

  VanaI18n.setLanguage("mr");
  assert.equal(VanaI18n.getLanguage(), "mr");
  assert.equal(VanaI18n.getLocale(), "mr-IN");
  assert.equal(VanaI18n.t("header.servicesReachable", { online: 2, total: 3 }), "3 पैकी 2 सेवा उपलब्ध");

  // Invalid language normalizes cleanly to 'en'
  VanaI18n.setLanguage("zz");
  assert.equal(VanaI18n.getLanguage(), "en");
  assert.equal(VanaI18n.getLocale(), "en-IN");

  unsub();
  VanaI18n.setLanguage("hi");
  assert.equal(events.length, 3);
  VanaI18n.setLanguage("en");
});

test("VanaPhraseTranslator covers all phrases for hi and mr and preserves en", () => {
  const entries = Object.entries(VanaPhraseTranslator.PHRASES);
  assert.ok(entries.length > 100);
  for (const [enText, pair] of entries) {
    assert.ok(Array.isArray(pair) && pair.length === 2, `Invalid pair for ${enText}`);
    assert.ok(typeof pair[0] === "string" && pair[0].length > 0, `Empty hi for ${enText}`);
    assert.ok(typeof pair[1] === "string" && pair[1].length > 0, `Empty mr for ${enText}`);
  }
  assert.equal(VanaPhraseTranslator.translateText("Environmental Monitoring", "hi"), "पर्यावरण निगरानी");
  assert.equal(VanaPhraseTranslator.translateText("Environmental Monitoring", "mr"), "पर्यावरणीय निरीक्षण");
  assert.equal(VanaPhraseTranslator.translateText("Environmental Monitoring", "en"), "Environmental Monitoring");
  assert.equal(VanaPhraseTranslator.translateText("6 Monitored", "mr"), "6 देखरेखीत");
  assert.equal(VanaPhraseTranslator.translateText("May 2026", "mr"), "मे 2026");
});
