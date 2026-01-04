from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional
import json
import tempfile
import os
import logging
from .orchestrator import DialogueOrchestrator

router = APIRouter(prefix="/dialogue", tags=["dialogue"])
logger = logging.getLogger(__name__)

# Initialize single instance
orchestrator = None

def get_orchestrator():
    global orchestrator
    if orchestrator is None:
        orchestrator = DialogueOrchestrator()
    return orchestrator

@router.post("/chat/stream")
async def chat_stream(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None),
    context: Optional[str] = Form(None), # JSON string
    language: str = Form("fr")
):
    """
    Streaming chat endpoint. Returns NDJSON chunks.
    """
    image_path = None
    audio_path = None
    
    # Parse context
    ctx = {}
    if context:
        try:
            ctx = json.loads(context)
        except Exception as e:
            logger.warning(f"Failed to parse context JSON: {e}")

    # Save files to temp (Synchronous for simplicity in this async wrapper)
    if image:
        suffix = os.path.splitext(image.filename)[1] or ".jpg"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await image.read()
            tmp.write(content)
            image_path = tmp.name
            
    if audio:
        suffix = os.path.splitext(audio.filename)[1] or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await audio.read()
            tmp.write(content)
            audio_path = tmp.name

    async def stream_generator():
        try:
            orch = get_orchestrator()
            async for chunk in orch.process_stream(
                text=text,
                image_path=image_path,
                audio_path=audio_path,
                context=ctx,
                language=language
            ):
                yield chunk
        finally:
            # Cleanup temp files
            if image_path and os.path.exists(image_path):
                try:
                    os.unlink(image_path)
                except:
                    pass
            if audio_path and os.path.exists(audio_path):
                try:
                    os.unlink(audio_path)
                except:
                    pass

    return StreamingResponse(stream_generator(), media_type="application/x-ndjson")

@router.post("/chat")
async def chat(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    audio: Optional[UploadFile] = File(None),
    context: Optional[str] = Form(None), # JSON string
    language: str = Form("fr")
):
    """
    Unified chat endpoint handling text, image, and voice.
    
    Args:
        text: User text input
        image: User uploaded image (for vision)
        audio: User voice input (for STT)
        context: JSON string containing session context (e.g. {'monument': '...'})
        language: Language code
    """
    image_path = None
    audio_path = None
    
    try:
        # Parse context
        ctx = {}
        if context:
            try:
                ctx = json.loads(context)
            except Exception as e:
                logger.warning(f"Failed to parse context JSON: {e}")

        # Save files to temp
        if image:
            suffix = os.path.splitext(image.filename)[1] or ".jpg"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                content = await image.read()
                tmp.write(content)
                image_path = tmp.name
                
        if audio:
            suffix = os.path.splitext(audio.filename)[1] or ".wav"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                content = await audio.read()
                tmp.write(content)
                audio_path = tmp.name

        # Call orchestrator
        orch = get_orchestrator()
        result = await orch.process(
            text=text,
            image_path=image_path,
            audio_path=audio_path,
            context=ctx,
            language=language
        )
        
        # Enhance result for UI Moderne (Audio Base64 + Visemes)
        if result.get("audio") and os.path.exists(result["audio"]):
            try:
                import base64
                with open(result["audio"], "rb") as f:
                    audio_bytes = f.read()
                    result["audio_b64"] = base64.b64encode(audio_bytes).decode("utf-8")
            except Exception as e:
                logger.error(f"Failed to encode audio to base64: {e}")
        
        # Add dummy visemes if not present (UI Moderne expects this)
        if "viseme_data" not in result:
            # Generate pseudo-random visemes to simulate talking
            import random
            
            duration = 2.0 # Default guess
            if result.get("text"):
                # Estimate duration: ~15 chars per second is a rough speaking rate
                duration = len(result["text"]) / 15.0
                # Clamp duration to be reasonable
                duration = max(1.0, min(duration, 15.0))
            
            # Viseme codes supported by Avatar.jsx (Oculus/Azure standard)
            # A, B, C, D, E, F, G, H, O, X
            # AA, AH, IH, IY, OH, AO, FV, L, MBP, EE, UH, ER, TH, SR, SH, CH, ZH, K, G, N, D, T, B
            valid_visemes = ["A", "B", "C", "D", "E", "F", "G", "H", "O", "X", "AA", "OH", "IY", "OU"]
            
            visemes = []
            # Start with silence
            visemes.append({"time": 0.0, "value": "X", "weight": 1}) # X is often silence/closed
            
            # Generate a viseme every ~100-150ms
            current_time = 0.1
            while current_time < duration - 0.1:
                v = random.choice(valid_visemes)
                visemes.append({"time": round(current_time, 2), "value": v, "weight": 1})
                current_time += random.uniform(0.08, 0.15)
            
            # End with silence
            visemes.append({"time": round(duration, 2), "value": "X", "weight": 1})
            
            result["viseme_data"] = {
                "duration_s": duration,
                "visemes": visemes
            }

        return {"status": "success", "data": result}
        
    except Exception as e:
        logger.exception("Error in /chat endpoint")
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        # Cleanup temp files
        if image_path and os.path.exists(image_path):
            try:
                os.unlink(image_path)
            except:
                pass
        if audio_path and os.path.exists(audio_path):
            try:
                os.unlink(audio_path)
            except:
                pass

@router.get("/health")
async def health():
    orch = get_orchestrator()
    return {
        "status": "healthy",
        "modules": {
            "stt": orch.stt is not None,
            "vision": orch.vision is not None,
            "rag": orch.rag is not None,
            "tts": orch.tts is not None
        }
    }
