"""
tts/engine.py — Vaani Sovereign Voice Synthesis Engine (Vanni-TTS)
Provides tiered local offline speech synthesis:
  - Tier 1: Coqui XTTS v2 (multilingual voice cloning)
  - Tier 2: Kokoro ONNX (CPU English/ES/FR/JA)
  - Tier 2.5: Meta MMS-TTS VITS (Hindi, Marathi, Arabic via transformers)
  - Tier 3: pyttsx3 / Windows System.Speech SAPI fallback
"""

import os
import sys
import wave
import uuid
import shutil
import logging
import subprocess
from typing import Tuple, Optional, List

UNSUPPORTED_LANGUAGE_PREFIX = "Unsupported language"
NO_ENGINE_PREFIX = "No native offline TTS engines available"
PYTTSX3_VERIFIED_LANGUAGES = ("en",)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VaaniVoiceEngine")

COQUI_AVAILABLE = False
try:
    import torch
    from TTS.api import TTS
    COQUI_AVAILABLE = True
except ImportError:
    try:
        import torch  # noqa: F401
    except ImportError:
        torch = None

KOKORO_AVAILABLE = False
try:
    from kokoro_onnx import Kokoro
    import soundfile as sf
    KOKORO_AVAILABLE = True
except ImportError:
    pass

VITS_AVAILABLE = False
try:
    import torch
    import soundfile as sf
    from transformers import VitsModel, AutoTokenizer
    VITS_AVAILABLE = True
except ImportError:
    pass

PYTTSX3_AVAILABLE = False
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    pass

WIN_SAPI_AVAILABLE = sys.platform == "win32"
ESPEAK_BIN = shutil.which("espeak-ng") or shutil.which("espeak")
ESPEAK_AVAILABLE = bool(ESPEAK_BIN)


def _normalize_lang_code(raw: str) -> str:
    if not raw:
        return ""
    return raw.strip().lower().replace("_", "-").split("-")[0]


def _finalize_wav_output(output_path: str) -> Tuple[Optional[str], Optional[str]]:
    if not output_path or not os.path.exists(output_path):
        return None, "Synthesized WAV file missing."
    try:
        with wave.open(output_path, "rb") as wf:
            if wf.getnframes() <= 0:
                return None, "Synthesized WAV contains zero audio frames."
        return output_path, None
    except Exception as exc:
        return None, f"Invalid WAV artifact: {exc}"


