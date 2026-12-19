"""
VANA Voice Adapter — Integration Bridge to Vaani Sovereign Voice Platform (Vanni-TTS)
======================================================================================
Connects VANA read-only presentation & multilingual guidance surfaces to the
Vanni-TTS Sentinel gateway (`sentinel/main.py`, default :8016).

Doctrine & Security Guarantees:
  - Read-only synthesis: never writes to MasterDB or triggers actuation/dispatch.
  - VAANI_API_KEY stays strictly server-side (never returned or exposed to clients).
  - Fail-closed error reporting: upstream outages / timeouts / unsupported languages
    return structured errors cleanly without crashing VANA runtimes.
"""

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_VAANI_URL = "http://127.0.0.1:8016"
DEFAULT_VOICE_PROFILE = "vaani_teacher"
MAX_SYNTHESIS_CHARS = 5000


def _env_bool(name: str, default: bool = True) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def get_vaani_base_url() -> str:
    return (os.getenv("VAANI_TTS_URL") or DEFAULT_VAANI_URL).strip().rstrip("/")


def get_vaani_timeout_seconds() -> float:
    raw = os.getenv("VAANI_TTS_TIMEOUT_S", "20.0")
    try:
        val = float(raw)
        return max(1.0, min(val, 60.0))
    except Exception:
        return 20.0


def normalize_voice_language(lang: Optional[str]) -> str:
    """Normalize explicit code or Accept-Language value to 'en', 'hi', 'mr', or 'gu'."""
    if not isinstance(lang, str):
        return "en"
    raw = lang.strip().lower()
    if not raw:
        return "en"
    for part in raw.split(","):
        primary = part.split(";")[0].strip().replace("_", "-").split("-")[0]
        if primary in ("en", "hi", "mr", "gu"):
            return primary
    return "en"


