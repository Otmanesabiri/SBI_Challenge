# 📦 Installation et Configuration - Module RAG

## 🎯 Prérequis

- **Python** : 3.8 ou supérieur (testé avec Python 3.13)
- **Système** : Windows, Linux, ou macOS
- **Espace disque** : ~500 MB (pour les modèles d'embeddings)

---

## 🚀 Installation Rapide

### Option 1 : Utiliser l'Environnement Existant

Si vous avez déjà un environnement virtuel avec les dépendances installées :

```bash
# Activer l'environnement virtuel
.venv\Scripts\activate  # Windows
# ou
source .venv/bin/activate  # Linux/Mac

# Tester le module
python rag/tests/test_rag_complete.py
```

### Option 2 : Installation Depuis Zéro

```bash
# 1. Créer un environnement virtuel
python -m venv venv

# 2. Activer l'environnement
venv\Scripts\activate  # Windows
# ou
source venv/bin/activate  # Linux/Mac

# 3. Installer les dépendances
cd rag
pip install -r requirements.txt

# 4. Tester
python tests/test_rag_complete.py
```

---

## 📋 Dépendances

Le fichier `requirements.txt` contient :

```
sentence-transformers>=2.2.2    # Embeddings vectoriels
scikit-learn>=1.2               # Calculs de similarité
numpy>=1.23                     # Calculs numériques
python-dotenv>=0.19.0           # Variables d'environnement
requests>=2.28                  # Requêtes HTTP (pour LLM)
fastapi>=0.95                   # API REST (optionnel)
uvicorn>=0.22                   # Serveur ASGI (optionnel)
pydantic>=1.10                  # Validation de données
pytest>=7.0                     # Tests
```

### Installation Manuelle

Si vous préférez installer manuellement :

```bash
pip install sentence-transformers scikit-learn numpy python-dotenv requests
```

Pour l'API (optionnel) :
```bash
pip install fastapi uvicorn pydantic
```

---

## ⚙️ Configuration

### 1. Fichier `.env`

Le fichier `rag/.env` est déjà configuré avec des valeurs par défaut :

```env
# LLM (optionnel)
USE_OLLAMA=1
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=deepseek-r1:1.5b

# RAG
RAG_TOP_K=3
RAG_MAX_TOKENS=512
RAG_TEMPERATURE=0.0
```

**Note** : Le système fonctionne **sans LLM** (mode fallback).

### 2. Configurer Ollama (Optionnel)

Si vous voulez enrichir les réponses avec un LLM local :

```bash
# Installer Ollama
# Télécharger depuis https://ollama.ai

# Lancer Ollama
ollama serve

# Télécharger un modèle
ollama pull deepseek-r1:1.5b
# ou
ollama pull llama2
```

Puis dans `.env` :
```env
USE_OLLAMA=1
OLLAMA_MODEL=deepseek-r1:1.5b
```

### 3. Configurer Azure OpenAI (Optionnel)

Si vous préférez utiliser Azure OpenAI :

```env
USE_OLLAMA=0
AZURE_OPENAI_API_KEY=votre-clé
AZURE_OPENAI_ENDPOINT=https://votre-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=votre-deployment
AZURE_OPENAI_API_VERSION=2024-12-01-preview
```

---

## ✅ Vérification de l'Installation

### Test 1 : Import des Modules

```bash
python -c "from rag.pipeline import TravelRAG; print('✅ Import OK')"
```

### Test 2 : Tests Complets

```bash
python rag/tests/test_rag_complete.py
```

**Résultat attendu** :
```
================================================================================
🧪 TESTS COMPLETS DU MODULE RAG
================================================================================
...
✨ Tous les tests sont passés avec succès!
```

### Test 3 : Démo Simple

```bash
python rag/demo_simple.py
```

**Résultat attendu** :
```
🌍 DÉMONSTRATION SIMPLE DU MODULE RAG
✅ 6 documents chargés
✅ 1 monuments disponibles
...
✨ Démonstration terminée!
```

---

## 🐛 Résolution de Problèmes

### Problème : `ModuleNotFoundError: No module named 'sentence_transformers'`

**Solution** :
```bash
pip install sentence-transformers
```

Si l'installation échoue, installez PyTorch d'abord :
```bash
pip install torch
pip install sentence-transformers
```

### Problème : `ImportError: No module named 'sklearn'`

**Solution** :
```bash
pip install scikit-learn
```

### Problème : Embeddings très lents

**Cause** : Le modèle sentence-transformers se télécharge au premier lancement (~90 MB).

**Solution** : Attendez la fin du téléchargement. Les lancements suivants seront rapides.

### Problème : `FileNotFoundError: data/knowledge`

**Cause** : Vous n'êtes pas dans le bon répertoire.

**Solution** :
```bash
# Depuis le dossier racine du projet
python rag/tests/test_rag_complete.py

# OU depuis le dossier rag
cd rag
python tests/test_rag_complete.py
```

### Problème : Ollama ne répond pas

**Solution** : Le système fonctionne sans Ollama. Pour activer Ollama :
```bash
# Vérifier qu'Ollama est lancé
ollama list

# Si non lancé
ollama serve
```

---

## 📊 Structure des Fichiers

Après installation, vous devriez avoir :

```
rag/
├── pipeline.py              # ✅ Fichier principal
├── itinerary.py             # ✅ Générateur d'itinéraires
├── ollama_llm.py            # ✅ Interface LLM
├── api.py                   # ✅ API FastAPI
├── .env                     # ✅ Configuration
├── requirements.txt         # ✅ Dépendances
├── data/
│   ├── knowledge/           # ✅ 6 documents
│   └── monuments/           # ✅ 1 monument
├── models/                  # ⚠️ Créé au premier lancement
│   └── rag_embeddings.npz   # ⚠️ Créé automatiquement
└── tests/
    └── test_rag_complete.py # ✅ Tests
```

---

## 🎓 Prochaines Étapes

1. ✅ **Tester** : `python rag/tests/test_rag_complete.py`
2. ✅ **Démo** : `python rag/demo_simple.py`
3. 📚 **Lire** : `rag/README.md` pour la documentation complète
4. 💻 **Utiliser** : Voir `rag/GUIDE_UTILISATION.md` pour des exemples

---

## 📞 Support

- **Documentation** : `rag/README.md`
- **Guide d'utilisation** : `rag/GUIDE_UTILISATION.md`
- **Rapport de tests** : `rag/RAPPORT_TESTS.md`

---

**Version** : 1.0.0  
**Date** : 24/12/2025  
**Statut** : ✅ Prêt pour production

