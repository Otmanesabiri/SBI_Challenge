"""
Démonstration du module RAG - AI Travel Avatar
Exécuter avec: python demo.py
"""
from pipeline import TravelRAG
from itinerary import ItineraryGenerator

print("=" * 80)
print("🌍 DÉMONSTRATION DU MODULE RAG - AI TRAVEL AVATAR")
print("=" * 80)

# ============================================================================
# 1. Initialisation du RAG
# ============================================================================
print("\n📚 Initialisation du système RAG...")
rag = TravelRAG(docs_path="data/knowledge", persist_path="models/rag_embeddings.npz")
print(f"✅ {len(rag.docs)} documents chargés")
print(f"   Embeddings: {'✅ Activés' if rag.use_embeddings else '⚠️  Désactivés'}")
print(f"   LLM: {'✅ ' + getattr(rag, 'llm_provider', 'N/A') if rag.llm_available else '⚠️  Non disponible'}")

# ============================================================================
# 2. Questions touristiques
# ============================================================================
print("\n" + "=" * 80)
print("💬 QUESTIONS TOURISTIQUES")
print("=" * 80)

questions = [
    "Parle-moi du Maroc et de ses attractions principales",
    "Qu'est-ce que Aït Ben Haddou?",
    "Donne-moi des conseils pour visiter une médina",
    "Quelle est l'histoire de la mosquée Hassan II?",
]

for i, question in enumerate(questions, 1):
    print(f"\n❓ Question {i}: {question}")
    result = rag.ask(question, language="fr")
    
    print(f"\n💡 Réponse:")
    print(f"{result['answer'][:300]}...")
    print(f"\n📖 Sources: {len(result['sources'])} document(s)")
    for source in result['sources']:
        print(f"   - {source}")
    print("-" * 80)

# ============================================================================
# 3. Génération d'itinéraires
# ============================================================================
print("\n" + "=" * 80)
print("🗺️  GÉNÉRATION D'ITINÉRAIRES")
print("=" * 80)

gen = ItineraryGenerator(monuments_path="data/monuments")
print(f"✅ {len(gen.monuments_info)} monuments disponibles")

# Exemple 1: Itinéraire Paris 2 jours
print("\n📅 Exemple 1: Paris - 2 jours")
monuments_paris = ["tour_eiffel", "louvre", "arc_triomphe", "notre_dame"]
itinerary = gen.generate(monuments_paris, days=2)

for day in itinerary['itinerary']:
    print(f"\n   Jour {day['day']} ({day['date']}):")
    print(f"   Monuments: {', '.join(day['monuments'])}")
    print(f"   Durée estimée: {day['duration_minutes']} minutes")

print(f"\n   📍 Points GPS: {len(itinerary['map_points'])} monuments")

# Exemple 2: Itinéraire Maroc 3 jours
print("\n📅 Exemple 2: Maroc - 3 jours")
monuments_maroc = ["koutoubia_marrakech", "hassan_ii_casablanca", "ait_ben_haddou"]
itinerary = gen.generate(monuments_maroc, days=3)

for day in itinerary['itinerary']:
    print(f"\n   Jour {day['day']} ({day['date']}):")
    print(f"   Monuments: {', '.join(day['monuments'])}")
    print(f"   Durée estimée: {day['duration_minutes']} minutes")

# ============================================================================
# 4. Utilisation interactive
# ============================================================================
print("\n" + "=" * 80)
print("🎯 MODE INTERACTIF")
print("=" * 80)
print("\nVous pouvez maintenant poser vos propres questions!")
print("(Tapez 'quit' pour quitter)\n")

while True:
    try:
        question = input("❓ Votre question: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q', 'quitter']:
            print("\n👋 Au revoir!")
            break
        
        if not question:
            continue
        
        result = rag.ask(question, language="fr")
        print(f"\n💡 Réponse:")
        print(result['answer'])
        print(f"\n📖 Sources: {', '.join([s.split('\\')[-1] for s in result['sources']])}")
        print("-" * 80 + "\n")
        
    except KeyboardInterrupt:
        print("\n\n👋 Au revoir!")
        break
    except Exception as e:
        print(f"\n❌ Erreur: {e}\n")

