# Architecture Finale - AI Travel Avatar

## 🏗️ Vue d'Ensemble Simplifiée

```
┌─────────────────────────────────────────────────────┐
│         UTILISATEUR (Navigateur Web)                │
└────────────────────┬────────────────────────────────┘
                     │ HTTP
                     ↓
┌─────────────────────────────────────────────────────┐
│         STREAMLIT UI (Port 8501)                    │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐            │
│  │  Photo   │ │   Chat   │ │   Map    │            │
│  │  Upload  │ │  + Audio │ │ + Routes │            │
│  └──────────┘ └──────────┘ └──────────┘            │
└────────────────────┬────────────────────────────────┘
                     │ HTTP REST
                     ↓
┌─────────────────────────────────────────────────────┐
│         FASTAPI BACKEND (Port 8000)                 │
│  ┌─────────────────────────────────────────────┐   │
│  │  /vision/recognize    [P1]                  │   │
│  │  /rag/ask            [P2]                  │   │
│  │  /rag/itinerary      [P2]                  │   │
│  │  /tts/synthesize     [P3]                  │   │
│  └─────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        ↓            ↓            ↓
┌──────────┐  ┌──────────┐  ┌──────────┐
│  CLIP    │  │  Haystack│  │  Coqui   │
│  Model   │  │  + Chroma│  │  TTS     │
└──────────┘  └──────────┘  └──────────┘
```

## 📂 Structure Projet Finale

```
ai-travel-avatar/
│
├── requirements.txt          # Dépendances Python
├── .env.example             # Template variables
├── README.md                # Documentation
│
├── data/
│   ├── monuments/           # [P1] Images monuments
│   │   ├── tour_eiffel/
│   │   │   ├── img_001.jpg
│   │   │   └── info.json
│   │   └── louvre/
│   │
│   └── knowledge/           # [P2] Documents touristiques
│       ├── paris_guide.pdf
│       └── vectorstore/     # Chroma DB (auto-généré)
│
├── models/
│   ├── monuments.pkl        # [P1] Embeddings CLIP
│   └── tts_cache/          # [P3] Cache audio
│
├── src/
│   ├── main.py             # Point d'entrée API
│   │
│   ├── vision/             # [P1] Module reconnaissance
│   │   ├── recognizer.py
│   │   └── api.py
│   │
│   ├── rag/                # [P2] Module RAG
│   │   ├── pipeline.py
│   │   ├── itinerary.py
│   │   └── api.py
│   │
│   ├── tts/                # [P3] Module TTS
│   │   ├── engine.py
│   │   └── api.py
│   │
│   └── ui/                 # [P4] Interface Streamlit
│       ├── app.py
│       └── components.py
│
└── tests/                  # Tests unitaires
    ├── test_vision.py
    ├── test_rag.py
    ├── test_tts.py
    └── test_integration.py
```

## 🔌 Contrat d'Interface (API Standards)

### Réponses Standard

**Succès :**
```json
{
  "status": "success",
  "data": { ... },
  "timestamp": "2025-01-15T10:30:00Z"
}
```

**Erreur :**
```json
{
  "status": "error",
  "message": "Description erreur",
  "code": "ERROR_CODE",
  "timestamp": "2025-01-15T10:30:00Z"
}
```

### Headers Communs
```
Content-Type: application/json
X-Request-ID: uuid4
```

## 🎯 Endpoints Finaux (4 endpoints = MVP)

### 1. POST /vision/recognize
**Responsable** : P1  
**Input** : Image file (multipart/form-data)  
**Output** :
```json
{
  "status": "success",
  "data": {
    "top1": "tour_eiffel",
    "confidence": 0.952,
    "top5": [
      {"monument": "tour_eiffel", "score": 0.952},
      {"monument": "arc_triomphe", "score": 0.783},
      ...
    ]
  }
}
```

### 2. POST /rag/ask
**Responsable** : P2  
**Input** :
```json
{
  "question": "Quelle est l'histoire de la Tour Eiffel?",
  "language": "fr"
}
```
**Output** :
```json
{
  "status": "success",
  "data": {
    "answer": "La Tour Eiffel a été construite...",
    "sources": ["paris_guide.pdf:page_12"]
  }
}
```

### 3. POST /rag/itinerary
**Responsable** : P2  
**Input** :
```json
{
  "monuments": ["tour_eiffel", "louvre", "arc_triomphe"],
  "days": 2
}
```
**Output** :
```json
{
  "status": "success",
  "data": {
    "itinerary": [
      {
        "day": 1,
        "monuments": ["tour_eiffel", "arc_triomphe"],
        "duration_minutes": 180
      },
      {
        "day": 2,
        "monuments": ["louvre"],
        "duration_minutes": 240
      }
    ],
    "map_points": [
      {"name": "tour_eiffel", "coords": [48.8584, 2.2945]},
      ...
    ]
  }
}
```

