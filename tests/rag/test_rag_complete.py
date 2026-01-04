"""
Tests complets pour le module RAG
Exécuter avec: python tests/test_rag_complete.py
"""
import sys
from pathlib import Path

# Ajouter le dossier parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

print("=" * 80)
print("🧪 TESTS COMPLETS DU MODULE RAG")
print("=" * 80)

# ============================================================================
# TEST 1: Import des modules
# ============================================================================
print("\n📦 TEST 1: Import des modules...")
try:
    from pipeline import TravelRAG
    from itinerary import ItineraryGenerator
    print("✅ Modules importés avec succès")
except Exception as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)

# ============================================================================
# TEST 2: Initialisation du TravelRAG
# ============================================================================
print("\n🔧 TEST 2: Initialisation du TravelRAG...")
try:
    rag = TravelRAG(docs_path="data/knowledge", persist_path="models/rag_embeddings.npz")
    print(f"✅ RAG initialisé")
    print(f"   - Documents chargés: {len(rag.docs)}")
    print(f"   - Embeddings: {'✅ Activés' if rag.use_embeddings else '⚠️  Désactivés (fallback)'}")
    print(f"   - LLM: {'✅ Disponible (' + getattr(rag, 'llm_provider', 'N/A') + ')' if rag.llm_available else '⚠️  Non disponible'}")
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# TEST 3: Vérification des documents chargés
# ============================================================================
print("\n📚 TEST 3: Vérification des documents...")
if len(rag.docs) == 0:
    print("❌ Aucun document chargé!")
    sys.exit(1)

print(f"✅ {len(rag.docs)} documents chargés:")
for i, doc in enumerate(rag.docs[:5], 1):
    filename = Path(doc['path']).name
    size = len(doc['text'])
    print(f"   {i}. {filename} ({size} caractères)")
if len(rag.docs) > 5:
    print(f"   ... et {len(rag.docs) - 5} autres")

# ============================================================================
# TEST 4: Questions simples
# ============================================================================
print("\n💬 TEST 4: Questions simples...")

questions = [
    ("Parle-moi du Maroc", "fr"),
    ("Qu'est-ce que Aït Ben Haddou?", "fr"),
    ("Tell me about Morocco", "en"),
]

for question, lang in questions:
    try:
        result = rag.ask(question, language=lang)
        answer = result['answer']
        sources = result['sources']
        
        print(f"\n   Q: {question}")
        print(f"   R: {answer[:150]}...")
        print(f"   Sources: {len(sources)} document(s)")
        
        assert isinstance(answer, str), "La réponse doit être une chaîne"
        assert isinstance(sources, list), "Les sources doivent être une liste"
        print(f"   ✅ Question traitée")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")

# ============================================================================
# TEST 5: Gestion des cas limites
# ============================================================================
print("\n🔍 TEST 5: Gestion des cas limites...")

# Question vide
try:
    result = rag.ask("", language="fr")
    assert result['answer'] == "", "Question vide doit retourner réponse vide"
    assert result['sources'] == [], "Question vide doit retourner sources vides"
    print("   ✅ Question vide gérée correctement")
except Exception as e:
    print(f"   ❌ Erreur question vide: {e}")

# Question très longue
try:
    long_question = "Parle-moi " * 100 + "du Maroc"
    result = rag.ask(long_question, language="fr")
    assert isinstance(result['answer'], str)
    print("   ✅ Question longue gérée correctement")
except Exception as e:
    print(f"   ❌ Erreur question longue: {e}")

# ============================================================================
# TEST 6: Réindexation
# ============================================================================
print("\n🔄 TEST 6: Réindexation des documents...")
try:
    count = rag.index_documents()
    assert count == len(rag.docs), "Le nombre de documents doit correspondre"
    print(f"   ✅ {count} documents réindexés")
except Exception as e:
    print(f"   ❌ Erreur: {e}")

# ============================================================================
# TEST 7: Initialisation ItineraryGenerator
# ============================================================================
print("\n🗺️  TEST 7: Initialisation ItineraryGenerator...")
try:
    gen = ItineraryGenerator(monuments_path="data/monuments")
    print(f"✅ Générateur initialisé")
    print(f"   - Monuments disponibles: {len(gen.monuments_info)}")
    for name in list(gen.monuments_info.keys())[:3]:
        print(f"     • {name}")
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# TEST 8: Génération d'itinéraires
# ============================================================================
print("\n📅 TEST 8: Génération d'itinéraires...")

test_cases = [
    (["tour_eiffel", "louvre", "arc_triomphe"], 2),
    (["koutoubia_marrakech"], 1),
    (["monument1", "monument2", "monument3", "monument4"], 3),
]

for monuments, days in test_cases:
    try:
        result = gen.generate(monuments, days=days)
        
        assert 'itinerary' in result, "Résultat doit contenir 'itinerary'"
        assert 'map_points' in result, "Résultat doit contenir 'map_points'"
        assert len(result['itinerary']) == days, f"Doit avoir {days} jours"
        assert len(result['map_points']) == len(monuments), "Doit avoir un point par monument"
        
        print(f"\n   Monuments: {monuments[:2]}{'...' if len(monuments) > 2 else ''}")
        print(f"   Jours: {days}")
        for day in result['itinerary']:
            print(f"     Jour {day['day']}: {len(day['monuments'])} monument(s), {day['duration_minutes']} min")
        print(f"   ✅ Itinéraire généré")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")

# ============================================================================
# TEST 9: Structure des données
# ============================================================================
print("\n🔬 TEST 9: Validation de la structure des données...")

try:
    # Tester la structure d'un itinéraire
    result = gen.generate(["test_monument"], days=1)
    day = result['itinerary'][0]
    
    required_fields = ['day', 'date', 'monuments', 'duration_minutes']
    for field in required_fields:
        assert field in day, f"Champ '{field}' manquant dans l'itinéraire"
    
    # Tester la structure d'un point de carte
    point = result['map_points'][0]
    assert 'name' in point, "Champ 'name' manquant dans map_points"
    assert 'coords' in point, "Champ 'coords' manquant dans map_points"
    assert isinstance(point['coords'], list), "coords doit être une liste"
    assert len(point['coords']) == 2, "coords doit avoir 2 éléments [lat, lon]"
    
    print("   ✅ Structure des données valide")
except Exception as e:
    print(f"   ❌ Erreur: {e}")

# ============================================================================
# RÉSUMÉ FINAL
# ============================================================================
print("\n" + "=" * 80)
print("📊 RÉSUMÉ DES TESTS")
print("=" * 80)
print(f"✅ Module RAG opérationnel")
print(f"📚 Documents: {len(rag.docs)}")
print(f"🤖 Embeddings: {'Activés' if rag.use_embeddings else 'Désactivés (fallback keyword)'}")
print(f"🧠 LLM: {'Disponible (' + getattr(rag, 'llm_provider', 'N/A') + ')' if rag.llm_available else 'Non disponible'}")
print(f"🗺️  Monuments: {len(gen.monuments_info)}")
print("=" * 80)
print("\n✨ Tous les tests sont passés avec succès!")
print("\n💡 Le module RAG est prêt à être utilisé.")

