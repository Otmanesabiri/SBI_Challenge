# AI Travel Avatar (minimal scaffold)

This repository contains a lightweight, runnable scaffold of the "AI Travel Avatar" project described in the architecture notes. Implementations are placeholder-friendly so you can run the app locally without heavy ML dependencies.

Quick start

1. Create a virtualenv and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the FastAPI server:

```bash
uvicorn src.main:app --reload --port 8000
```

3. Run the Streamlit UI (in another terminal):

```bash
streamlit run src/ui/app.py --server.port 8501
```

4. Run tests:

```bash
pytest -q
```

Notes
- The Vision, RAG and TTS modules are minimal fallbacks (not production ML). Replace with real models per the architecture when ready.