class VaaniVoiceEngine:
    def __init__(self, xtts_model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        self.xtts_model_name = xtts_model_name
        has_cuda = bool(torch is not None and torch.cuda.is_available()) if "torch" in globals() and torch is not None else False
        self.device = "cuda" if has_cuda else "cpu"
        self.xtts_model = None
        self.kokoro = None
        self.vits_models = {}
        self.vits_tokenizers = {}

        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.reference_dir = os.path.join(base_dir, "voice_samples")
        self.weights_dir = os.path.join(base_dir, "weights")
        self.output_dir = os.path.join(base_dir, "audio_samples")
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.reference_dir, exist_ok=True)

        os.environ["COQUI_TOS_AGREED"] = "1"
        self._init_kokoro()
        self._init_xtts()

    def _init_xtts(self):
        if not COQUI_AVAILABLE:
            return
        try:
            self.xtts_model = TTS(self.xtts_model_name).to(self.device)
        except Exception as e:
            logger.warning(f"XTTS v2 unavailable: {e}")
            self.xtts_model = None

    def _init_kokoro(self):
        if not KOKORO_AVAILABLE:
            return
        model_path = os.path.join(self.weights_dir, "model.onnx")
        voices_path = os.path.join(self.weights_dir, "voices.bin")
        if not os.path.exists(model_path) or not os.path.exists(voices_path):
            return
        try:
            self.kokoro = Kokoro(model_path, voices_path)
        except Exception as e:
            logger.warning(f"Kokoro ONNX unavailable: {e}")
            self.kokoro = None

    def generate_voice(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> Tuple[Optional[str], Optional[str]]:
        if not text or not text.strip():
            return None, "Empty text provided"

        lang = _normalize_lang_code(language) or "en"
        kokoro_lang = {
            "en": "en-us",
            "fr": "fr-fr",
            "es": "es-es",
            "ja": "ja-jp",
        }.get(lang, "en-us")

        # Tier 1: XTTS v2
        if self.xtts_model is not None:
            try:
                ref_path = os.path.join(self.reference_dir, "reference.wav")
                if not os.path.exists(ref_path):
                    refs = [f for f in os.listdir(self.reference_dir) if f.endswith(".wav")]
                    ref_path = os.path.join(self.reference_dir, refs[0]) if refs else None
                if ref_path:
                    output_path = os.path.join(self.output_dir, f"xtts_{uuid.uuid4()}.wav")
                    self.xtts_model.tts_to_file(text=text, speaker_wav=ref_path, language=lang, file_path=output_path)
                    return _finalize_wav_output(output_path)
            except Exception as e:
                logger.warning(f"Tier 1 XTTS v2 failed: {e}")

        # Tier 2: Kokoro ONNX
        if self.kokoro is not None and lang in ("en", "es", "fr", "ja"):
            try:
                output_path = os.path.join(self.output_dir, f"kokoro_{uuid.uuid4()}.wav")
                samples, sample_rate = self.kokoro.create(text=text, voice="af_bella", speed=1.0, lang=kokoro_lang)
                sf.write(output_path, samples, sample_rate)
                return _finalize_wav_output(output_path)
            except Exception as e:
                logger.warning(f"Tier 2 Kokoro ONNX failed: {e}")

        # Tier 2.5: Meta MMS-TTS VITS (Hindi + Marathi + Arabic)
        if VITS_AVAILABLE and lang in ("hi", "hin", "mr", "mar", "ar", "ara"):
            try:
                model_mapping = {
                    "hi": "facebook/mms-tts-hin",
                    "hin": "facebook/mms-tts-hin",
                    "mr": "facebook/mms-tts-mar",
                    "mar": "facebook/mms-tts-mar",
                    "ar": "facebook/mms-tts-ara",
                    "ara": "facebook/mms-tts-ara",
                }
                model_id = model_mapping.get(lang)
                if model_id:
                    output_path = os.path.join(self.output_dir, f"mms_{uuid.uuid4()}.wav")
                    if lang not in self.vits_models:
                        self.vits_models[lang] = VitsModel.from_pretrained(model_id)
                        self.vits_tokenizers[lang] = AutoTokenizer.from_pretrained(model_id)
                    model = self.vits_models[lang]
                    tokenizer = self.vits_tokenizers[lang]
                    inputs = tokenizer(text, return_tensors="pt")
                    with torch.no_grad():
                        output = model(**inputs).waveform
                    waveform = output.squeeze().cpu().numpy()
                    sf.write(output_path, waveform, model.config.sampling_rate)
                    return _finalize_wav_output(output_path)
            except Exception as e:
                logger.warning(f"Tier 2.5 MMS-TTS failed: {e}")

        # Tier 3: pyttsx3
        if PYTTSX3_AVAILABLE:
            if lang not in PYTTSX3_VERIFIED_LANGUAGES:
                return None, f"{UNSUPPORTED_LANGUAGE_PREFIX} '{language}': no compatible verified offline voice available"
            try:
                output_path = os.path.join(self.output_dir, f"sys_{uuid.uuid4()}.wav")
                engine = pyttsx3.init()
                engine.setProperty("rate", 150)
                engine.save_to_file(text, output_path)
                engine.runAndWait()
                del engine
                return _finalize_wav_output(output_path)
            except Exception as e:
                logger.warning(f"Tier 3 pyttsx3 failed: {e}")

        # Tier 3b: Windows Native SAPI System.Speech (zero external pip deps)
        if WIN_SAPI_AVAILABLE:
            try:
                output_path = os.path.join(self.output_dir, f"sapi_{uuid.uuid4()}.wav")
                ps_script = (
                    "Add-Type -AssemblyName System.Speech; "
                    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                    "$voices = $s.GetInstalledVoices(); "
                    f"$match = $voices | Where-Object {{ $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq '{lang}' }} | Select-Object -First 1; "
                    f"if (-not $match) {{ if ('{lang}' -ne 'en') {{ exit 42 }} }}; "
                    "if ($match) { $s.SelectVoice($match.VoiceInfo.Name) }; "
                    "$s.SetOutputToWaveFile($env:VAANI_WAV_OUT); "
                    "$s.Speak($env:VAANI_TTS_TEXT); "
                    "$s.Dispose();"
                )
                env = os.environ.copy()
                env["VAANI_WAV_OUT"] = output_path
                env["VAANI_TTS_TEXT"] = text
                proc = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", ps_script],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=15,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                if proc.returncode == 42 and not ESPEAK_AVAILABLE:
                    return None, f"{UNSUPPORTED_LANGUAGE_PREFIX} '{language}': no compatible Windows SAPI voice installed"
                if proc.returncode == 0:
                    return _finalize_wav_output(output_path)
                if proc.returncode != 42:
                    logger.warning(f"Windows SAPI synthesis exited with {proc.returncode}: {proc.stderr.strip()}")
            except Exception as e:
                logger.warning(f"Windows SAPI fallback failed: {e}")

        # Tier 3c: eSpeak-NG / eSpeak CLI (cross-platform offline fallback incl. Linux/Docker)
        if ESPEAK_AVAILABLE and ESPEAK_BIN:
            espeak_voice = {
                "en": "en",
                "hi": "hi",
                "mr": "mr",
                "es": "es",
                "fr": "fr",
                "ar": "ar",
            }.get(lang)
            if not espeak_voice:
                return None, f"{UNSUPPORTED_LANGUAGE_PREFIX} '{language}': unsupported by offline eSpeak voice catalog"
            try:
                output_path = os.path.join(self.output_dir, f"espeak_{uuid.uuid4()}.wav")
                proc = subprocess.run(
                    [ESPEAK_BIN, "-v", espeak_voice, "-w", output_path, text],
                    capture_output=True,
                    text=True,
                    timeout=15,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                if proc.returncode == 0:
                    return _finalize_wav_output(output_path)
                logger.warning(f"eSpeak synthesis exited with {proc.returncode}: {proc.stderr.strip()}")
            except Exception as e:
                logger.warning(f"eSpeak fallback failed: {e}")

        return None, f"{NO_ENGINE_PREFIX}."

    def get_available_languages(self) -> List[str]:
        langs: List[str] = []

        def _add(code: str):
            norm = _normalize_lang_code(code)
            if norm and norm not in langs:
                langs.append(norm)

        if self.xtts_model is not None:
            for c in getattr(self.xtts_model, "languages", None) or []:
                _add(c)
        if self.kokoro is not None:
            for c in ("en", "es", "fr", "ja"):
                _add(c)
        if VITS_AVAILABLE:
            for c in ("hi", "mr", "ar"):
                _add(c)
        if PYTTSX3_AVAILABLE or WIN_SAPI_AVAILABLE:
            _add("en")
        if ESPEAK_AVAILABLE:
            for c in ("en", "hi", "mr", "es", "fr", "ar"):
                _add(c)
        return langs


_ENGINE_SINGLETON: Optional[VaaniVoiceEngine] = None


def get_engine() -> VaaniVoiceEngine:
    global _ENGINE_SINGLETON
    if _ENGINE_SINGLETON is None:
        _ENGINE_SINGLETON = VaaniVoiceEngine()
    return _ENGINE_SINGLETON


def generate_voice(text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> Tuple[Optional[str], Optional[str]]:
    return get_engine().generate_voice(text=text, language=language, voice_profile=voice_profile)
