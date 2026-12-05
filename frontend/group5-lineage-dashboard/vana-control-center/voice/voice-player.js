/**
 * VANA Voice Player — Read-Only TTS Controller (Vaani / Vanni-TTS Integration)
 * Integrates with VANA_CONFIG.VOICE_SYNTHESIZE and VanaI18n without altering UI layout.
 */
(function (root, factory) {
  const api = factory(root);
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.VanaVoice = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function (root) {
  "use strict";

  const SESSION_URL_CACHE = new Map();
  const MAX_CACHE_ENTRIES = 24;
  const listeners = new Set();

  let state = "idle"; // "idle" | "loading" | "playing" | "error"
  let activeAudio = null;
  let activeUtterance = null;
  let abortController = null;
  let activeTag = null;

  function getActiveLanguage() {
    if (root && root.VanaI18n && typeof root.VanaI18n.getLanguage === "function") {
      return root.VanaI18n.getLanguage();
    }
    return "en";
  }

  function getActiveLocale() {
    if (root && root.VanaI18n && typeof root.VanaI18n.getLocale === "function") {
      return root.VanaI18n.getLocale();
    }
    return "en-IN";
  }

  function translateKey(key, fallback) {
    if (root && root.VanaI18n && typeof root.VanaI18n.t === "function") {
      return root.VanaI18n.t(key, null, fallback);
    }
    return fallback || key;
  }

  function notify(nextState, detail) {
    state = nextState;
    listeners.forEach(function (fn) {
      try {
        fn({ state: state, tag: activeTag, detail: detail || null });
      } catch (_) {}
    });
  }

  function sanitizeSpeechText(text, maxChars) {
    if (typeof text !== "string") return "";
    const limit = typeof maxChars === "number" ? maxChars : 4500;
    let clean = text
      .replace(/[`*_~]/g, "")
      .replace(/\b[0-9a-fA-F]{32,64}\b/g, "checksum verified")
      .replace(/\s+/g, " ")
      .trim();
    if (clean.length > limit) {
      clean = clean.slice(0, limit - 3).trim() + "...";
    }
    return clean;
  }

  function makeCacheKey(text, lang, voiceProfile) {
    return `${lang || "en"}::${voiceProfile || "vaani_teacher"}::${text}`;
  }

  function storeCacheUrl(key, url) {
    if (SESSION_URL_CACHE.has(key)) return;
    if (SESSION_URL_CACHE.size >= MAX_CACHE_ENTRIES) {
      const oldestKey = SESSION_URL_CACHE.keys().next().value;
      const oldestUrl = SESSION_URL_CACHE.get(oldestKey);
      SESSION_URL_CACHE.delete(oldestKey);
      if (oldestUrl && typeof URL !== "undefined" && URL.revokeObjectURL) {
        try { URL.revokeObjectURL(oldestUrl); } catch (_) {}
      }
    }
    SESSION_URL_CACHE.set(key, url);
  }

  function stop() {
    if (abortController) {
      try { abortController.abort(); } catch (_) {}
      abortController = null;
    }
    if (activeAudio) {
      try {
        activeAudio.pause();
        activeAudio.currentTime = 0;
        activeAudio.src = "";
      } catch (_) {}
      activeAudio = null;
    }
    if (activeUtterance && typeof root !== "undefined" && root.speechSynthesis) {
      try { root.speechSynthesis.cancel(); } catch (_) {}
      activeUtterance = null;
    }
    activeTag = null;
    if (state !== "idle") {
      notify("idle");
    }
  }

  function pickBrowserVoice(voices, targetLocale) {
    if (!Array.isArray(voices) || voices.length === 0) return null;
    const norm = String(targetLocale || "en-IN").toLowerCase();
    const shortLang = norm.split("-")[0];
    return (
      voices.find((v) => String(v.lang || "").toLowerCase() === norm) ||
      voices.find((v) => String(v.lang || "").toLowerCase().startsWith(shortLang + "-")) ||
      voices.find((v) => String(v.lang || "").toLowerCase() === shortLang) ||
      null
    );
  }

  function playBrowserSpeechFallback(text, lang) {
    if (typeof root === "undefined" || !root.speechSynthesis || typeof SpeechSynthesisUtterance === "undefined") {
      return false;
    }
    try {
      const synth = root.speechSynthesis;
      synth.cancel();
      if (typeof synth.resume === "function") {
        try { synth.resume(); } catch (_) {}
      }
      const targetLocale = lang === "mr" ? "mr-IN" : (lang === "hi" ? "hi-IN" : "en-IN");
      const utt = new SpeechSynthesisUtterance(text);
      utt.lang = targetLocale;
      const voices = typeof synth.getVoices === "function" ? synth.getVoices() : [];
      const chosen = pickBrowserVoice(voices, targetLocale);
      if (chosen) {
        utt.voice = chosen;
      }
      utt.onend = function () {
        if (activeUtterance === utt) {
          activeUtterance = null;
          activeTag = null;
          notify("idle");
        }
      };
      utt.onerror = function () {
        if (activeUtterance === utt) {
          activeUtterance = null;
          activeTag = null;
          notify("error", { provider: "browser_speech" });
          if (root && typeof root.showVanaToast === "function") {
            root.showVanaToast(translateKey("voice.unavailable", "Voice service unavailable"), "info");
          }
        }
      };
      activeUtterance = utt;
      notify("playing", { provider: "browser_speech", language: lang });
      synth.speak(utt);
      return true;
    } catch (_) {
      return false;
    }
  }

  function playBlobUrl(blobUrl, meta) {
    if (typeof Audio === "undefined") {
      return Promise.resolve({ ok: true, provider: "vanni-tts", cachedUrl: blobUrl, meta: meta || {} });
    }
    return new Promise(function (resolve) {
      const audio = new Audio(blobUrl);
      activeAudio = audio;
      audio.onended = function () {
        if (activeAudio === audio) {
          activeAudio = null;
          activeTag = null;
          notify("idle");
        }
        resolve({ ok: true, provider: "vanni-tts", meta: meta || {} });
      };
      audio.onerror = function () {
        if (activeAudio === audio) {
          activeAudio = null;
          activeTag = null;
          notify("error", { message: "Audio playback error" });
        }
        resolve({ ok: false, error: "Audio playback error" });
      };
      notify("playing", Object.assign({ provider: "vanni-tts" }, meta || {}));
      const p = audio.play();
      if (p && typeof p.catch === "function") {
        p.catch(function (err) {
          activeAudio = null;
          activeTag = null;
          notify("error", { message: err && err.message ? err.message : "Playback blocked" });
          resolve({ ok: false, error: err && err.message ? err.message : "Playback blocked" });
        });
      }
    });
  }

  async function speak(rawText, options) {
    const opts = options || {};
    const cleanText = sanitizeSpeechText(rawText);
    if (!cleanText) {
      return { ok: false, error: "Empty text" };
    }

    const wasSameTagPlaying = Boolean(opts.tag && activeTag === opts.tag && (state === "playing" || state === "loading"));
    stop();
    if (wasSameTagPlaying) {
      return { ok: true, stopped: true };
    }

    const lang = opts.language || getActiveLanguage();
    const voiceProfile = opts.voiceProfile || "vaani_teacher";
    activeTag = opts.tag || null;
    notify("loading", { language: lang });

    const cacheKey = makeCacheKey(cleanText, lang, voiceProfile);
    if (SESSION_URL_CACHE.has(cacheKey)) {
      return playBlobUrl(SESSION_URL_CACHE.get(cacheKey), { language: lang, engine: "session_cache" });
    }

    const synthUrl = (root && root.VANA_CONFIG && root.VANA_CONFIG.VOICE_SYNTHESIZE) || "/proxy/g4/api/voice/synthesize";
    const headers = {
      "Content-Type": "application/json",
      "Accept": "audio/wav",
      "Accept-Language": lang
    };
    if (root && root.VANA_AUTH && typeof root.VANA_AUTH.getAccessToken === "function") {
      const token = root.VANA_AUTH.getAccessToken();
      if (token) {
        headers["Authorization"] = "Bearer " + token;
      }
    }

    abortController = typeof AbortController !== "undefined" ? new AbortController() : null;
    try {
      const fetchFn = (root && root.fetch) || fetch;
      const res = await fetchFn(synthUrl, {
        method: "POST",
        headers: headers,
        body: JSON.stringify({
          text: cleanText,
          language: lang,
          voice_profile: voiceProfile
        }),
        signal: abortController ? abortController.signal : undefined
      });

      if (!res.ok) {
        const shouldFallback = res.status !== 400 && res.status !== 401;
        if (opts.allowBrowserFallback !== false && shouldFallback) {
          if (playBrowserSpeechFallback(cleanText, lang)) {
            return { ok: true, provider: "browser_speech", fallback: true, upstreamStatus: res.status };
          }
        }
        activeTag = null;
        notify("error", { status: res.status });
        if (root && typeof root.showVanaToast === "function") {
          root.showVanaToast(translateKey("voice.unavailable", "Voice service unavailable"), "info");
        }
        return { ok: false, status: res.status };
      }

      const blob = await res.blob();
      const url = typeof URL !== "undefined" && URL.createObjectURL ? URL.createObjectURL(blob) : "";
      if (url) {
        storeCacheUrl(cacheKey, url);
      }
      const engineHdr = res.headers && res.headers.get ? res.headers.get("X-TTS-Engine") : "vanni-tts";
      return playBlobUrl(url, { language: lang, engine: engineHdr || "vanni-tts" });
    } catch (err) {
      if (err && err.name === "AbortError") {
        return { ok: false, aborted: true };
      }
      if (opts.allowBrowserFallback !== false && playBrowserSpeechFallback(cleanText, lang)) {
        return { ok: true, provider: "browser_speech", fallback: true };
      }
      activeTag = null;
      notify("error", { message: err && err.message ? err.message : "Network error" });
      if (root && typeof root.showVanaToast === "function") {
        root.showVanaToast(translateKey("voice.unavailable", "Voice service unavailable"), "info");
      }
      return { ok: false, error: err && err.message ? err.message : "Network error" };
    } finally {
      abortController = null;
    }
  }

  async function getHealth() {
    const healthUrl = (root && root.VANA_CONFIG && root.VANA_CONFIG.VOICE_HEALTH) || "/proxy/g4/api/voice/health";
    try {
      const fetchFn = (root && root.fetch) || fetch;
      const res = await fetchFn(healthUrl, { headers: { "Accept": "application/json" } });
      return res.ok ? res.json() : { available: false, status: "error", http_status: res.status };
    } catch (err) {
      return { available: false, status: "unreachable", error: err && err.message ? err.message : String(err) };
    }
  }

  function speakAssistantDrawer() {
    if (typeof document === "undefined") return Promise.resolve({ ok: false });
    const expl = document.getElementById("astGovExplanation");
    const doctrine = document.querySelector("[data-i18n='assistant.failClosedBody']");
    const parts = [];
    if (expl && expl.textContent) parts.push(expl.textContent.trim());
    if (doctrine && doctrine.textContent) parts.push(doctrine.textContent.trim());
    return speak(parts.join(". "), { tag: "assistant" });
  }

  function speakDwellerBanner() {
    if (typeof document === "undefined") return Promise.resolve({ ok: false });
    const title = document.querySelector("#viewDwellerPortal .community-banner-title");
    const desc = document.querySelector("#viewDwellerPortal .community-banner-desc");
    const parts = [];
    if (title && title.textContent) parts.push(title.textContent.trim());
    if (desc && desc.textContent) parts.push(desc.textContent.trim());
    return speak(parts.join(". "), { tag: "dweller_banner" });
  }

  function onChange(listener) {
    if (typeof listener !== "function") return function () {};
    listeners.add(listener);
    return function () { listeners.delete(listener); };
  }

  function getState() {
    return { state: state, tag: activeTag, language: getActiveLanguage(), locale: getActiveLocale() };
  }

  // Stop active playback when UI language switches
  if (root && root.VanaI18n && typeof root.VanaI18n.onChange === "function") {
    root.VanaI18n.onChange(function () {
      stop();
    });
  }

  return {
    sanitizeSpeechText,
    speak,
    stop,
    getHealth,
    getState,
    onChange,
    speakAssistantDrawer,
    speakDwellerBanner
  };
});
