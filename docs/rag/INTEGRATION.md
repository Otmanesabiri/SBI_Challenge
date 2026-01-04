# 🔌 Intégration du Module RAG dans Votre Projet

## 📋 Vue d'ensemble

Ce guide explique comment intégrer le module RAG autonome dans votre application principale.

---

## 🎯 Méthode 1 : Import Direct (Recommandé)

### Structure du Projet

```
votre-projet/
├── rag/                    # Module RAG autonome
│   ├── pipeline.py
│   ├── itinerary.py
│   └── ...
├── src/                    # Votre application
│   ├── main.py
│   └── ...
└── app.py                  # Point d'entrée
```

### Utilisation dans Votre Code

```python
# Dans src/main.py ou app.py
from rag.pipeline import TravelRAG
from rag.itinerary import ItineraryGenerator

# Initialiser le RAG
rag = TravelRAG(
    docs_path="rag/data/knowledge",
    persist_path="rag/models/rag_embeddings.npz"
)

# Utiliser
result = rag.ask("Parle-moi du Maroc", language="fr")
print(result['answer'])
```

---

## 🎯 Méthode 2 : API FastAPI

### Lancer le Serveur RAG

```bash
# Terminal 1 : Lancer le serveur RAG
cd rag
uvicorn api:app --reload --port 8001
```

### Utiliser depuis Votre Application

```python
# Dans votre application
import requests

# Poser une question
response = requests.post(
    "http://localhost:8001/rag/ask",
    json={
        "question": "Parle-moi du Maroc",
        "language": "fr",
        "top_k": 3
    }
)

result = response.json()
print(result['answer'])
print(result['sources'])

# Générer un itinéraire
response = requests.post(
    "http://localhost:8001/rag/itinerary",
    json={
        "monuments": ["tour_eiffel", "louvre"],
        "days": 2
    }
)

itinerary = response.json()
print(itinerary['itinerary'])
```

---

## 🎯 Méthode 3 : Intégration dans FastAPI Existant

### Ajouter les Routes RAG

```python
# Dans votre src/main.py
from fastapi import FastAPI
from rag.api import router as rag_router

app = FastAPI()

# Ajouter les routes RAG
app.include_router(rag_router, prefix="/api")

# Vos autres routes
@app.get("/")
def home():
    return {"message": "Welcome"}
```

### Utilisation

```bash
# Lancer votre application
uvicorn src.main:app --reload --port 8000

# Accéder aux endpoints RAG
curl -X POST http://localhost:8000/api/rag/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Parle-moi du Maroc"}'
```

---

## 🎯 Méthode 4 : Intégration Streamlit

### Créer une Interface Streamlit

```python
# app_streamlit.py
import streamlit as st
from rag.pipeline import TravelRAG
from rag.itinerary import ItineraryGenerator

st.title("🌍 AI Travel Avatar")

# Initialiser (avec cache)
@st.cache_resource
def init_rag():
    return TravelRAG("rag/data/knowledge")

@st.cache_resource
def init_itinerary():
    return ItineraryGenerator("rag/data/monuments")

rag = init_rag()
gen = init_itinerary()

# Interface Questions
st.header("💬 Posez une question")
question = st.text_input("Votre question")

if st.button("Rechercher"):
    with st.spinner("Recherche en cours..."):
        result = rag.ask(question, language="fr")
        st.success("Réponse :")
        st.write(result['answer'])
        st.info(f"Sources : {', '.join(result['sources'])}")

# Interface Itinéraires
st.header("🗺️ Générer un itinéraire")
monuments = st.multiselect(
    "Monuments",
    list(gen.monuments_info.keys())
)
days = st.slider("Nombre de jours", 1, 7, 2)

if st.button("Générer"):
    itinerary = gen.generate(monuments, days)
    for day in itinerary['itinerary']:
        st.subheader(f"Jour {day['day']}")
        st.write(f"Monuments : {', '.join(day['monuments'])}")
        st.write(f"Durée : {day['duration_minutes']} min")
```

