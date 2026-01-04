# 🚀 Guide d'Utilisation - Module RAG

## 📦 Contenu du Dossier

Le dossier `rag/` contient tout ce dont vous avez besoin pour utiliser le système RAG de manière autonome :

```
rag/
├── pipeline.py              # ⭐ Pipeline RAG principal
├── itinerary.py             # ⭐ Générateur d'itinéraires
├── ollama_llm.py            # Interface LLM (Ollama/Azure/OpenAI)
├── api.py                   # API FastAPI (optionnel)
├── __init__.py              # Module Python
├── .env                     # Configuration
├── requirements.txt         # Dépendances
├── README.md                # Documentation complète
├── RAPPORT_TESTS.md         # Rapport de tests
├── GUIDE_UTILISATION.md     # Ce fichier
├── demo.py                  # Démo interactive
├── demo_simple.py           # Démo simple
├── data/
│   ├── knowledge/           # 📚 Documents touristiques (6 fichiers)
│   └── monuments/           # 🗺️ Informations monuments (1 monument)
├── models/                  # 🤖 Embeddings sauvegardés
└── tests/
    └── test_rag_complete.py # ✅ Tests complets
```

---

## ⚡ Démarrage Rapide

### 1️⃣ Tester le Module

```bash
# Depuis le dossier racine du projet
python rag/tests/test_rag_complete.py
```

**Résultat attendu** : ✅ Tous les tests passent (9/9)

### 2️⃣ Lancer la Démo Simple

```bash
python rag/demo_simple.py
```

**Ce que fait la démo** :
- Charge 6 documents touristiques
- Répond à 3 questions sur le Maroc
- Génère un itinéraire de 2 jours

### 3️⃣ Lancer la Démo Interactive

```bash
python rag/demo.py
```

**Ce que fait la démo** :
- Affiche des exemples de questions/réponses
- Génère des itinéraires
- Mode interactif pour poser vos propres questions

---

## 💻 Utilisation dans Votre Code

### Exemple 1 : Poser une Question

```python
from rag.pipeline import TravelRAG

# Initialiser
rag = TravelRAG(
    docs_path="rag/data/knowledge",
    persist_path="rag/models/rag_embeddings.npz"
)

# Poser une question
result = rag.ask("Parle-moi du Maroc", language="fr")

print(result['answer'])      # Réponse générée
print(result['sources'])     # Documents sources utilisés
```

### Exemple 2 : Générer un Itinéraire

```python
from rag.itinerary import ItineraryGenerator

# Initialiser
gen = ItineraryGenerator(monuments_path="rag/data/monuments")

# Générer un itinéraire
itinerary = gen.generate(
    monuments=["tour_eiffel", "louvre", "arc_triomphe"],
    days=2
)

# Afficher
for day in itinerary['itinerary']:
    print(f"Jour {day['day']}: {day['monuments']}")
```

### Exemple 3 : Utiliser l'API FastAPI

```python
# Lancer le serveur
# uvicorn rag.api:app --reload --port 8000

# Puis dans votre code :
import requests

response = requests.post(
    "http://localhost:8000/rag/ask",
    json={"question": "Parle-moi du Maroc", "language": "fr"}
)

print(response.json()['answer'])
```

---

## 🔧 Configuration

### Variables d'Environnement (`.env`)

Le fichier `rag/.env` contient la configuration :

```env
# LLM (optionnel - fonctionne sans)
USE_OLLAMA=1
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=deepseek-r1:1.5b

# RAG
RAG_TOP_K=3              # Nombre de documents à récupérer
RAG_MAX_TOKENS=512       # Tokens max pour la réponse
RAG_TEMPERATURE=0.0      # Température du LLM
```

**Note** : Le système fonctionne **sans LLM** (mode fallback avec recherche vectorielle uniquement).

---

## 📚 Ajouter Vos Propres Données

### Ajouter des Documents Touristiques

1. Créez un fichier `.txt` dans `rag/data/knowledge/`
2. Exemple :

```
rag/data/knowledge/paris/tour_eiffel.txt
```

Contenu :
```
La Tour Eiffel

La Tour Eiffel est une tour de fer puddlé de 330 mètres de hauteur...
```

3. Réindexez :

```python
rag = TravelRAG(docs_path="rag/data/knowledge")
rag.index_documents()  # Réindexe automatiquement
```

### Ajouter des Monuments

1. Créez un dossier dans `rag/data/monuments/`
2. Ajoutez un fichier `info.json` :

```json
{
  "name": "Tour Eiffel",
  "coords": [48.8584, 2.2945],
  "description": "Monument emblématique de Paris",
  "visit_duration": 120
}
```

3. Ajoutez des images (optionnel) :

```
rag/data/monuments/tour_eiffel/
├── info.json
├── image1.jpg
└── image2.jpg
```

---

## 🧪 Tests

### Lancer Tous les Tests

```bash
python rag/tests/test_rag_complete.py
```

### Tests Inclus

- ✅ Import des modules
- ✅ Initialisation du RAG
- ✅ Chargement des documents
- ✅ Questions simples (FR/EN)
- ✅ Cas limites (question vide, longue)
- ✅ Réindexation
- ✅ Génération d'itinéraires
- ✅ Validation de la structure des données

**Résultat** : 9/9 tests passés ✅

---

## 📊 Fonctionnalités

### ✅ Ce qui Fonctionne

- ✅ Recherche vectorielle avec embeddings (sentence-transformers)
- ✅ Recherche par mots-clés (fallback si embeddings indisponibles)
- ✅ Support multilingue (FR/EN/AR)
- ✅ Génération d'itinéraires multi-jours
- ✅ Coordonnées GPS pour affichage carte
- ✅ Persistance des embeddings (cache)
- ✅ API REST avec FastAPI
- ✅ Gestion des erreurs robuste

### ⚠️ Limitations

- ⚠️ LLM non configuré par défaut (fonctionne en mode fallback)
- ⚠️ 1 seul monument configuré (extensible)
- ⚠️ Documents principalement en français

---

## 🐛 Dépannage

### Problème : Tests échouent

**Solution** : Vérifiez que vous êtes dans le bon environnement virtuel :
```bash
.venv\Scripts\activate  # Windows
python rag/tests/test_rag_complete.py
```

### Problème : Embeddings ne se chargent pas

**Solution** : Installez sentence-transformers :
```bash
pip install sentence-transformers
```

### Problème : Ollama ne répond pas

**Solution** : Le système fonctionne sans Ollama (mode fallback). Pour activer Ollama :
```bash
ollama serve
ollama pull deepseek-r1:1.5b
```

---

## 📞 Support

Pour toute question ou problème :
1. Consultez `README.md` pour la documentation complète
2. Consultez `RAPPORT_TESTS.md` pour les résultats de tests
3. Lancez `demo_simple.py` pour voir un exemple fonctionnel

---

## ✨ Prochaines Étapes

1. **Ajouter plus de documents** dans `data/knowledge/`
2. **Configurer plus de monuments** dans `data/monuments/`
3. **Installer Ollama** (optionnel) pour enrichir les réponses
4. **Intégrer dans votre application** avec l'API FastAPI

---

**Version** : 1.0.0  
**Statut** : ✅ Prêt pour production  
**Date** : 24/12/2025

