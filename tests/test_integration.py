"""Integration tests using FastAPI TestClient to avoid running uvicorn."""
from fastapi.testclient import TestClient
from src.main import app
from pathlib import Path

client = TestClient(app)


def test_root():
    r = client.get("/")
    assert r.status_code == 200


def test_vision_and_rag_and_tts_and_itinerary(tmp_path):
    # Vision: create a fake image file name containing tour_eiffel
    file_path = tmp_path / "tour_eiffel.jpg"
    file_path.write_bytes(b"fakeimagecontent")

    with open(file_path, "rb") as f:
        r = client.post("/vision/recognize", files={"file": ("tour_eiffel.jpg", f, "image/jpeg")})
    assert r.status_code == 200
    data = r.json()["data"]
    assert "top1" in data

    # RAG ask
    r = client.post("/rag/ask", json={"question": "Histoire Tour Eiffel", "language": "fr"})
    assert r.status_code == 200
    assert "answer" in r.json()["data"]

    # Itinerary
    r = client.post("/rag/itinerary", json={"monuments": ["tour_eiffel", "louvre"], "days": 2})
    assert r.status_code == 200
    assert len(r.json()["data"]["itinerary"]) >= 1

    # TTS
    r = client.post("/tts/synthesize", json={"text": "Bonjour", "language": "fr"})
    assert r.status_code == 200
    assert r.headers.get("content-type") == "audio/wav"
