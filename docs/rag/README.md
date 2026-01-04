# 🌍 RAG Multilingue - AI Travel Avatar

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-9%2F9%20Passing-brightgreen)](tests/)

## 📋 Description

Système RAG (Retrieval-Augmented Generation) **multilingue** pour fournir des informations touristiques intelligentes.

### ✨ Fonctionnalités Principales

- 🌍 **Support multilingue** (Français, Anglais, Arabe)
- 🔍 **Recherche vectorielle** avec embeddings (sentence-transformers)
- 🤖 **LLM optionnel** (Ollama local, Azure OpenAI, OpenAI)
- 🗺️ **Génération d'itinéraires** touristiques multi-jours
- 📍 **Coordonnées GPS** pour affichage carte
- 💾 **Cache intelligent** des embeddings
- 🚀 **API REST** avec FastAPI

## 🏗️ Structure

```
rag/
├── pipeline.py          # Pipeline RAG principal
├── itinerary.py         # Générateur d'itinéraires
├── ollama_llm.py        # Interface Ollama
├── api.py               # API FastAPI (optionnel)
├── data/
│   ├── knowledge/       # Documents touristiques (.txt)
│   └── monuments/       # Informations monuments
├── models/              # Embeddings sauvegardés
├── tests/               # Tests unitaires
├── requirements.txt     # Dépendances
├── .env                 # Configuration
└── README.md            # Ce fichier
```

## 🚀 Démarrage Rapide (3 minutes)

### 1. Installation

```bash
# Cloner le repository
git clone <votre-repo>
cd rag

# Créer un environnement virtuel
python -m venv venv
venv\Scripts\activate  # Windows
# ou
source venv/bin/activate  # Linux/Mac

# Installer les dépendances
pip install -r requirements.txt
```

### 2. Test Rapide

```bash
# Tester que tout fonctionne
python test_quick.py
```

**Résultat attendu** :
```
✅ RAG fonctionne!
📚 Documents chargés: 9
🤖 Embeddings: Activés
💡 Réponse: Guide touristique rapide — Maroc...
```

### 3. Utilisation

```python
from pipeline import TravelRAG

# Initialiser
rag = TravelRAG('data/knowledge')

# Poser une question en français
result = rag.ask("Parle-moi du Maroc", language="fr")
print(result['answer'])

# Question en anglais
result = rag.ask("Tell me about Morocco", language="en")
print(result['answer'])

# Question en arabe
result = rag.ask("ما هو المغرب؟", language="ar")
print(result['answer'])
```

## 📖 Utilisation

### Utilisation basique

```python
from pipeline import TravelRAG
from itinerary import ItineraryGenerator

# Initialiser le RAG
rag = TravelRAG(docs_path="data/knowledge")

# Poser une question
result = rag.ask("Parle-moi du Maroc", language="fr")
print(result['answer'])
print(result['sources'])

# Générer un itinéraire
gen = ItineraryGenerator(monuments_path="data/monuments")
itinerary = gen.generate(["tour_eiffel", "louvre"], days=2)
print(itinerary)
```

### Lancer les tests

```bash
python tests/test_rag_complete.py
```

## 🧪 Tests

Le module inclut des tests complets qui vérifient :
- ✅ Chargement des documents
- ✅ Génération d'embeddings
- ✅ Recherche vectorielle
- ✅ Intégration LLM (si disponible)
- ✅ Génération d'itinéraires
- ✅ Gestion des erreurs

## 🔧 Configuration

### Variables d'environnement (.env)

- `USE_OLLAMA` : Utiliser Ollama (1) ou non (0)
- `OLLAMA_BASE_URL` : URL du serveur Ollama
- `OLLAMA_MODEL` : Modèle Ollama à utiliser
- `RAG_TOP_K` : Nombre de documents à récupérer
- `RAG_MAX_TOKENS` : Tokens max pour la réponse LLM
- `RAG_TEMPERATURE` : Température du LLM

## 📊 Fonctionnalités

### 1. TravelRAG (pipeline.py)

**Fonctionnalités** :
- Indexation automatique des documents `.txt`
- Embeddings avec sentence-transformers
- Recherche par similarité cosinus
- Enrichissement des réponses avec LLM
- Fallback keyword search si embeddings indisponibles

**Méthodes** :
- `ask(question, top_k=3, language="fr")` : Poser une question
- `index_documents(docs_path)` : Réindexer les documents

### 2. ItineraryGenerator (itinerary.py)

**Fonctionnalités** :
- Génération d'itinéraires multi-jours
- Distribution intelligente des monuments
- Coordonnées GPS pour affichage carte

**Méthodes** :
- `generate(monuments, days=2)` : Générer un itinéraire

## 🌐 API FastAPI (optionnel)

Si vous voulez utiliser l'API REST :

```bash
uvicorn api:app --reload --port 8000
```

**Endpoints** :
- `POST /rag/ask` : Poser une question
- `POST /rag/itinerary` : Générer un itinéraire
- `GET /rag/health` : Health check

## 📝 Ajouter des données

### Documents touristiques

Ajouter des fichiers `.txt` dans `data/knowledge/` :
```
data/knowledge/
├── morocco/
│   ├── monument1.txt
│   └── monument2.txt
└── paris/
    └── history.txt
```

### Informations monuments

Créer un dossier par monument dans `data/monuments/` avec un fichier `info.json` :
```json
{
  "name": "Tour Eiffel",
  "coords": [48.8584, 2.2945],
  "description": "..."
}
```

## 🐛 Dépannage

**Problème** : `sentence-transformers` ne s'installe pas
**Solution** : Installer PyTorch d'abord : `pip install torch`

**Problème** : Ollama ne répond pas
**Solution** : Vérifier qu'Ollama est lancé : `ollama serve`

**Problème** : Pas d'embeddings
**Solution** : Le système utilise automatiquement le fallback keyword search

## 📄 Licence

Ce module fait partie du projet AI Travel Avatar.

