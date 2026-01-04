"""
Démonstration simple du module RAG (sans mode interactif)
Exécuter avec: python demo_simple.py
"""
from pipeline import TravelRAG
from itinerary import ItineraryGenerator

print("=" * 80)
print("🌍 DÉMONSTRATION SIMPLE DU MODULE RAG")
print("=" * 80)

# Initialisation
print("\n📚 Initialisation...")
rag = TravelRAG(docs_path="data/knowledge", persist_path="models/rag_embeddings.npz")
gen = ItineraryGenerator(monuments_path="data/monuments")

print(f"✅ {len(rag.docs)} documents chargés")
print(f"✅ {len(gen.monuments_info)} monuments disponibles")

# Questions
print("\n" + "=" * 80)
print("💬 EXEMPLES DE QUESTIONS")
print("=" * 80)

questions = [
    "Parle-moi du Maroc",
    "Qu'est-ce que Aït Ben Haddou?",
    "Donne-moi des conseils pour visiter une médina",
    "Parle-moi de l'histoire de Paris",
]

for i, question in enumerate(questions, 1):
    print(f"\n❓ Question {i}: {question}")
    result = rag.ask(question, language="fr")
    print(f"💡 Réponse: {result['answer'][:200]}...")
    print(f"📖 Sources: {len(result['sources'])} document(s)")

# Itinéraires
print("\n" + "=" * 80)
print("🗺️  GÉNÉRATION D'ITINÉRAIRE")
print("=" * 80)

monuments = ["tour_eiffel", "louvre", "arc_triomphe"]
itinerary = gen.generate(monuments, days=2)

print(f"\n📅 Itinéraire pour {len(monuments)} monuments sur 2 jours:")
for day in itinerary['itinerary']:
    print(f"   Jour {day['day']}: {day['monuments']} ({day['duration_minutes']} min)")

print("\n✨ Démonstration terminée!")

