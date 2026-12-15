"""
sentinel/main.py — FastAPI Application Gateway for Vaani V1 Platform (Vanni-TTS).
Runs locally on port 8016 by default when launched alongside VANA services.
"""

import os
import sys
import time
import asyncio
import logging
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Header, Response, Depends, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tts.engine import (
    get_engine,
    generate_voice,
    UNSUPPORTED_LANGUAGE_PREFIX,
    NO_ENGINE_PREFIX,
    PYTTSX3_AVAILABLE,
    WIN_SAPI_AVAILABLE,
    VITS_AVAILABLE,
    ESPEAK_AVAILABLE,
)
from sentinel.cache import VaaniCache

cache = VaaniCache()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VaaniSentinel")

app = FastAPI(
    title="Vaani Sovereign Voice Platform API",
    description="Unified API gateway for sovereign speech synthesis and telemetry",
    version="1.0.0",
)

VAANI_API_KEY = os.getenv("VAANI_API_KEY")


async def verify_api_key(authorization: Optional[str] = Header(None)):
    if not VAANI_API_KEY:
        return
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Authorization Header")
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Authorization Header Format")
    if parts[1] != VAANI_API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API Key")


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1)
    language: str = Field(default="en")
    voice_profile: str = Field(default="vaani_teacher")


class VoiceDetail(BaseModel):
    name: str
    id: str
    languages: List[str]
    gender: str
    age: str


class VoicesResponse(BaseModel):
    voices: List[VoiceDetail]
    total: int


class LanguagesResponse(BaseModel):
    languages: List[str]


@app.get("/health")
async def health():
    engine = get_engine()
    xtts_loaded = engine.xtts_model is not None
    kokoro_loaded = engine.kokoro is not None
    available_languages = engine.get_available_languages()
    operational = bool(
        xtts_loaded or kokoro_loaded or VITS_AVAILABLE or PYTTSX3_AVAILABLE or WIN_SAPI_AVAILABLE or ESPEAK_AVAILABLE
    )
    return {
        "status": "healthy" if operational else "degraded",
        "device": engine.device,
        "model_loaded": xtts_loaded or kokoro_loaded or VITS_AVAILABLE,
        "operational": operational,
        "available_languages": available_languages,
        "engines": {
            "xtts_v2": xtts_loaded,
            "kokoro_onnx": kokoro_loaded,
            "mms_tts": VITS_AVAILABLE,
            "pyttsx3": PYTTSX3_AVAILABLE,
            "windows_sapi": WIN_SAPI_AVAILABLE,
            "espeak": ESPEAK_AVAILABLE,
        },
    }


@app.post("/v1/tts/synthesize", response_class=Response, dependencies=[Depends(verify_api_key)])
async def tts_synthesize(request: TTSRequest):
    if len(request.text) > 5000:
        raise HTTPException(status_code=400, detail="Text length exceeds 5000 character maximum limit.")

    cached_exists, output_path = cache.lookup(
        text=request.text,
        language=request.language,
        voice_profile=request.voice_profile,
    )
    duration = 0.0
    engine_used = "cache"

    if not cached_exists:
        start_time = time.time()
        output_path, error = await asyncio.to_thread(
            generate_voice,
            text=request.text,
            language=request.language,
            voice_profile=request.voice_profile,
        )
        duration = time.time() - start_time

        if error or not output_path:
            if error and error.startswith(NO_ENGINE_PREFIX):
                raise HTTPException(status_code=503, detail=error)
            if error and error.startswith(UNSUPPORTED_LANGUAGE_PREFIX):
                raise HTTPException(status_code=422, detail=error)
            raise HTTPException(status_code=500, detail=f"Synthesis failed: {error}")

        cache.insert(
            text=request.text,
            language=request.language,
            voice_profile=request.voice_profile,
            filepath=output_path,
        )
        filename = os.path.basename(output_path)
        if filename.startswith("xtts"):
            engine_used = "xtts_v2"
        elif filename.startswith("kokoro"):
            engine_used = "kokoro_onnx"
        elif filename.startswith("mms"):
            engine_used = "mms_tts"
        elif filename.startswith("sapi"):
            engine_used = "windows_sapi"
        elif filename.startswith("espeak"):
            engine_used = "espeak"
        else:
            engine_used = "pyttsx3"

    with open(output_path, "rb") as f:
        audio_bytes = f.read()

    filename = os.path.basename(output_path)
    return Response(
        content=audio_bytes,
        media_type="audio/wav",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "X-TTS-Engine": engine_used,
            "X-TTS-Duration-Seconds": f"{duration:.3f}",
        },
    )


@app.get("/v1/tts/voices", response_model=VoicesResponse, dependencies=[Depends(verify_api_key)])
async def get_voices():
    voices_catalog = [
        {
            "name": "Vaani Teacher",
            "id": "vaani_teacher",
            "languages": ["en", "hi", "mr", "ar", "es", "fr", "ja"],
            "gender": "Female",
            "age": "Adult",
        }
    ]
    return VoicesResponse(voices=voices_catalog, total=len(voices_catalog))


@app.get("/v1/tts/languages", response_model=LanguagesResponse, dependencies=[Depends(verify_api_key)])
async def get_languages():
    return LanguagesResponse(languages=get_engine().get_available_languages())


@app.post("/v1/stt/transcribe", status_code=status.HTTP_501_NOT_IMPLEMENTED, dependencies=[Depends(verify_api_key)])
async def stt_transcribe():
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={"detail": "Speech-to-Text transcription endpoint is drafted but not implemented yet in Vaani V1."},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8016")))