def sanitize_speech_text(text: str, max_chars: int = 4500) -> str:
    """
    Prepare dashboard/agent narrative text for natural TTS synthesis:
      - Strips markdown emphasis & inline backticks.
      - Replaces long SHA-256 hex checksums / UUID blobs with concise readable labels.
      - Collapses whitespace and clamps cleanly within Vanni-TTS's 5000-char limit.
    """
    if not isinstance(text, str):
        return ""
    cleaned = text.replace("`", "").replace("**", "").replace("__", "")
    # Replace long 32+ char hex digests with short spoken phrase
    cleaned = re.sub(r"\b[0-9a-fA-F]{32,64}\b", "checksum verified", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_chars:
        cleaned = cleaned[: max_chars - 3].rstrip() + "..."
    return cleaned


@dataclass
class VoiceSynthesisError(Exception):
    status_code: int
    code: str
    detail: str
    fallback_recommended: bool = True


def _build_auth_headers(extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    headers = {"User-Agent": "VANA-Voice-Adapter/1.0"}
    api_key = (os.getenv("VAANI_API_KEY") or "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if extra:
        headers.update(extra)
    return headers


def check_voice_health() -> Dict[str, Any]:
    """Probe Vanni-TTS `/health` endpoint safely without throwing."""
    enabled = _env_bool("VAANI_VOICE_ENABLED", True)
    base_url = get_vaani_base_url()
    if not enabled:
        return {
            "enabled": False,
            "available": False,
            "status": "disabled",
            "service_url": base_url,
            "engines": {},
            "available_languages": [],
        }

    req = urllib.request.Request(
        f"{base_url}/health",
        headers=_build_auth_headers({"Accept": "application/json"}),
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=min(5.0, get_vaani_timeout_seconds())) as resp:
            payload = json.loads(resp.read().decode("utf-8") or "{}")
            langs = payload.get("available_languages", [])
            return {
                "enabled": True,
                "available": bool(payload.get("operational", payload.get("status") == "healthy")),
                "status": payload.get("status", "unknown"),
                "device": payload.get("device", "unknown"),
                "model_loaded": bool(payload.get("model_loaded", False)),
                "engines": payload.get("engines", {}),
                "available_languages": langs,
                "gujarati_tts_supported": "gu" in [str(l).lower() for l in langs],
                "stt_status": "NOT_IMPLEMENTED",
                "service_url": base_url,
            }
    except urllib.error.HTTPError as exc:
        return {
            "enabled": True,
            "available": False,
            "status": "error",
            "http_status": exc.code,
            "error": f"Upstream Vanni-TTS returned HTTP {exc.code}",
            "service_url": base_url,
            "engines": {},
            "available_languages": [],
        }
    except Exception as exc:
        return {
            "enabled": True,
            "available": False,
            "status": "unreachable",
            "error": str(exc),
            "service_url": base_url,
            "engines": {},
            "available_languages": [],
        }


def list_voices() -> Dict[str, Any]:
    """Query Vanni-TTS `/v1/tts/voices` catalog, failing closed if unavailable."""
    if not _env_bool("VAANI_VOICE_ENABLED", True):
        raise VoiceSynthesisError(503, "VOICE_DISABLED", "Vanni-TTS voice integration is disabled.")

    base_url = get_vaani_base_url()
    req = urllib.request.Request(
        f"{base_url}/v1/tts/voices",
        headers=_build_auth_headers({"Accept": "application/json"}),
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=min(5.0, get_vaani_timeout_seconds())) as resp:
            return json.loads(resp.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise VoiceSynthesisError(exc.code, "UPSTREAM_HTTP_ERROR", body or f"HTTP {exc.code}")
    except Exception as exc:
        raise VoiceSynthesisError(503, "VAANI_UNREACHABLE", f"Unable to reach Vanni-TTS voices catalog: {exc}")


def synthesize_speech(
    text: str,
    language: str = "en",
    voice_profile: Optional[str] = None,
    traceparent: Optional[str] = None,
) -> Tuple[bytes, Dict[str, str]]:
    """
    Request WAV speech synthesis from Vanni-TTS `/v1/tts/synthesize`.
    Returns `(wav_bytes, metadata_headers)` or raises `VoiceSynthesisError`.
    """
    if not _env_bool("VAANI_VOICE_ENABLED", True):
        raise VoiceSynthesisError(503, "VOICE_DISABLED", "Vanni-TTS voice integration is disabled.")

    clean_text = sanitize_speech_text(text)
    if not clean_text:
        raise VoiceSynthesisError(400, "EMPTY_TEXT", "Text to synthesize cannot be empty.", fallback_recommended=False)
    if len(clean_text) > MAX_SYNTHESIS_CHARS:
        raise VoiceSynthesisError(400, "TEXT_TOO_LONG", "Text exceeds 5000 character maximum limit.", fallback_recommended=False)

    resolved_lang = normalize_voice_language(language)
    profile = (voice_profile or os.getenv("VAANI_DEFAULT_VOICE") or DEFAULT_VOICE_PROFILE).strip()
    base_url = get_vaani_base_url()

    payload = json.dumps({
        "text": clean_text,
        "language": resolved_lang,
        "voice_profile": profile,
    }).encode("utf-8")

    extra_headers = {
        "Content-Type": "application/json",
        "Accept": "audio/wav",
    }
    if isinstance(traceparent, str) and traceparent.strip():
        extra_headers["traceparent"] = traceparent.strip()

    req = urllib.request.Request(
        f"{base_url}/v1/tts/synthesize",
        data=payload,
        headers=_build_auth_headers(extra_headers),
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=get_vaani_timeout_seconds()) as resp:
            audio_bytes = resp.read()
            if not audio_bytes:
                raise VoiceSynthesisError(502, "EMPTY_AUDIO", "Vanni-TTS returned empty audio payload.")

            # Normalize MMS engine header if Sentinel matched mms_*.wav to pyttsx3 fallback
            engine_hdr = resp.headers.get("X-TTS-Engine", "vaani")
            disposition = resp.headers.get("Content-Disposition", "")
            if "mms_" in disposition and engine_hdr == "pyttsx3":
                engine_hdr = "mms_tts"

            meta = {
                "X-TTS-Engine": engine_hdr,
                "X-TTS-Duration-Seconds": resp.headers.get("X-TTS-Duration-Seconds", "0.000"),
                "X-TTS-Language": resolved_lang,
                "X-TTS-Provider": "vanni-tts",
            }
            return audio_bytes, meta
    except VoiceSynthesisError:
        raise
    except urllib.error.HTTPError as exc:
        err_detail = exc.read().decode("utf-8", errors="ignore")
        try:
            parsed = json.loads(err_detail)
            detail_msg = parsed.get("detail") or err_detail
        except Exception:
            detail_msg = err_detail or f"Vanni-TTS returned HTTP {exc.code}"

        if exc.code == 422:
            raise VoiceSynthesisError(422, "UNSUPPORTED_LANGUAGE", detail_msg, fallback_recommended=True)
        if exc.code in (401, 403):
            raise VoiceSynthesisError(502, "VAANI_AUTH_ERROR", "Upstream Vanni-TTS authentication rejected configured VAANI_API_KEY.", fallback_recommended=True)
        if exc.code == 503:
            raise VoiceSynthesisError(503, "VAANI_ENGINE_UNAVAILABLE", detail_msg, fallback_recommended=True)
        raise VoiceSynthesisError(502, "VAANI_UPSTREAM_ERROR", detail_msg, fallback_recommended=True)
    except TimeoutError as exc:
        raise VoiceSynthesisError(504, "VAANI_TIMEOUT", f"Vanni-TTS synthesis timed out: {exc}", fallback_recommended=True)
    except Exception as exc:
        raise VoiceSynthesisError(503, "VAANI_UNREACHABLE", f"Vanni-TTS service unreachable: {exc}", fallback_recommended=True)


def check_stt_health() -> Dict[str, Any]:
    """
    Honest Speech-to-Text (STT) readiness probe.
    Vanni-TTS V1 returns HTTP 501 for /v1/stt/transcribe; no ASR/Whisper engine is deployed yet.
    """
    base_url = (os.getenv("VAANI_STT_URL") or get_vaani_base_url()).strip().rstrip("/")
    stt_enabled = _env_bool("VAANI_STT_ENABLED", False)
    if not stt_enabled:
        return {
            "enabled": False,
            "available": False,
            "status": "NOT_IMPLEMENTED",
            "supported_languages_target": ["en", "hi", "mr", "gu"],
            "service_url": base_url,
            "blocker_reason": (
                "STT transcription is drafted in backend/vanni_tts/sentinel/main.py "
                "but returns HTTP 501 Not Implemented (no Whisper/ASR engine configured)."
            ),
        }
    return {
        "enabled": True,
        "available": False,
        "status": "PENDING_LIVE_PROBE",
        "supported_languages_target": ["en", "hi", "mr", "gu"],
        "service_url": base_url,
        "blocker_reason": "External STT endpoint configured; live verification required.",
    }


def transcribe_speech(
    audio_bytes: bytes,
    language: str = "en",
    content_type: str = "audio/wav",
    traceparent: Optional[str] = None,
) -> Dict[str, Any]:
    """
    STT bridge calling configured VAANI_STT_URL or Vanni-TTS /v1/stt/transcribe.
    Strictly fail-closed: raises VoiceSynthesisError(501/503) rather than fabricating transcripts.
    """
    resolved_lang = normalize_voice_language(language)
    if not audio_bytes:
        raise VoiceSynthesisError(400, "EMPTY_AUDIO_INPUT", "Audio payload cannot be empty.", fallback_recommended=False)

    base_url = (os.getenv("VAANI_STT_URL") or get_vaani_base_url()).strip().rstrip("/")
    extra_headers = {"Content-Type": content_type or "audio/wav", "Accept": "application/json"}
    if isinstance(traceparent, str) and traceparent.strip():
        extra_headers["traceparent"] = traceparent.strip()

    req = urllib.request.Request(
        f"{base_url}/v1/stt/transcribe?language={resolved_lang}",
        data=audio_bytes,
        headers=_build_auth_headers(extra_headers),
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=get_vaani_timeout_seconds()) as resp:
            return json.loads(resp.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        if exc.code == 501:
            raise VoiceSynthesisError(
                501,
                "STT_NOT_IMPLEMENTED",
                body or "Speech-to-Text endpoint is not implemented yet in Vaani V1.",
                fallback_recommended=True,
            )
        raise VoiceSynthesisError(exc.code, "STT_UPSTREAM_ERROR", body or f"STT returned HTTP {exc.code}", fallback_recommended=True)
    except Exception as exc:
        raise VoiceSynthesisError(
            501 if not _env_bool("VAANI_STT_ENABLED", False) else 503,
            "STT_NOT_IMPLEMENTED" if not _env_bool("VAANI_STT_ENABLED", False) else "STT_UNREACHABLE",
            f"STT engine unavailable/not implemented ({base_url}/v1/stt/transcribe): {exc}",
            fallback_recommended=True,
        )
