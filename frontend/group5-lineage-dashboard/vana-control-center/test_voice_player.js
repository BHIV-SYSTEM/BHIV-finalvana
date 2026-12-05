const test = require("node:test");
const assert = require("node:assert/strict");

// Set up lightweight browser stubs before loading voice-player.js
let mockLang = "hi";
const fetchCalls = [];
let mockFetchImpl = null;

globalThis.VanaI18n = {
  getLanguage: () => mockLang,
  getLocale: () => (mockLang === "hi" ? "hi-IN" : mockLang === "mr" ? "mr-IN" : "en-IN"),
  t: (k, _, f) => f || k,
  onChange: () => () => {}
};
globalThis.VANA_AUTH = {
  getAccessToken: () => "vana_jwt_123"
};
globalThis.VANA_CONFIG = {
  VOICE_HEALTH: "/proxy/g4/api/voice/health",
  VOICE_SYNTHESIZE: "/proxy/g4/api/voice/synthesize"
};
globalThis.URL = {
  createObjectURL: (blob) => `blob:mock/${blob.size}`,
  revokeObjectURL: () => {}
};
globalThis.fetch = async (url, opts) => {
  fetchCalls.push({ url, opts });
  return mockFetchImpl(url, opts);
};

const VanaVoice = require("./voice/voice-player");

test("sanitizeSpeechText removes markdown and long hex hashes", () => {
  const clean = VanaVoice.sanitizeSpeechText("Status: **ABSTAIN** on `9068c282368cb8836063ed9eace0c926281e908653ab054e4ed72ffadafc1142`");
  assert.equal(clean, "Status: ABSTAIN on checksum verified");
});

test("speak sends VanaI18n language and bearer token, then caches session audio", async () => {
  fetchCalls.length = 0;
  mockLang = "hi";
  mockFetchImpl = async () => ({
    ok: true,
    status: 200,
    headers: { get: (h) => (h === "X-TTS-Engine" ? "mms_tts" : null) },
    blob: async () => new Blob([Uint8Array.from([82, 73, 70, 70])], { type: "audio/wav" })
  });

  const events = [];
  const unsub = VanaVoice.onChange((ev) => events.push(ev.state));

  const first = await VanaVoice.speak("सावधान रहें", { tag: "assistant" });
  assert.equal(first.ok, true);
  assert.equal(first.provider, "vanni-tts");
  assert.equal(fetchCalls.length, 1);
  assert.equal(fetchCalls[0].url, "/proxy/g4/api/voice/synthesize");
  assert.equal(fetchCalls[0].opts.headers.Authorization, "Bearer vana_jwt_123");
  assert.equal(fetchCalls[0].opts.headers["Accept-Language"], "hi");
  assert.deepEqual(JSON.parse(fetchCalls[0].opts.body), {
    text: "सावधान रहें",
    language: "hi",
    voice_profile: "vaani_teacher"
  });

  // Second call with identical text+lang should reuse in-memory URL cache without extra fetch
  const second = await VanaVoice.speak("सावधान रहें", { tag: "assistant2" });
  assert.equal(second.ok, true);
  assert.equal(fetchCalls.length, 1);
  assert.ok(events.includes("loading"));

  unsub();
  VanaVoice.stop();
});

test("speak falls back gracefully on 422 unsupported language when speechSynthesis unavailable", async () => {
  fetchCalls.length = 0;
  mockLang = "mr";
  mockFetchImpl = async () => ({ ok: false, status: 422 });

  const res = await VanaVoice.speak("मराठी चाचणी", { tag: "dweller_banner" });
  assert.equal(res.ok, false);
  assert.equal(res.status, 422);
  assert.equal(VanaVoice.getState().state, "error");
  VanaVoice.stop();
});
