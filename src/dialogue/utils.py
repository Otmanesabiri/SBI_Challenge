"""Utility functions for dialogue management, including intent classification."""
from typing import Optional
import re

def classify_intent(text: str, llm=None) -> str:
    """
    Classify the user intent into 'ITINERARY', 'LOCATION', 'NAVIGATION' or 'CULTURAL'.
    
    Args:
        text (str): The user's input text.
        llm: Optional LLM instance to use for classification.
        
    Returns:
        str: Intent type
    """
    # Simple keyword heuristics
    text_lower = text.lower()
    
    # Detect location/navigation requests
    location_keywords = [
        "où", "localisation", "position", "coordonnées", "adresse",
        "comment aller", "comment y aller", "y aller", "direction",
        "trajet pour", "route pour", "chemin pour", "aller à"
    ]
    
    navigation_keywords = [
        "comment aller", "comment y aller", "trajet", "route", "chemin",
        "direction", "m'y rendre", "itinéraire pour", "GPS"
    ]
    
    itinerary_keywords = [
        "itinéraire", "parcours", "visite", "visiter", "voir quoi", 
        "quoi visiter", "planning", "programme", "circuit", "plan", "guide",
        "recommande", "suggère", "propose", "découvrir", "explorer"
    ]
    
    # Check for navigation intent (highest priority)
    for kw in navigation_keywords:
        if kw in text_lower:
            return "NAVIGATION"
    
    # Check for location request
    for kw in location_keywords:
        if kw in text_lower:
            return "LOCATION"
    
    # Check for itinerary request
    for kw in itinerary_keywords:
        if kw in text_lower:
            return "ITINERARY"
            
    # Default to CULTURAL (answering questions)
    return "CULTURAL"


def extract_city_from_text(text: str) -> Optional[str]:
    """
    Extract the city name mentioned in user's text.
    
    Args:
        text (str): The user's input text.
        
    Returns:
        Optional[str]: Detected city name or None
    """
    text_lower = text.lower()
    
    # Moroccan cities with common variants
    city_patterns = {
        "Marrakech": ["marrakech", "marrakesh", "marrakch"],
        "Casablanca": ["casablanca", "casa", "dar el beida"],
        "Rabat": ["rabat"],
        "Fès": ["fes", "fès", "fez"],
        "Tanger": ["tanger", "tangier", "tanja"],
        "Agadir": ["agadir"],
        "Meknès": ["meknes", "meknès", "mekness"],
        "Ouarzazate": ["ouarzazate", "warzazat"],
        "Essaouira": ["essaouira", "mogador"],
        "Chefchaouen": ["chefchaouen", "chaouen", "chefchaouene"],
        "El Jadida": ["el jadida", "jadida", "mazagan"],
    }
    
    for city, variants in city_patterns.items():
        for variant in variants:
            if variant in text_lower:
                return city
    
    return None