### Lancer

```bash
streamlit run app_streamlit.py
```

---

## 🔧 Configuration

### Variables d'Environnement

Créer un fichier `.env` à la racine de votre projet :

```env
# Charger la config du module RAG
RAG_DOCS_PATH=rag/data/knowledge
RAG_MONUMENTS_PATH=rag/data/monuments
RAG_EMBEDDINGS_PATH=rag/models/rag_embeddings.npz

# LLM (optionnel)
USE_OLLAMA=0
```

### Charger dans Votre Code

```python
import os
from dotenv import load_dotenv

load_dotenv()

from rag.pipeline import TravelRAG

rag = TravelRAG(
    docs_path=os.getenv("RAG_DOCS_PATH", "rag/data/knowledge"),
    persist_path=os.getenv("RAG_EMBEDDINGS_PATH", "rag/models/rag_embeddings.npz")
)
```

---

## 📦 Dépendances

### Ajouter au requirements.txt Principal

```txt
# Votre projet
fastapi>=0.95
uvicorn>=0.22
streamlit>=1.20

# Module RAG (depuis rag/requirements.txt)
sentence-transformers>=2.2.2
scikit-learn>=1.2
numpy>=1.23
python-dotenv>=0.19.0
requests>=2.28
```

Ou installer directement :

```bash
pip install -r rag/requirements.txt
```

---

## 🧪 Tests d'Intégration

### Tester l'Intégration

```python
# test_integration.py
from rag.pipeline import TravelRAG

def test_rag_integration():
    rag = TravelRAG("rag/data/knowledge")
    result = rag.ask("Test")
    assert 'answer' in result
    assert 'sources' in result
    print("✅ Intégration RAG OK")

if __name__ == "__main__":
    test_rag_integration()
```

---

## 🚀 Exemples Complets

### Exemple 1 : Chatbot Simple

```python
from rag.pipeline import TravelRAG

rag = TravelRAG("rag/data/knowledge")

print("🤖 Chatbot AI Travel")
print("Tapez 'quit' pour quitter\n")

while True:
    question = input("Vous : ")
    if question.lower() in ['quit', 'exit']:
        break
    
    result = rag.ask(question, language="fr")
    print(f"Bot : {result['answer']}\n")
```

### Exemple 2 : API REST Complète

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from rag.pipeline import TravelRAG
from rag.itinerary import ItineraryGenerator

app = FastAPI(title="AI Travel API")

# Initialiser
rag = TravelRAG("rag/data/knowledge")
gen = ItineraryGenerator("rag/data/monuments")

class QuestionRequest(BaseModel):
    question: str
    language: str = "fr"

class ItineraryRequest(BaseModel):
    monuments: list[str]
    days: int = 2

@app.post("/ask")
def ask_question(req: QuestionRequest):
    result = rag.ask(req.question, language=req.language)
    return result

@app.post("/itinerary")
def generate_itinerary(req: ItineraryRequest):
    result = gen.generate(req.monuments, days=req.days)
    return result

@app.get("/health")
def health():
    return {"status": "ok", "rag": "ready"}
```

---

## 📊 Monitoring et Logs

### Activer les Logs

```python
import logging

# Configurer les logs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Le module RAG utilise déjà logging
from rag.pipeline import TravelRAG
rag = TravelRAG("rag/data/knowledge")  # Affichera les logs
```

---

## ✅ Checklist d'Intégration

- [ ] Module RAG testé de manière autonome
- [ ] Dépendances installées
- [ ] Chemins de fichiers configurés
- [ ] Variables d'environnement définies
- [ ] Tests d'intégration passés
- [ ] Documentation mise à jour
- [ ] Logs configurés

---

**Besoin d'aide ?** Consultez :
- `rag/README.md` - Documentation complète
- `rag/GUIDE_UTILISATION.md` - Guide d'utilisation
- `rag/demo_simple.py` - Exemple fonctionnel

