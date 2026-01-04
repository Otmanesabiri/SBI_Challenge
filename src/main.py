"""FastAPI entrypoint for AI Travel Avatar (minimal scaffold)"""
from fastapi import FastAPI
import sys
import os

# Add project root to sys.path to ensure 'src' module can be found
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import logging
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI Travel Avatar")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["root"])
async def root():
    return {"status": "ok", "service": "ai-travel-avatar"}


def include_router(app):
    # Import routers lazily to avoid heavy imports at startup
    try:
        from src.vision.api import router as vision_router
        app.include_router(vision_router)
    except Exception:
        logging.exception("Failed to include vision router")

    try:
        from src.rag.api import router as rag_router
        app.include_router(rag_router)
    except Exception:
        logging.exception("Failed to include rag router")

    try:
        from src.tts.api import router as tts_router
        app.include_router(tts_router)
    except Exception:
        logging.exception("Failed to include tts router")

    try:
        from src.dialogue.api import router as dialogue_router
        app.include_router(dialogue_router)
    except Exception:
        logging.exception("Failed to include dialogue router")


include_router(app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
