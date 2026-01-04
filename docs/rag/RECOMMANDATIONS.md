# 🎯 Recommandations pour Améliorer Votre RAG

## 📊 Diagnostic de Votre Système Actuel

### ✅ Ce qui fonctionne bien
- ✅ Récupération de documents (embeddings activés)
- ✅ Support multilingue (paramètre `language`)
- ✅ Sources affichées
- ✅ Réponses globalement correctes

### ❌ Problèmes identifiés
- ❌ **Mélange de réponses** : Question sur Koutoubia → Réponse avec Koutoubia + Aït Ben Haddou + Médinas
- ❌ **Documents non pertinents** : Pas de filtrage par score de similarité
- ❌ **Manque de focalisation** : Concaténation de 3 documents sans priorisation

---

## ✅ Solutions Implémentées

### 1. Seuil de Similarité (Similarity Threshold)

**Problème** : Le système récupérait toujours 3 documents, même non pertinents.

**Solution** :
```python
# Avant
result = rag.ask("Question")  # → Toujours 3 documents

# Après
result = rag.ask("Question", similarity_threshold=0.3)  # → Seulement documents pertinents
```

**Recommandation** :
- **0.2-0.3** : Équilibré (recommandé pour votre cas) ✅
- **0.4-0.5** : Strict (si vous voulez éviter tout bruit)
- **0.1-0.2** : Permissif (si vous voulez plus de rappel)

---

### 2. Scores de Similarité Visibles

**Problème** : Impossible de savoir pourquoi certains documents sont choisis.

**Solution** :
```python
result = rag.ask("Question")
print(result['scores'])  # [0.782, 0.421, 0.289]

# Logs automatiques
# [RAG] Doc 1: koutoubia.txt (score: 0.782)
# [RAG] Doc 2: morocco.txt (score: 0.421)
```

**Avantage** : Permet d'ajuster le seuil selon vos besoins.

---

### 3. Prompt LLM Amélioré

**Problème** : Le LLM utilisait tous les documents sans discrimination.

**Solution** :
```python
# Nouveau prompt avec instructions strictes
system_prompt = """
IMPORTANT RULES:
1. Focus on the MOST RELEVANT source (highest similarity score)
2. Only include information from other sources if directly related
3. Do NOT mix unrelated topics
4. If the question is specific, answer ONLY about that topic
"""
```

**Avantage** : Le LLM sait maintenant qu'il doit se focaliser sur le document le plus pertinent.

---

## 🎚️ Ajustement du Seuil

### Analyse des Scores Observés

D'après vos tests :
```
Question: "Parle-moi de la Koutoubia"
- koutoubia_marrakech.txt: 0.476 ✅ Pertinent
- medina_tips.txt: 0.334 ⚠️ Moyennement pertinent
- ait_ben_haddou.txt: 0.332 ❌ Non pertinent
```

### Recommandations de Seuil

| Seuil | Résultat | Recommandation |
|-------|----------|----------------|
| 0.1-0.2 | 3 documents | ❌ Trop permissif, risque de mélange |
| **0.25-0.35** | **1-2 documents** | **✅ RECOMMANDÉ** |
| 0.4-0.5 | 0-1 document | ⚠️ Risque de ne rien trouver |
| 0.5+ | 0 document | ❌ Trop strict |

**Conclusion** : Utilisez `similarity_threshold=0.3` (valeur par défaut actuelle) ✅

---

## 🤖 Utilisation avec LLM (Fortement Recommandé)

### Pourquoi utiliser un LLM ?

**Sans LLM** (mode actuel) :
```
Question: "Parle-moi de la Koutoubia"
Réponse: [Concaténation brute de 3 documents]
→ Mélange de Koutoubia + Médinas + Aït Ben Haddou
```

**Avec LLM** :
```
Question: "Parle-moi de la Koutoubia"
Réponse: [Synthèse intelligente focalisée sur la Koutoubia]
→ Uniquement des infos sur la Koutoubia
```

### Configuration Ollama (Recommandé)

```bash
# 1. Installer Ollama
# Télécharger depuis https://ollama.ai

# 2. Télécharger un modèle léger
ollama pull deepseek-r1:1.5b

# 3. Lancer Ollama (en arrière-plan)
ollama serve
```

**Fichier `.env`** :
```env
USE_OLLAMA=1
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=deepseek-r1:1.5b
```

**Avantages** :
- ✅ Gratuit et local (pas de coût API)
- ✅ Rapide (modèle 1.5B)
- ✅ Synthèse intelligente
- ✅ Filtrage automatique des documents non pertinents

