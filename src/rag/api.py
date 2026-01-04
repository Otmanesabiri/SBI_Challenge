"""RAG API router (questions + itinerary)"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from .pipeline import TravelRAG
from .itinerary import ItineraryGenerator

router = APIRouter(prefix="/rag", tags=["rag"])

rag = None

def get_rag():
    global rag
    if rag is None:
        try:
            rag = TravelRAG()
        except Exception:
            rag = None
    return rag

itinerary_gen = ItineraryGenerator()


class QuestionRequest(BaseModel):
    question: str
    language: str = "fr"


class ItineraryRequest(BaseModel):
    monuments: List[str]
    days: int = 2


@router.post("/ask")
async def ask_question(req: QuestionRequest):
    rag_instance = get_rag()
    if rag_instance is None:
        raise HTTPException(status_code=503, detail="RAG non disponible")
    try:
        # Ensure docs are up-to-date: if number of text files changed, re-index
        try:
            from pathlib import Path

            docs_on_disk = len(list(Path(rag_instance.docs_path).rglob("*.txt"))) if hasattr(rag_instance, "docs_path") else 0
            if docs_on_disk != len(rag_instance.docs):
                rag_instance.index_documents()
        except Exception:
            # non-blocking: proceed even if check fails
            pass

        result = rag_instance.ask(req.question, language=req.language)
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/itinerary")
async def generate_itinerary(req: ItineraryRequest):
    try:
        result = itinerary_gen.generate(req.monuments, days=req.days)
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    return {"status": "healthy", "rag_available": rag is not None}