### 4. POST /tts/synthesize
**Responsable** : P3  
**Input** :
```json
{
  "text": "Bienvenue à Paris",
  "language": "fr"
}
```
**Output** : Audio file (audio/wav) en streaming

## 🔗 Points Communs Obligatoires

### 1. Structure de Classe Standard
```python
class ModuleAPI:
    """Docstring obligatoire"""
    
    def __init__(self):
        """Initialisation ressources"""
        self.model = self._load_model()
    
    def _load_model(self):
        """Méthodes privées avec _"""
        pass
    
    def process(self, input_data):
        """Méthode publique principale"""
        try:
            result = self._internal_process(input_data)
            return {"status": "success", "data": result}
        except Exception as e:
            return {"status": "error", "message": str(e)}
```

### 2. Gestion d'Erreurs
```python
from fastapi import HTTPException

@app.post("/endpoint")
async def endpoint():
    try:
        result = process()
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### 3. Logging Standard
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Utilisation
logger.info("✅ Modèle chargé")
logger.warning("⚠️ Cache plein")
logger.error("❌ Erreur: %s", error)
```

### 4. Tests Unitaires Obligatoires
```python
def test_endpoint():
    """Test nominal"""
    result = function(valid_input)
    assert result["status"] == "success"

def test_endpoint_error():
    """Test erreur"""
    with pytest.raises(Exception):
        function(invalid_input)
```

## 📊 Flux de Données Simplifié

### Scénario 1 : Reconnaissance Monument
```
User → Upload photo (UI)
  → POST /vision/recognize (API)
    → CLIP inference (P1)
  ← JSON top-5 (API)
← Display results (UI)
```

### Scénario 2 : Question Touristique
```
User → Type question (UI)
  → POST /rag/ask (API)
    → RAG query (P2)
  ← JSON answer (API)
  → POST /tts/synthesize (API)
    → TTS generation (P3)
  ← Audio stream (API)
← Play audio (UI)
```

### Scénario 3 : Génération Itinéraire
```
User → Select monuments + days (UI)
  → POST /rag/itinerary (API)
    → Generate plan (P2)
  ← JSON itinerary + coords (API)
← Display map + timeline (UI)
```

## 🎨 Standards UI (Streamlit)

### Layout Standard
```python
# Sidebar : Configuration
with st.sidebar:
    language = st.selectbox("Langue", ["FR", "EN", "AR"])

# Main : 3 colonnes
col1, col2, col3 = st.columns([2, 1, 2])

with col1:
    # Chat
    
with col2:
    # Photo upload
    
with col3:
    # Map
```

### Session State Standard
```python
# Initialisation
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'monuments' not in st.session_state:
    st.session_state.monuments = []
```

## ⚙️ Configuration (.env)

```bash
# API Keys (optionnel pour MVP)
OPENAI_API_KEY=sk-xxx  # Si RAG utilise GPT

# Paths
DATA_PATH=./data
MODELS_PATH=./models

# Server
API_PORT=8000
UI_PORT=8501

# Feature Flags
USE_GPU=true
ENABLE_CACHE=true
LOG_LEVEL=INFO
```

## 🚀 Commandes de Lancement

```bash
# Installation
pip install -r requirements.txt

# Backend (Terminal 1)
uvicorn src.main:app --reload --port 8000

# Frontend (Terminal 2)
streamlit run src/ui/app.py --server.port 8501

# Tests
pytest tests/ -v
```

## 📏 Critères de Qualité Minimaux

| Critère | Minimum Acceptable | Cible Optimale |
|---------|-------------------|----------------|
| Vision Top-1 Accuracy | 75% | 85%+ |
| Vision Top-5 Accuracy | 90% | 95%+ |
| RAG Réponse Pertinente | 70% questions | 85%+ |
| TTS Latence | < 3s | < 1s |
| UI Temps Chargement | < 5s | < 2s |
| Coverage Tests | 50% | 70%+ |

## 🔒 Contraintes Techniques

1. **Pas de base de données externe** : Fichiers locaux uniquement
2. **Pas d'authentification** : MVP monouser
3. **Pas de déploiement cloud** : Local only pour démo
4. **Langues MVP** : FR + EN minimum (AR optionnel)
5. **Monuments MVP** : 20 minimum, 50 cible

## ✅ Checklist Avant Développement

- [ ] Tous ont lu cette architecture
- [ ] Structure projet créée localement
- [ ] Git repository initialisé
- [ ] Environnement virtuel créé
- [ ] Requirements.txt installé
- [ ] Chacun connaît ses endpoints
- [ ] Standards de code compris