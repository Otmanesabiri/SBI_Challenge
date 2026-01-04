"""
Test rapide du module RAG
Exécuter avec: python test_quick.py
"""
import sys
sys.path.insert(0, '.')

from pipeline import TravelRAG

print("🧪 Test rapide du module RAG...")
print("-" * 60)

# Initialiser
rag = TravelRAG('data/knowledge')

# Tester
result = rag.ask('Parle-moi du Maroc')

# Afficher
print("✅ RAG fonctionne!")
print(f"\n📚 Documents chargés: {len(rag.docs)}")
print(f"🤖 Embeddings: {'Activés' if rag.use_embeddings else 'Désactivés'}")
print(f"\n💡 Réponse: {result['answer'][:200]}...")
print(f"\n📖 Sources: {len(result['sources'])} document(s)")
print("\n✨ Test réussi!")

