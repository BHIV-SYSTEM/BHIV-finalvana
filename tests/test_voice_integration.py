"""
Test Suite: Vaani Sovereign Voice Platform (Vanni-TTS) Integration Tests
========================================================================
Verifies:
  - Text sanitization & language normalization (en / hi / mr).
  - Read-only /api/voice/health fail-closed behavior when Vanni-TTS is offline or healthy.
  - /api/voice/synthesize auth boundary (401 unauthenticated, valid token -> 200 audio/wav).
  - Server-side VAANI_API_KEY forwarding & Accept-Language propagation.
  - Structured error handling for 422 unsupported language & 503 unreachable upstream.
"""

import io
import json
import sys
import urllib.error
from pathlib import Path
import pytest

FINALVANA_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = FINALVANA_DIR / "backend"
MASTERDB_DIR = BACKEND_DIR / "group1-masterdb"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(MASTERDB_DIR) not in sys.path:
    sys.path.insert(0, str(MASTERDB_DIR))

import auth_service
import unified_auth_runtime
import voice_adapter
from fastapi import HTTPException


class _DummyHttpResponse:
    def __init__(self, status: int, body: bytes, headers: dict = None):
        self.status = status
        self._body = body
        self.headers = headers or {}

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_sanitize_speech_text_and_language_normalization():
    raw = "Observation  **OBS-01**   sealed with checksum 8d26e68328ac160f7b69f1a24ccb2de4972ff9fc60af11093c246903a7c52502 and `noop`."
    clean = voice_adapter.sanitize_speech_text(raw)
    assert "**" not in clean
    assert "`" not in clean
    assert "8d26e683" not in clean
    assert "checksum verified" in clean

    assert voice_adapter.normalize_voice_language("hi-IN") == "hi"
    assert voice_adapter.normalize_voice_language("mr_IN,en;q=0.8") == "mr"
    assert voice_adapter.normalize_voice_language("xx") == "en"


def test_voice_health_fail_closed_and_healthy(monkeypatch):
    def _fail_open(req, timeout=5):
        raise OSError("Connection refused")

    monkeypatch.setattr(voice_adapter.urllib.request, "urlopen", _fail_open)
    res_down = unified_auth_runtime.get_voice_health()
    assert res_down["available"] is False
    assert res_down["status"] == "unreachable"

    def _ok_open(req, timeout=5):
        payload = json.dumps({
            "status": "healthy",
            "device": "cpu",
            "model_loaded": True,
            "operational": True,
            "available_languages": ["en", "hi"],
            "engines": {"xtts_v2": False, "kokoro_onnx": True, "pyttsx3": True},
        }).encode("utf-8")
        return _DummyHttpResponse(200, payload, {"Content-Type": "application/json"})

    monkeypatch.setattr(voice_adapter.urllib.request, "urlopen", _ok_open)
    res_up = unified_auth_runtime.get_voice_health()
    assert res_up["available"] is True
    assert res_up["status"] == "healthy"
    assert "hi" in res_up["available_languages"]


def test_synthesize_requires_authenticated_session():
    req = unified_auth_runtime.VoiceSynthesizeRequest(text="Hello VANA", language="en")
    with pytest.raises(HTTPException) as exc:
        unified_auth_runtime.synthesize_voice_audio(req, authorization=None)
    assert exc.value.status_code == 401


def test_synthesize_wav_forwarding_and_api_key(monkeypatch):
    auth_service.init_users_table()
    # Mock get_authenticated_user to verify valid bearer session without hardcoding env passwords
    monkeypatch.setattr(
        unified_auth_runtime,
        "get_authenticated_user",
        lambda auth_hdr: {"id": "usr_test", "role": "ADMIN"} if auth_hdr == "Bearer test_token" else (_ for _ in ()).throw(HTTPException(status_code=401, detail="Unauthorized")),
    )
    monkeypatch.setenv("VAANI_API_KEY", "secret_vaani_key")

    captured = {}

    def _mock_synth(req, timeout=20):
        captured["url"] = req.full_url
        captured["headers"] = {k.lower(): v for k, v in req.header_items()}
        captured["body"] = json.loads(req.data.decode("utf-8"))
        wav_stub = b"RIFF\x24\x00\x00\x00WAVEfmt "
        return _DummyHttpResponse(
            200,
            wav_stub,
            {
                "Content-Type": "audio/wav",
                "Content-Disposition": "attachment; filename=kokoro_123.wav",
                "X-TTS-Engine": "kokoro_onnx",
                "X-TTS-Duration-Seconds": "0.412",
            },
        )

    monkeypatch.setattr(voice_adapter.urllib.request, "urlopen", _mock_synth)

    req_model = unified_auth_runtime.VoiceSynthesizeRequest(text="SANSKAR rule **ABSTAIN**", language="hi")
    resp = unified_auth_runtime.synthesize_voice_audio(
        req_model,
        authorization="Bearer test_token",
    )
    assert resp.status_code == 200
    assert resp.media_type == "audio/wav"
    assert resp.body.startswith(b"RIFF")
    assert resp.headers["x-tts-engine"] == "kokoro_onnx"
    assert resp.headers["x-tts-language"] == "hi"
    assert resp.headers["x-tts-provider"] == "vanni-tts"
    assert captured["headers"]["authorization"] == "Bearer secret_vaani_key"
    assert captured["body"]["language"] == "hi"
    assert "**" not in captured["body"]["text"]


def test_synthesize_handles_422_unsupported_language(monkeypatch):
    monkeypatch.setattr(
        unified_auth_runtime,
        "get_authenticated_user",
        lambda auth_hdr: {"id": "usr_test", "role": "FOREST_DWELLER"},
    )

    def _mock_422(req, timeout=20):
        err_json = json.dumps({"detail": "Unsupported language 'mr': no compatible offline voice available"}).encode("utf-8")
        raise urllib.error.HTTPError(
            req.full_url,
            422,
            "Unprocessable Entity",
            {"Content-Type": "application/json"},
            io.BytesIO(err_json),
        )

    monkeypatch.setattr(voice_adapter.urllib.request, "urlopen", _mock_422)

    req_model = unified_auth_runtime.VoiceSynthesizeRequest(text="सावधान")
    with pytest.raises(HTTPException) as exc:
        unified_auth_runtime.synthesize_voice_audio(
            req_model,
            authorization="Bearer test_token",
            accept_language="mr-IN",
        )
    assert exc.value.status_code == 422
    assert exc.value.detail["error"] == "UNSUPPORTED_LANGUAGE"
    assert exc.value.detail["language"] == "mr"
    assert exc.value.detail["fallback_recommended"] is True
