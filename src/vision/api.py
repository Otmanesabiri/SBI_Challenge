"""API router for vision (minimal, uses MonumentRecognizer fallback)"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import tempfile
from .recognizer import MonumentRecognizer

router = APIRouter(prefix="/vision", tags=["vision"])

# global recognizer
recognizer = None

def get_recognizer():
    global recognizer
    if recognizer is None:
        recognizer = MonumentRecognizer()
    return recognizer


@router.post("/recognize")
async def recognize_monument(file: UploadFile = File(...), top_k: int = 5):
    # save temp
    try:
        suffix = Path(file.filename).suffix or ".jpg"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        rec = get_recognizer()
        results = rec.recognize(tmp_path, top_k=top_k)

        return {"status": "success", "data": {"top1": results[0]["monument"], "confidence": results[0]["score"], "top5": results}}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        try:
            Path(tmp_path).unlink()
        except Exception:
            pass


@router.get("/health")
async def health_check():
    rec = get_recognizer()
    return {"status": "healthy", "monuments_indexed": len(rec.monument_db)}
