"""
Test des améliorations du RAG - Filtrage et Pertinence
Exécuter avec: python test_rag_improvements.py
"""
import sys
sys.path.insert(0, '.')

from pipeline import TravelRAG

print("=" * 80)
print("🔬 TEST DES AMÉLIORATIONS DU RAG")
print("=" * 80)

# Initialiser
print("\n📚 Initialisation du RAG...")
rag = TravelRAG('data/knowledge')
print(f"✅ {len(rag.docs)} documents chargés")
print(f"🤖 Embeddings: {'Activés' if rag.use_embeddings else 'Désactivés'}")
print(f"🧠 LLM: {'Disponible (' + getattr(rag, 'llm_provider', 'N/A') + ')' if rag.llm_available else 'Non disponible'}")

# Tests de pertinence
print("\n" + "=" * 80)
print("🧪 TESTS DE PERTINENCE ET FILTRAGE")
print("=" * 80)

test_cases = [
    {
        "question": "Parle-moi de la Koutoubia",
        "expected": "Devrait retourner UNIQUEMENT des infos sur la Koutoubia",
        "problem": "❌ AVANT: Mélangeait Koutoubia + Aït Ben Haddou + autres"
    },
    {
        "question": "Qu'est-ce que Aït Ben Haddou?",
        "expected": "Devrait retourner UNIQUEMENT des infos sur Aït Ben Haddou",
        "problem": "❌ AVANT: Mélangeait plusieurs monuments"
    },
    {
        "question": "Parle-moi de l'histoire de Paris",
        "expected": "Devrait retourner des infos sur Paris (histoire complète)",
        "problem": "❌ AVANT: Retournait seulement Tour Eiffel (trop spécifique)"
    },
    {
        "question": "Conseils pour visiter une médina",
        "expected": "Devrait retourner des conseils pratiques",
        "problem": "✅ AVANT: Fonctionnait déjà bien"
    },
    {
        "question": "Quelle est la capitale de l'Australie?",
        "expected": "Devrait dire 'pas d'information' (hors sujet)",
        "problem": "❌ AVANT: Retournait des documents non pertinents"
    }
]

for i, test in enumerate(test_cases, 1):
    print(f"\n{'─' * 80}")
    print(f"Test {i}/{len(test_cases)}")
    print(f"{'─' * 80}")
    print(f"❓ Question: {test['question']}")
    print(f"📋 Attendu: {test['expected']}")
    print(f"⚠️  Problème: {test['problem']}")
    
    try:
        # Test avec seuil par défaut (0.3)
        result = rag.ask(test['question'], language="fr")
        
        print(f"\n📊 RÉSULTATS:")
        print(f"   Documents récupérés: {len(result['sources'])}")
        
        if 'scores' in result and result['scores']:
            print(f"   Scores de similarité:")
            for j, (src, score) in enumerate(zip(result['sources'], result['scores']), 1):
                filename = src.split('/')[-1] if '/' in src else src.split('\\')[-1]
                print(f"      {j}. {filename}: {score:.3f}")
        
        print(f"\n💡 Réponse ({len(result['answer'])} caractères):")
        # Afficher les 300 premiers caractères
        answer_preview = result['answer'][:300]
        if len(result['answer']) > 300:
            answer_preview += "..."
        print(f"{answer_preview}")
        
        # Analyse de la qualité
        print(f"\n✅ ANALYSE:")
        if not result['sources']:
            print(f"   ✅ Aucun document pertinent trouvé (seuil de filtrage actif)")
        elif len(result['sources']) == 1:
            print(f"   ✅ Réponse focalisée sur 1 document (bon filtrage)")
        elif len(result['sources']) <= 2:
            print(f"   ⚠️  2 documents utilisés (vérifier la pertinence)")
        else:
            print(f"   ⚠️  {len(result['sources'])} documents (risque de mélange)")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

# Test avec différents seuils
print("\n" + "=" * 80)
print("🎚️  TEST DES SEUILS DE SIMILARITÉ")
print("=" * 80)

question = "Parle-moi de la Koutoubia"
thresholds = [0.1, 0.3, 0.5, 0.7]

print(f"\n❓ Question: {question}")
print(f"\nTest avec différents seuils de similarité:\n")

for threshold in thresholds:
    result = rag.ask(question, language="fr", similarity_threshold=threshold)
    print(f"Seuil {threshold:.1f}: {len(result['sources'])} document(s) récupéré(s)")
    if 'scores' in result and result['scores']:
        for src, score in zip(result['sources'], result['scores']):
            filename = src.split('/')[-1] if '/' in src else src.split('\\')[-1]
            print(f"   - {filename}: {score:.3f}")

# Résumé
print("\n" + "=" * 80)
print("📊 RÉSUMÉ DES AMÉLIORATIONS")
print("=" * 80)

print("""
✅ AMÉLIORATIONS IMPLÉMENTÉES:

1. 🎯 SEUIL DE SIMILARITÉ (similarity_threshold)
   - Par défaut: 0.3 (filtre les documents non pertinents)
   - Configurable selon vos besoins
   - Évite les réponses hors sujet

2. 📊 SCORES DE SIMILARITÉ VISIBLES
   - Affichage des scores dans les logs
   - Retournés dans result['scores']
   - Permet de déboguer et ajuster le seuil

3. 🎯 FILTRAGE INTELLIGENT
   - Documents en dessous du seuil sont exclus
   - Message clair si aucun document pertinent
   - Évite les mélanges de sujets non liés

4. 🤖 PROMPT LLM AMÉLIORÉ
   - Instructions claires: "Focus sur le document le plus pertinent"
   - Affichage des scores de pertinence au LLM
   - Consignes strictes contre le mélange de sujets

5. 📝 LOGS DÉTAILLÉS
   - Affichage de la question
   - Liste des documents récupérés avec scores
   - Facilite le débogage

RECOMMANDATIONS:

🎚️  Ajuster le seuil selon vos besoins:
   - 0.1-0.2: Très permissif (plus de documents)
   - 0.3-0.4: Équilibré (recommandé) ✅
   - 0.5-0.7: Strict (seulement documents très pertinents)
   - 0.8+: Très strict (risque de ne rien trouver)

🧠 Avec LLM:
   - Le LLM aide à synthétiser et filtrer
   - Meilleure qualité de réponse
   - Recommandé pour production

📚 Sans LLM (mode actuel):
   - Concaténation des documents filtrés
   - Fonctionne bien avec bon seuil
   - Plus rapide, moins de coût
""")

print("\n✨ Tests terminés!")

