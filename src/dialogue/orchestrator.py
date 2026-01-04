import logging
import json
from pathlib import Path
from typing import Optional, Dict, Any, List

from src.vision.recognizer import MonumentRecognizer
from src.rag.pipeline import TravelRAG
from src.rag.itinerary import ItineraryGenerator
from src.tts.engine import TTSEngine
from src.stt.service import STTService
from .utils import classify_intent, extract_city_from_text

logger = logging.getLogger(__name__)

class DialogueOrchestrator:
    """
    Coordinates interactions between UI, Vision, STT, RAG, and TTS modules.
    """
    
    def __init__(self):
        logger.info("Initializing Dialogue Orchestrator...")
        
        # Initialize modules gracefully
        self.stt = None
            
        try: 
            self.vision = MonumentRecognizer()
            logger.info("Vision initialized")
        except Exception as e: 
            logger.warning(f"Vision initialization failed: {e}")
            self.vision = None
            
        try: 
            self.rag = TravelRAG()
            logger.info("RAG initialized")
        except Exception as e: 
            logger.warning(f"RAG initialization failed: {e}")
            self.rag = None
            
        try: 
            self.itinerary = ItineraryGenerator() 
            logger.info("Itinerary initialized")
        except Exception as e: 
            logger.warning(f"Itinerary initialization failed: {e}")
            self.itinerary = None
            
        try: 
            self.tts = TTSEngine()
            logger.info("TTS initialized")
        except Exception as e: 
            logger.warning(f"TTS initialization failed: {e}")
            self.tts = None

        try:
            self.stt = STTService()
            logger.info("STT initialized")
        except Exception as e:
            logger.warning(f"STT initialization failed: {e}")
            self.stt = None

    async def process(self, 
                      text: Optional[str] = None,
                      image_path: Optional[str] = None, 
                      audio_path: Optional[str] = None,
                      context: Optional[Dict] = None,
                      language: str = "fr") -> Dict[str, Any]:
        """
        Process a user request (text, image, or audio) and generate a multimodal response.
        """
        context = context or {}
        response_text = ""
        map_data = None
        updated_context = context.copy()
        intent = "UNKNOWN"
        
        # 1. Process Audio (STT via SpeechRecognition)
        if audio_path and self.stt:
            transcription = self.stt.transcribe(audio_path, language=language)
            if transcription:
                logger.info(f"STT Transcription: {transcription}")
                if text:
                    text += f" {transcription}"
                else:
                    text = transcription

        # 2. Process Image (Vision)
        vision_text = None
        if image_path and self.vision:
            logger.info(f"Processing image: {image_path}")
            vision_results = self.vision.recognize(image_path, top_k=1)
            
            if vision_results:
                top_result = vision_results[0]
                score = top_result.get("score", 0.0)
                monument = top_result.get("monument", "Inconnu")
                
                logger.info(f"Vision result: {monument} ({score})")
                
                # Confidence Threshold
                if score > 0.4:
                    updated_context["monument"] = monument
                    intent = "IMAGE_RECOGNITION"
                    vision_text = f"Je reconnais {monument}."
                else:
                    vision_text = "Je ne suis pas sûr de reconnaître ce lieu."
            else:
                vision_text = None
        
        # 3. Process Text (Intent Analysis) - OR use Vision result if no text
        if text:
            # Optimization: Check for simple greetings/short texts to skip RAG/LLM
            text_lower = text.strip().lower()
            simple_responses = {
                "hi": "Hello! How can I help you with your trip to Morocco?",
                "hello": "Hello! Ready to explore Morocco?",
                "bonjour": "Bonjour ! Prêt à découvrir le Maroc ?",
                "salut": "Salut ! Que puis-je faire pour vous ?",
                "merci": "Je vous en prie !",
                "thanks": "You're welcome!",
                "bye": "Au revoir ! Bon voyage !",
                "au revoir": "Au revoir !",
            }
            
            if text_lower in simple_responses:
                response_text = simple_responses[text_lower]
                intent = "GREETING"
            else:
                # Simple Intent Classification
                intent = classify_intent(text)
                logger.info(f"Detected intent: {intent}")
                
                if intent == "LOCATION":
                    # User asks for location of a monument
                    prev_monument = updated_context.get("monument")
                    
                    if prev_monument:
                        # Give location of recognized monument
                        if self.itinerary:
                            location_info = self.itinerary.get_directions_to_monument(
                                prev_monument,
                                user_location=updated_context.get("user_location")
                            )
                            
                            if "error" not in location_info:
                                city = location_info.get("city", "")
                                coords = location_info.get("coords", [])
                                
                                if location_info.get("needs_user_location"):
                                    response_text = f"{prev_monument} se trouve à {city}. Souhaitez-vous un itinéraire depuis votre position ?"
                                    updated_context["awaiting_location"] = prev_monument
                                else:
                                    dist = location_info.get("distance_km", 0)
                                    time = location_info.get("travel_time_minutes", 0)
                                    direction = location_info.get("directions_text", "")
                                    response_text = f"{prev_monument} est à {dist} km ({time} min). {direction}"
                                
                                # Ajouter au contexte map
                                map_data = {
                                    "type": "location",
                                    "monument": location_info
                                }
                        else:
                            response_text = f"{prev_monument} est un monument au Maroc. Activez votre géolocalisation pour un itinéraire."
                    else:
                        response_text = "De quel monument souhaitez-vous connaître la localisation ?"
                
                elif intent == "NAVIGATION":
                    # User wants directions to a monument
                    prev_monument = updated_context.get("monument")
                    user_location = updated_context.get("user_location")
                    
                    if prev_monument and self.itinerary:
                        directions = self.itinerary.get_directions_to_monument(
                            prev_monument,
                            user_location=user_location
                        )
                        
                        if "error" not in directions and not directions.get("needs_user_location"):
                            response_text = directions.get("directions_text", "Itinéraire disponible.")
                            map_data = {
                                "type": "navigation",
                                "route": directions
                            }
                        else:
                            response_text = "Partagez votre position pour recevoir un itinéraire personnalisé."
                            updated_context["awaiting_location"] = prev_monument
                    else:
                        response_text = "Vers quel monument souhaitez-vous vous rendre ?"
                
                elif intent == "ITINERARY":
                    # Check for context (previous monument or just recognized)
                    prev_monument = updated_context.get("monument")
                    user_location = updated_context.get("user_location")
                    
                    if prev_monument:
                        # Contextual Itinerary around the monument
                        response_text = f"Voici une proposition d'itinéraire autour de {prev_monument}."
                        
                        # Use ItineraryGenerator
                        if self.itinerary:
                            # Contextual: "Around the monument"
                            # Get suggestions
                            suggestions = self.itinerary.suggest_nearby(prev_monument, n=3)
                            monuments_list = [prev_monument] + suggestions
                            
                            # Si position utilisateur disponible, utiliser itinéraire depuis position
                            if user_location:
                                itinerary_data = self.itinerary.generate_route_from_location(
                                    user_location,
                                    monuments_list,
                                    days=1
                                )
                            else:
                                itinerary_data = self.itinerary.generate(monuments_list, days=1)
                            
                            # Add metadata to indicate it's a context-based itinerary
                            itinerary_data["context"] = f"Autour de {prev_monument}"
                            map_data = itinerary_data
                    else:
                        # Global/General Itinerary - Extract city from text
                        from .utils import extract_city_from_text
                        requested_city = extract_city_from_text(text)
                        
                        if requested_city:
                            # User specified a city
                            response_text = f"Voici une proposition d'itinéraire pour découvrir {requested_city}."
                            
                            if self.itinerary:
                                # Get monuments for the requested city
                                city_monuments = []
                                for monument_key, monument_info in self.itinerary.monuments_info.items():
                                    if monument_info.get("city") == requested_city:
                                        city_monuments.append(monument_key)
                                
                                if city_monuments:
                                    # Limit to 4-5 monuments
                                    selected_monuments = city_monuments[:5]
                                    
                                    if user_location:
                                        itinerary_data = self.itinerary.generate_route_from_location(
                                            user_location,
                                            selected_monuments,
                                            days=1
                                        )
                                    else:
                                        itinerary_data = self.itinerary.generate(selected_monuments, days=1)
                                    
                                    map_data = itinerary_data
                                else:
                                    # No monuments found for this city
                                    response_text = f"Je n'ai pas encore de monuments pour {requested_city} dans ma base. Puis-je vous proposer Marrakech, Rabat ou Fès ?"
                        else:
                            # No city specified, ask user or default to popular city
                            response_text = "Quelle ville souhaitez-vous visiter au Maroc ? (Marrakech, Rabat, Casablanca, Fès, Tanger...)"
                        
                else: # CULTURAL / General Chat
                    # If we just recognized an image AND the text is essentially empty or generic, we might want to default to explaining the image.
                    # But here 'text' IS present (e.g. "Bonjour" or "C'est quoi ?").
                    
                    # If text is generic "C'est quoi ?" or "Dis m'en plus", we rely on context["monument"]
                    # But our RAG .ask() method doesn't take context explicitly yet, it takes a string question.
                    # So we might need to augment the question if context exists and question is ambiguous.
                    # For now, let's trust the RAG to handle the text. 
                    # If the user says "Bonjour", RAG handles it.
                    # If user says "C'est quoi ?", RAG might struggle if it doesn't know 'what'.
                    
                    # Let's check if we have a monument in context to augment the query?
                    # For simplicity, we just pass the text.
                    
                    if self.rag:
                        # If we just found a monument but the user asked something else, we might want to mention it?
                        # But if the user says "Bonjour", we just want "Bonjour...".
                        rag_response = self.rag.ask(text, language=language)
                        response_text = rag_response.get("answer", "Je n'ai pas trouvé d'information.")
                    else:
                        response_text = "Le service de connaissance (RAG) est indisponible."
        
        elif vision_text:
            # If NO text was provided, but we recognized an image, describe the image
            # Fetch details from RAG
            monument = updated_context.get("monument")
            if monument and self.rag:
                 # Sanitize monument name for LLM query - avoid content filter triggers
                 safe_query = f"Décris ce site touristique marocain: {monument}. Information pour visiteurs."
                 rag_response = self.rag.ask(safe_query, language=language)
                 response_text = rag_response.get("answer", f"C'est {monument}.")
            else:
                 response_text = vision_text

        if not response_text:
            response_text = "Je n'ai pas compris. Pouvez-vous répéter ?"

        # 4. Generate Audio (TTS)
        audio_output = None
        if self.tts and response_text:
            try:
                # Use cache to perform faster, force male voice
                audio_output = self.tts.synthesize(response_text, language=language, use_cache=True, voice="male")
            except Exception as e:
                logger.error(f"TTS Failed: {e}")

        result = {
            "text": response_text,
            "user_text": text,
            "audio": audio_output,
            "map_data": map_data,
            "context": updated_context,
            "intent": intent
        }
        
        return result

    async def process_stream(self, 
                      text: Optional[str] = None,
                      image_path: Optional[str] = None, 
                      audio_path: Optional[str] = None,
                      context: Optional[Dict] = None,
                      language: str = "fr"):
        """
        Streaming version of process(). Yields JSON chunks.
        """
        context = context or {}
        updated_context = context.copy()
        
        # 1. Process Audio (STT)
        if audio_path and self.stt:
            transcription = self.stt.transcribe(audio_path, language=language)
            if transcription:
                logger.info(f"STT Transcription: {transcription}")
                yield json.dumps({"type": "transcription", "content": transcription}) + "\n"
                if text:
                    text += f" {transcription}"
                else:
                    text = transcription

        # 2. Process Image (Vision)
        recognized_monument = None
        vision_text_prefix = ""
        
        if image_path and self.vision:
            vision_results = self.vision.recognize(image_path, top_k=1)
            if vision_results:
                top_result = vision_results[0]
                score = top_result.get("score", 0.0)
                monument = top_result.get("monument", "Inconnu")
                
                # Higher threshold to avoid false positives on personal photos
                if score > 0.6:
                    recognized_monument = monument
                    updated_context["monument"] = monument
                    vision_text_prefix = f"Je reconnais {monument}.\n\n"
                    yield json.dumps({"type": "text_chunk", "content": vision_text_prefix}) + "\n"
                    yield json.dumps({"type": "vision", "content": monument}) + "\n"
                else:
                    vision_text_prefix = "Je ne suis pas sûr de reconnaître ce lieu. Est-ce une photo personnelle ?"
                    yield json.dumps({"type": "text_chunk", "content": vision_text_prefix}) + "\n"

        # 3. RAG Streaming
        full_text_for_tts = vision_text_prefix.strip() + " "
        
        # Decide if we need to query RAG
        query = None
        if recognized_monument:
            if text and text.strip():
                # User asked something specific - sanitize query
                query = f"Information touristique: {text}"
                if recognized_monument.lower() not in text.lower():
                    query += f" (site: {recognized_monument})"
            else:
                # Default info - use safe tourism-focused query
                query = f"Décris ce site touristique marocain pour les visiteurs: {recognized_monument}"
        elif text and text.strip():
            # Text only (or unrecognized image)
            query = text
        
        if query:
            if self.rag:
                for chunk in self.rag.ask_stream(query, language=language):
                    full_text_for_tts += chunk
                    yield json.dumps({"type": "text_chunk", "content": chunk}) + "\n"
            else:
                err = "RAG indisponible."
                full_text_for_tts += err
                yield json.dumps({"type": "text_chunk", "content": err}) + "\n"
        
        # 4. TTS
        if self.tts and full_text_for_tts.strip():
            try:
                audio_output = self.tts.synthesize(full_text_for_tts, language=language, use_cache=True, voice="male")
                if audio_output:
                    yield json.dumps({"type": "audio", "content": audio_output}) + "\n"
            except Exception as e:
                logger.error(f"TTS Failed: {e}")
        
        else:
            # Fallback if no text and no vision result (or vision failed silently before fix)
            fallback_text = "Je n'ai pas compris. Pouvez-vous répéter ou envoyer une image plus claire ?"
            yield json.dumps({"type": "text_chunk", "content": fallback_text}) + "\n"
            if self.tts:
                 audio_output = self.tts.synthesize(fallback_text, language=language, use_cache=True)
                 if audio_output:
                     yield json.dumps({"type": "audio", "content": audio_output}) + "\n"
