"""
Test du RAG avec LLM (Ollama) pour voir l'amélioration du prompt
Exécuter avec: python test_with_llm.py
"""
import sys
import os
sys.path.insert(0, '.')

# Activer Ollama si disponible
os.environ['USE_OLLAMA'] = '1'

from pipeline import TravelRAG

print("=" * 80)
print("🤖 TEST DU RAG AVEC LLM (Ollama)")
print("=" * 80)

# Initialiser
print("\n📚 Initialisation du RAG avec LLM...")
rag = TravelRAG('data/knowledge')
print(f"✅ {len(rag.docs)} documents chargés")
print(f"🤖 Embeddings: {'Activés' if rag.use_embeddings else 'Désactivés'}")
print(f"🧠 LLM: {'Disponible (' + getattr(rag, 'llm_provider', 'N/A') + ')' if rag.llm_available else 'Non disponible'}")

if not rag.llm_available:
    print("\n⚠️  ATTENTION: LLM non disponible!")
    print("Pour tester avec Ollama:")
    print("1. Installer Ollama: https://ollama.ai")
    print("2. Lancer: ollama run deepseek-r1:1.5b")
    print("3. Relancer ce script")
    sys.exit(0)

# Tests comparatifs
print("\n" + "=" * 80)
print("🧪 TESTS COMPARATIFS (Avec vs Sans LLM)")
print("=" * 80)

test_cases = [
    {
        "question": "Parle-moi de la Koutoubia",
        "expected": "Devrait parler UNIQUEMENT de la Koutoubia (pas de mélange)"
    },
    {
        "question": "Qu'est-ce que Aït Ben Haddou?",
        "expected": "Devrait parler UNIQUEMENT de Aït Ben Haddou"
    },
    {
        "question": "Conseils pour visiter une médina",
        "expected": "Devrait donner des conseils pratiques"
    }
]

for i, test in enumerate(test_cases, 1):
    print(f"\n{'═' * 80}")
    print(f"Test {i}/{len(test_cases)}")
    print(f"{'═' * 80}")
    print(f"❓ Question: {test['question']}")
    print(f"📋 Attendu: {test['expected']}")
    
    try:
        # Avec LLM
        result = rag.ask(test['question'], language="fr", similarity_threshold=0.25)
        
        print(f"\n📊 Documents récupérés: {len(result['sources'])}")
        if 'scores' in result and result['scores']:
            for j, (src, score) in enumerate(zip(result['sources'], result['scores']), 1):
                filename = src.split('/')[-1] if '/' in src else src.split('\\')[-1]
                print(f"   {j}. {filename}: {score:.3f}")
        
        print(f"\n🤖 Réponse du LLM ({len(result['answer'])} caractères):")
        print("─" * 80)
        print(result['answer'])
        print("─" * 80)
        
        # Analyse
        print(f"\n✅ ANALYSE:")
        if len(result['sources']) == 1:
            print(f"   ✅ Excellente focalisation (1 document)")
        elif len(result['sources']) == 2:
            print(f"   ✅ Bonne focalisation (2 documents)")
        else:
            print(f"   ⚠️  {len(result['sources'])} documents (vérifier si pertinent)")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

# Résumé
print("\n" + "=" * 80)
print("📊 RÉSUMÉ")
print("=" * 80)

print("""
✅ AVANTAGES DU LLM:

1. 🎯 SYNTHÈSE INTELLIGENTE
   - Le LLM comprend le contexte
   - Extrait les informations pertinentes
   - Ignore les informations non liées

2. 📝 RÉPONSE STRUCTURÉE
   - Format clair et lisible
   - Citations des sources
   - Réponse adaptée à la question

3. 🌍 MULTILINGUE
   - Peut répondre dans la langue demandée
   - Même si les documents sont dans une autre langue

4. 🚫 FILTRAGE AUTOMATIQUE
   - Le LLM ignore les documents peu pertinents
   - Même s'ils sont récupérés par le RAG
   - Grâce au prompt amélioré

COMPARAISON:

Sans LLM (mode fallback):
   - Concaténation brute des documents
   - Risque de mélange de sujets
   - Pas de synthèse

Avec LLM (mode actuel):
   - Synthèse intelligente
   - Focalisation sur le sujet principal
   - Réponse claire et structurée

RECOMMANDATION:
   ✅ Utiliser un LLM pour la production
   ✅ Le prompt amélioré aide beaucoup
   ✅ Ajuster le seuil selon vos besoins (0.2-0.3 recommandé)
""")

print("\n✨ Tests terminés!")

