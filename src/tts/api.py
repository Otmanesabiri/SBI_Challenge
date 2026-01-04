"""TTS API exposing /synthesize and cache endpoints"""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
import io

from .engine import TTSEngine

router = APIRouter(prefix="/tts", tags=["tts"])

tts_engine = None

def get_tts_engine():
    global tts_engine
    if tts_engine is None:
        try:
            tts_engine = TTSEngine()
        except Exception as e:
            print(f"Failed to initialize TTS engine: {e}")
            tts_engine = None
    return tts_engine


class SynthesisRequest(BaseModel):
    """Request model for text synthesis"""
    text: str
    language: str = "fr"
    use_cache: bool = True
    voice: Optional[str] = None


class SynthesisResponse(BaseModel):
    """Response model for synthesis info"""
    status: str
    language: str
    text_length: int
    cached: bool


@router.post("/synthesize")
async def synthesize(req: SynthesisRequest):
    """Synthesize speech from text
    
    Converts text to speech audio in the specified language.
    Supports French, English, Arabic, Spanish, and German.
    
    Args:
        text: Text to convert to speech
        language: Language code (fr, en, ar, es, de)
        use_cache: Whether to use cached audio if available
        voice: Optional voice identifier
        
    Returns:
        Audio file (WAV format)
    """
    engine = get_tts_engine()
    if engine is None:
        raise HTTPException(status_code=503, detail="TTS service not available")
    
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        path = engine.synthesize(
            req.text, 
            req.language, 
            req.use_cache,
            req.voice
        )
        return FileResponse(
            path, 
            media_type="audio/wav", 
            filename=f"speech_{req.language}.wav"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/synthesize/stream")
async def synthesize_stream(req: SynthesisRequest):
    """Synthesize and stream audio bytes
    
    Same as /synthesize but returns audio as streaming response.
    Useful for real-time playback in web applications.
    """
    engine = get_tts_engine()
    if engine is None:
        raise HTTPException(status_code=503, detail="TTS service not available")
    
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        audio_bytes = engine.synthesize_stream(req.text, req.language)
        return StreamingResponse(
            io.BytesIO(audio_bytes),
            media_type="audio/wav",
            headers={"Content-Disposition": f"inline; filename=speech_{req.language}.wav"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/languages")
async def languages():
    """Get list of supported languages for TTS"""
    engine = get_tts_engine()
    if engine is None:
        return {"status": "error", "detail": "TTS service not available"}
    
    return {
        "status": "success", 
        "data": {
            "languages": engine.get_language_info(),
            "codes": engine.get_supported_languages(),
            "default": "fr"
        }
    }


@router.delete("/cache")
async def clear_cache():
    """Clear all cached TTS audio files"""
    engine = get_tts_engine()
    if engine is None:
        raise HTTPException(status_code=503, detail="TTS service not available")
    
    count = engine.clear_cache()
    return {
        "status": "success", 
        "data": {"files_deleted": count}
    }


@router.get("/cache/info")
async def cache_info():
    """Get cache statistics"""
    engine = get_tts_engine()
    if engine is None:
        raise HTTPException(status_code=503, detail="TTS service not available")
    
    size_bytes = engine.get_cache_size()
    return {
        "status": "success",
        "data": {
            "size_bytes": size_bytes,
            "size_mb": round(size_bytes / (1024 * 1024), 2)
        }
    }


@router.get("/backend")
async def backend_info():
    """Get information about the TTS backend"""
    engine = get_tts_engine()
    if engine is None:
        return {"status": "error", "detail": "TTS service not available"}
    
    return {
        "status": "success",
        "data": engine.get_backend_info()
    }


@router.get("/health")
async def health():
    """Check TTS service health"""
    return {
        "status": "healthy" if tts_engine is not None else "unavailable",
        "tts_available": tts_engine is not None,
        "backend": tts_engine.get_backend_info() if tts_engine else None
    }
