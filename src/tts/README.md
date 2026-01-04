# Text-to-Speech (TTS) Module

Multi-language text-to-speech engine for the AI Travel Avatar.

## Features

- **Multi-language support**: French, English, Arabic, Spanish, German
- **Multiple backends**: Coqui TTS, gTTS (Google), pyttsx3 (offline)
- **Audio caching**: Avoid regenerating same audio
- **Streaming**: Return audio as bytes for real-time playback

## Backends

The engine automatically selects the best available backend:

| Priority | Backend | Requirements | Quality | Offline |
|----------|---------|--------------|---------|---------|
| 1 | Coqui TTS | `pip install TTS` | High | Yes |
| 2 | gTTS | `pip install gTTS` | Good | No |
| 3 | pyttsx3 | `pip install pyttsx3` | Basic | Yes |
| 4 | Placeholder | None | Beep tones | Yes |

## Installation

```bash
# Lightweight (recommended)
pip install gTTS pyttsx3

# Full quality (requires PyTorch)
pip install TTS
```

## Usage

### Python API

```python
from src.tts.engine import TTSEngine

# Initialize
engine = TTSEngine()

# Generate speech
audio_path = engine.synthesize("Bonjour!", language="fr")
print(f"Audio saved to: {audio_path}")

# Get audio as bytes
audio_bytes = engine.synthesize_stream("Hello!", language="en")

# Check supported languages
print(engine.get_supported_languages())  # ['en', 'fr', 'ar', 'es', 'de']

# Get backend info
print(engine.get_backend_info())
```

### REST API

```bash
# Generate speech
curl -X POST http://localhost:8000/tts/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "Bienvenue au Maroc!", "language": "fr"}' \
  --output speech.wav

# Get supported languages
curl http://localhost:8000/tts/languages

# Check health
curl http://localhost:8000/tts/health

# Clear cache
curl -X DELETE http://localhost:8000/tts/cache
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tts/synthesize` | Convert text to speech audio |
| POST | `/tts/synthesize/stream` | Stream audio bytes |
| GET | `/tts/languages` | List supported languages |
| GET | `/tts/backend` | Get backend information |
| GET | `/tts/health` | Health check |
| GET | `/tts/cache/info` | Cache statistics |
| DELETE | `/tts/cache` | Clear audio cache |

## Request/Response

### POST /tts/synthesize

**Request:**
```json
{
  "text": "Hello, welcome to Morocco!",
  "language": "en",
  "use_cache": true
}
```

**Response:** Audio file (WAV format)

## Supported Languages

| Code | Language | Name |
|------|----------|------|
| `en` | English | English |
| `fr` | French | Français |
| `ar` | Arabic | العربية |
| `es` | Spanish | Español |
| `de` | German | Deutsch |

## File Structure

```
src/tts/
├── __init__.py
├── api.py           # FastAPI endpoints
├── engine.py        # TTS engine with multiple backends
├── speech_service.py # Combined TTS+STT service
└── README.md
```

## Configuration

```python
# Custom cache directory
engine = TTSEngine(cache_dir="path/to/cache")

# Enable GPU (for Coqui TTS)
engine = TTSEngine(use_gpu=True)
```

## Cache Management

Audio files are cached in `models/tts_cache/` to avoid regenerating the same content.

```python
# Clear all cached files
deleted_count = engine.clear_cache()

# Get cache size
size_bytes = engine.get_cache_size()
```
