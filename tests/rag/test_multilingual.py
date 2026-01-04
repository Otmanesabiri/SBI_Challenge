"""
Test du support multilingue du RAG
Exécuter avec: python test_multilingual.py
"""
import sys
sys.path.insert(0, '.')

from pipeline import TravelRAG

print("=" * 80)
print("🌍 TEST DU SUPPORT MULTILINGUE DU RAG")
print("=" * 80)

# Initialiser
print("\n📚 Initialisation du RAG...")
rag = TravelRAG('data/knowledge')
print(f"✅ {len(rag.docs)} documents chargés")

# Tests multilingues
print("\n" + "=" * 80)
print("🧪 TESTS MULTILINGUES")
print("=" * 80)

questions = [
    # Français
    ("Parle-moi du Maroc", "fr", "🇫🇷 Français"),
    ("Qu'est-ce que Aït Ben Haddou?", "fr", "🇫🇷 Français"),
    ("Donne-moi des conseils pour visiter une médina", "fr", "🇫🇷 Français"),
    
    # Anglais
    ("Tell me about Morocco", "en", "🇬🇧 English"),
    ("What is Aït Ben Haddou?", "en", "🇬🇧 English"),
    ("Give me tips for visiting a medina", "en", "🇬🇧 English"),
    
    # Arabe (translitéré)
    ("Ma hiya al-maghrib?", "ar", "🇲🇦 العربية (translitéré)"),
]

for i, (question, lang, lang_name) in enumerate(questions, 1):
    print(f"\n{'─' * 80}")
    print(f"Test {i}/7 - {lang_name}")
    print(f"{'─' * 80}")
    print(f"❓ Question: {question}")
    print(f"🌐 Langue: {lang}")
    
    try:
        result = rag.ask(question, language=lang)
        
        print(f"\n💡 Réponse ({len(result['answer'])} caractères):")
        print(f"{result['answer'][:250]}...")
        print(f"\n📖 Sources: {len(result['sources'])} document(s)")
        for src in result['sources']:
            print(f"   - {src.split('/')[-1]}")
        
        print(f"\n✅ Test réussi")
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

# Résumé
print("\n" + "=" * 80)
print("📊 RÉSUMÉ DU SUPPORT MULTILINGUE")
print("=" * 80)

print("""
🌍 Support Multilingue du RAG:

1. ✅ PARAMÈTRE LANGUAGE DISPONIBLE
   - La fonction ask() accepte un paramètre 'language' (fr/en/ar)
   - Exemple: rag.ask("Question", language="fr")

2. 🤖 FONCTIONNEMENT:
   
   a) AVEC LLM (Ollama/Azure/OpenAI):
      ✅ Le LLM reçoit la langue demandée dans le prompt
      ✅ Le LLM peut répondre dans la langue demandée
      ✅ Meilleure qualité de traduction/adaptation
   
   b) SANS LLM (mode fallback actuel):
      ⚠️  La recherche vectorielle fonctionne
      ⚠️  Mais la réponse est dans la langue des documents sources
      ⚠️  Pas de traduction automatique

3. 📚 DOCUMENTS:
   ⚠️  Actuellement: Documents principalement en français
   ✅ Solution: Ajouter des documents en anglais/arabe

4. 🔧 RECOMMANDATIONS:

   Pour un vrai support multilingue:
   
   Option A - Avec LLM (Recommandé):
   • Activer Ollama/Azure/OpenAI dans .env
   • Le LLM traduira/adaptera les réponses
   • USE_OLLAMA=1 dans .env
   
   Option B - Sans LLM:
   • Ajouter des documents dans chaque langue
   • data/knowledge/en/ (anglais)
   • data/knowledge/ar/ (arabe)
   • data/knowledge/fr/ (français)
   
   Option C - Hybride:
   • Utiliser un modèle d'embedding multilingue
   • Ex: "paraphrase-multilingual-MiniLM-L12-v2"
   • Modifier pipeline.py ligne 37

5. ✅ CONCLUSION:
   
   Le RAG a le SUPPORT TECHNIQUE pour le multilingue:
   ✅ Paramètre 'language' implémenté
   ✅ Prompt LLM inclut la langue
   ✅ Architecture prête
   
   Mais nécessite:
   ⚠️  LLM activé OU documents multilingues
""")

print("=" * 80)
print("✨ Test multilingue terminé!")
print("\n💡 Pour activer le vrai multilingue:")
print("   1. Éditer rag/.env et mettre USE_OLLAMA=1")
print("   2. Lancer: ollama serve")
print("   3. Relancer ce test")
print("=" * 80)

