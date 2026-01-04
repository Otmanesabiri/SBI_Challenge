import asyncio
import os
import sys

# Ensure src is in path
sys.path.append(os.path.abspath("."))

from src.dialogue.orchestrator import DialogueOrchestrator

async def main():
    print("Initializing Orchestrator...")
    orch = DialogueOrchestrator()
    
    # 1. Test Text (General)
    print("\n--- Test 1: General Question ---")
    res = await orch.process(text="Qui a construit la tour Hassan ?", language="fr")
    print(f"Response: {res['text']}")
    print(f"Intent: {res.get('intent')}")
    
    # 1.5 Test Greeting (General conversation)
    print("\n--- Test 1.5: Greeting ---")
    res = await orch.process(text="Bonjour, ça va ?", language="fr")
    print(f"Response: {res['text']}")
    
    # 1.6 Test Specific Monument (Ranking Check)
    print("\n--- Test 1.6: Bab Boujloud ---")
    res = await orch.process(text="tu connais bab boujloud au maroc", language="fr")
    print(f"Response: {res['text'][:100]}...") # Print start to verify
    print(f"Sources: {res.get('context')}") # Note: Orchestrator currently doesn't return sources in top level dict, but they are in the text usually.
    # Actually orch returns result dict which has 'text', 'map_data' etc. RAG logic puts sources in text for orch.
    print("\n--- Test 2: Itinerary (No Context) ---")
    res = await orch.process(text="Fais moi un itinéraire.", language="fr")
    print(f"Response: {res['text']}")
    print(f"Map Data: {res.get('map_data')}")
    
    # 3. Test Text (Itinerary with context)
    print("\n--- Test 3: Itinerary (With Context) ---")
    # Simulate context set by previous image recognition
    context = {"monument": "Tour Eiffel"} 
    res = await orch.process(text="Qu'est-ce qu'on peut visiter autour ?", context=context, language="fr")
    print(f"Response: {res['text']}")
    print(f"Map Data: {res.get('map_data')}")
    print(f"Context: {res.get('context')}")

    # 4. Test Greeting with Context (ensure it doesn't just describe the monument)
    print("\n--- Test 4: Greeting with Context ---")
    res = await orch.process(text="Bonjour", context={"monument": "Aït Ben Haddou"}, language="fr")
    print(f"Response: {res['text']}")

    # 6. Test User's Failing Example (Hassan 2)
    print("\n--- Test 6: Hassan 2 (Should not return Chellah) ---")
    res = await orch.process(text="donnez des info sur monument hassan 2", language="fr")
    print(f"Response: {res['text'][:200]}...")

    # 7. Test Generic Question (Should be LLM)
    print("\n--- Test 7: Generic Question (Morocco) ---")
    res = await orch.process(text="tu connait le maroc ?", language="fr")
    print(f"Response: {res['text'][:200]}...")
    
    # 8. Test Typo (Boujoloud)
    print("\n--- Test 8: Typo (Boujoloud) ---")
    res = await orch.process(text="tu connait bab boujoloud ?", language="fr")
    print(f"Response: {res['text'][:200]}...")

if __name__ == "__main__":
    asyncio.run(main())