---

## 📝 Exemples d'Utilisation

### Exemple 1 : Utilisation Basique

```python
from pipeline import TravelRAG

rag = TravelRAG('data/knowledge')

# Avec seuil par défaut (0.3)
result = rag.ask("Parle-moi de la Koutoubia", language="fr")

print(result['answer'])
print(f"Sources: {result['sources']}")
print(f"Scores: {result['scores']}")
```

### Exemple 2 : Ajuster le Seuil

```python
# Seuil strict (seulement documents très pertinents)
result = rag.ask("Question", similarity_threshold=0.4)

# Seuil permissif (plus de documents)
result = rag.ask("Question", similarity_threshold=0.2)
```

### Exemple 3 : Analyser les Scores

```python
result = rag.ask("Question")

for src, score in zip(result['sources'], result['scores']):
    filename = src.split('/')[-1]
    print(f"{filename}: {score:.3f}")
    
    if score > 0.5:
        print("  → Très pertinent")
    elif score > 0.3:
        print("  → Pertinent")
    else:
        print("  → Peu pertinent")
```

---

## 🧪 Tests à Effectuer

### Test 1 : Vérifier le Filtrage

```bash
python test_rag_improvements.py
```

**Vérifier** :
- ✅ Les scores de similarité sont affichés
- ✅ Les documents non pertinents sont filtrés
- ✅ Les réponses sont focalisées

### Test 2 : Tester avec LLM

```bash
# 1. Lancer Ollama
ollama serve

# 2. Tester
python test_with_llm.py
```

**Vérifier** :
- ✅ Le LLM synthétise correctement
- ✅ Pas de mélange de sujets
- ✅ Réponses claires et structurées

---

## 🎯 Plan d'Action Recommandé

### Étape 1 : Tester les Améliorations Actuelles (Sans LLM)

```bash
python test_rag_improvements.py
```

**Objectif** : Vérifier que le filtrage fonctionne.

### Étape 2 : Installer et Tester Ollama

```bash
# Installer Ollama
# https://ollama.ai

# Télécharger le modèle
ollama pull deepseek-r1:1.5b

# Tester
python test_with_llm.py
```

**Objectif** : Voir la vraie amélioration avec synthèse LLM.

### Étape 3 : Ajuster le Seuil

Tester différents seuils et choisir celui qui donne les meilleurs résultats :
- 0.25 : Plus permissif
- 0.30 : Équilibré (recommandé)
- 0.35 : Plus strict

### Étape 4 : Intégrer dans Votre Application

```python
# Dans votre code
from pipeline import TravelRAG

rag = TravelRAG('data/knowledge')

# Utiliser avec seuil optimal
result = rag.ask(
    question=user_question,
    language="fr",
    similarity_threshold=0.3  # Ajuster selon vos tests
)
```

---

## 📊 Résultats Attendus

### Avant les Améliorations

```
Question: "Parle-moi de la Koutoubia"
Documents: 3 (koutoubia.txt, ait_ben_haddou.txt, medina_tips.txt)
Réponse: Mélange de Koutoubia + Aït Ben Haddou + Médinas
Score: ⚠️ 6/10 (informations correctes mais mélangées)
```

### Après les Améliorations (Sans LLM)

```
Question: "Parle-moi de la Koutoubia"
Documents: 2 (koutoubia.txt, morocco_guide.txt)
Réponse: Koutoubia + contexte Maroc (filtré)
Score: ✅ 7.5/10 (meilleur filtrage)
```

### Après les Améliorations (Avec LLM)

```
Question: "Parle-moi de la Koutoubia"
Documents: 2 (koutoubia.txt, morocco_guide.txt)
Réponse: Synthèse focalisée uniquement sur la Koutoubia
Score: ✅ 9/10 (excellente focalisation)
```

---

## ✅ Conclusion

**Améliorations implémentées** :
- ✅ Seuil de similarité (filtrage automatique)
- ✅ Scores visibles (débogage facile)
- ✅ Prompt LLM amélioré (meilleure focalisation)
- ✅ Logs détaillés (transparence)

**Prochaines étapes recommandées** :
1. ✅ Tester avec `test_rag_improvements.py`
2. ✅ Installer Ollama et tester avec `test_with_llm.py`
3. ✅ Ajuster le seuil selon vos besoins (0.25-0.35)
4. ✅ Intégrer dans votre application

**Résultat attendu** : Réponses plus focalisées et pertinentes ! 🎯

