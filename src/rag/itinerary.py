"""Advanced itinerary generator with route optimization for Morocco and CAN 2025"""
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
from pathlib import Path
import json
import math


class ItineraryGenerator:
    # Base de données des monuments marocains avec coordonnées GPS réelles
    MOROCCO_MONUMENTS = {
        # Marrakech
        "Jemaa el-Fna": {
            "name": "Jemaa el-Fna",
            "city": "Marrakech",
            "coords": [31.6259, -7.9890],
            "visit_duration": 90,  # minutes
            "category": "place",
            "description": "Place centrale animée avec spectacles de rue"
        },
        "Koutoubia": {
            "name": "Mosquée Koutoubia",
            "city": "Marrakech",
            "coords": [31.6295, -7.9933],
            "visit_duration": 45,
            "category": "monument",
            "description": "Minaret emblématique de Marrakech"
        },
        "Palais Bahia": {
            "name": "Palais Bahia",
            "city": "Marrakech",
            "coords": [31.6217, -7.9813],
            "visit_duration": 60,
            "category": "palace",
            "description": "Palais avec jardins et décors raffinés"
        },
        "Palais El Badi": {
            "name": "Palais El Badi",
            "city": "Marrakech",
            "coords": [31.6189, -7.9866],
            "visit_duration": 60,
            "category": "palace",
            "description": "Ruines spectaculaires d'un ancien palais"
        },
        "Jardin Majorelle": {
            "name": "Jardin Majorelle",
            "city": "Marrakech",
            "coords": [31.6407, -8.0032],
            "visit_duration": 60,
            "category": "garden",
            "description": "Jardin botanique aux couleurs éclatantes"
        },
        "Medersa Ben Youssef": {
            "name": "Médersa Ben Youssef",
            "city": "Marrakech",
            "coords": [31.6318, -7.9882],
            "visit_duration": 45,
            "category": "monument",
            "description": "École coranique richement décorée"
        },
        "Tombeaux Saadiens": {
            "name": "Tombeaux Saadiens",
            "city": "Marrakech",
            "coords": [31.6211, -7.9893],
            "visit_duration": 30,
            "category": "monument",
            "description": "Mausolée royal avec décors somptueux"
        },
        
        # Casablanca
        "Hassan II": {
            "name": "Mosquée Hassan II",
            "city": "Casablanca",
            "coords": [33.6084, -7.6327],
            "visit_duration": 90,
            "category": "monument",
            "description": "Grande mosquée moderne en bord de mer"
        },
        
        # Rabat
        "Mausolee Mohammed V": {
            "name": "Mausolée Mohammed V",
            "city": "Rabat",
            "coords": [34.0233, -6.8249],
            "visit_duration": 45,
            "category": "monument",
            "description": "Monument funéraire royal"
        },
        "Tour Hassan": {
            "name": "Tour Hassan",
            "city": "Rabat",
            "coords": [34.0234, -6.8244],
            "visit_duration": 30,
            "category": "monument",
            "description": "Minaret inachevé historique"
        },
        "Chellah": {
            "name": "Chellah",
            "city": "Rabat",
            "coords": [34.0086, -6.8226],
            "visit_duration": 60,
            "category": "ruins",
            "description": "Site archéologique romain et mérinide"
        },
        
        # Fès
        "Bab Boujloud": {
            "name": "Bab Boujloud",
            "city": "Fès",
            "coords": [34.0643, -4.9782],
            "visit_duration": 15,
            "category": "monument",
            "description": "Porte Bleue emblématique"
        },
        "Medersa Attarine": {
            "name": "Médersa Attarine",
            "city": "Fès",
            "coords": [34.0636, -4.9750],
            "visit_duration": 45,
            "category": "monument",
            "description": "École coranique richement ornée"
        },
        "Tannerie Chouara": {
            "name": "Tannerie Chouara",
            "city": "Fès",
            "coords": [34.0673, -4.9738],
            "visit_duration": 30,
            "category": "artisan",
            "description": "Tanneries traditionnelles colorées"
        },
        
        # Autres villes
        "Ait Ben Haddou": {
            "name": "Aït Ben Haddou",
            "city": "Ouarzazate",
            "coords": [31.0475, -7.1294],
            "visit_duration": 120,
            "category": "unesco",
            "description": "Ksar fortifié UNESCO"
        },
        "Cap Spartel": {
            "name": "Cap Spartel",
            "city": "Tanger",
            "coords": [35.7931, -5.9247],
            "visit_duration": 45,
            "category": "nature",
            "description": "Promontoire face au détroit"
        },
        "Grottes d'Hercule": {
            "name": "Grottes d'Hercule",
            "city": "Tanger",
            "coords": [35.7864, -5.9366],
            "visit_duration": 30,
            "category": "nature",
            "description": "Grottes naturelles légendaires"
        },
        "Kasbah de Tanger": {
            "name": "Kasbah de Tanger",
            "city": "Tanger",
            "coords": [35.7897, -5.8135],
            "visit_duration": 60,
            "category": "monument",
            "description": "Forteresse historique avec vues panoramiques"
        },
        "Medina de Tanger": {
            "name": "Médina de Tanger",
            "city": "Tanger",
            "coords": [35.7831, -5.8108],
            "visit_duration": 90,
            "category": "place",
            "description": "Vieille ville animée avec souks"
        },
        "Place du Grand Socco": {
            "name": "Place du Grand Socco",
            "city": "Tanger",
            "coords": [35.7764, -5.8109],
            "visit_duration": 30,
            "category": "place",
            "description": "Place historique centrale"
        },
        "Citerne Portugaise": {
            "name": "Citerne Portugaise",
            "city": "El Jadida",
            "coords": [33.2316, -8.5007],
            "visit_duration": 30,
            "category": "monument",
            "description": "Réservoir souterrain portugais"
        },
    }
    
    # Stades de la CAN 2025
    CAN_STADIUMS = {
        "Stade Mohammed V": {
            "name": "Stade Mohammed V",
            "city": "Casablanca",
            "coords": [33.5698, -7.6622],
            "visit_duration": 60,
            "category": "stadium",
            "capacity": 67000,
            "description": "Principal stade de la CAN 2025"
        },
        "Grand Stade Marrakech": {
            "name": "Grand Stade de Marrakech",
            "city": "Marrakech",
            "coords": [31.6548, -8.0550],
            "visit_duration": 60,
            "category": "stadium",
            "capacity": 45000,
            "description": "Stade moderne de Marrakech"
        },
        "Stade Prince Moulay Abdellah": {
            "name": "Stade Prince Moulay Abdellah",
            "city": "Rabat",
            "coords": [33.9848, -6.8700],
            "visit_duration": 60,
            "category": "stadium",
            "capacity": 52000,
            "description": "Stade de la capitale"
        },
        "Stade Fes": {
            "name": "Stade de Fès",
            "city": "Fès",
            "coords": [34.0181, -5.0078],
            "visit_duration": 60,
            "category": "stadium",
            "capacity": 45000,
            "description": "Stade de Fès CAN 2025"
        },
        "Stade Agadir": {
            "name": "Stade d'Agadir",
            "city": "Agadir",
            "coords": [30.4011, -9.5983],
            "visit_duration": 60,
            "category": "stadium",
            "capacity": 45000,
            "description": "Stade côtier d'Agadir"
        },
        "Stade Tanger": {
            "name": "Stade de Tanger",
            "city": "Tanger",
            "coords": [35.7473, -5.8976],
            "visit_duration": 60,
            "category": "stadium",
            "capacity": 65000,
            "description": "Grand stade de Tanger"
        },
    }

    def __init__(self, monuments_path: str = "data/monuments"):
        self.monuments_path = Path(monuments_path)
        # Combine monuments et stades
        self.monuments_info = {**self.MOROCCO_MONUMENTS, **self.CAN_STADIUMS}
        
    def _haversine_distance(self, coord1: List[float], coord2: List[float]) -> float:
        """Calcule la distance en km entre deux coordonnées GPS (formule de Haversine)"""
        lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
        lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return 6371 * c  # Rayon de la Terre en km

    def _estimate_travel_time(self, distance_km: float) -> int:
        """Estime le temps de trajet en minutes (50 km/h moyenne en ville)"""
        return int(distance_km / 50 * 60)

    def suggest_nearby(self, monument: str, n: int = 3, max_distance_km: float = 50) -> List[str]:
        """Suggère des monuments à proximité basés sur la distance GPS réelle"""
        if monument not in self.monuments_info:
            # Fallback sur autres monuments de la même ville si possible
            all_mons = list(self.monuments_info.keys())
            return all_mons[:n]
        
        ref_coords = self.monuments_info[monument]["coords"]
        ref_city = self.monuments_info[monument].get("city", "")
        
        distances = []
        for name, info in self.monuments_info.items():
            if name == monument:
                continue
            
            coords = info["coords"]
            dist = self._haversine_distance(ref_coords, coords)
            
            # Bonus pour monuments de la même ville
            same_city_bonus = -10 if info.get("city") == ref_city else 0
            
            distances.append((name, dist + same_city_bonus))
        
        # Trier par distance
        distances.sort(key=lambda x: x[1])
        
        # Filtrer par distance max et retourner top N
        nearby = [name for name, dist in distances if dist <= max_distance_km]
        return nearby[:n]

    def _optimize_route(self, monuments: List[str]) -> List[str]:
        """Optimise l'ordre de visite pour minimiser la distance (nearest neighbor algorithm)"""
        if len(monuments) <= 2:
            return monuments
        
        # Vérifier que tous les monuments existent
        valid_monuments = [m for m in monuments if m in self.monuments_info]
        if not valid_monuments:
            return monuments
        
        # Commencer par le premier monument
        route = [valid_monuments[0]]
        remaining = set(valid_monuments[1:])
        
        while remaining:
            current = route[-1]
            current_coords = self.monuments_info[current]["coords"]
            
            # Trouver le plus proche
            nearest = min(
                remaining,
                key=lambda m: self._haversine_distance(
                    current_coords,
                    self.monuments_info[m]["coords"]
                )
            )
            
            route.append(nearest)
            remaining.remove(nearest)
        
        return route

    def generate(self, monuments: List[str], days: int = 2, optimize: bool = True) -> Dict:
        """Génère un itinéraire optimisé avec calcul de temps et distances réels
        
        Args:
            monuments: Liste des monuments à visiter
            days: Nombre de jours pour l'itinéraire
            optimize: Si True, optimise l'ordre de visite pour minimiser les trajets
            
        Returns:
            Dictionnaire avec itinéraire détaillé, carte, statistiques
        """
        if not monuments:
            return {
                "itinerary": [],
                "map_points": [],
                "total_distance_km": 0,
                "total_duration_hours": 0
            }
        
        # Optimiser l'ordre de visite si demandé
        if optimize:
            monuments = self._optimize_route(monuments)
        
        # Distribution intelligente sur les jours
        itinerary = []
        today = datetime.now().date()
        
        # Grouper par ville pour éviter trop de déplacements
        monuments_by_city = {}
        for m in monuments:
            if m in self.monuments_info:
                city = self.monuments_info[m].get("city", "Unknown")
                if city not in monuments_by_city:
                    monuments_by_city[city] = []
                monuments_by_city[city].append(m)
        
        # Créer les journées
        cities = list(monuments_by_city.keys())
        cities_per_day = max(1, len(cities) // days)
        
        total_distance = 0
        total_visit_time = 0
        total_travel_time = 0
        
        day_idx = 0
        for i in range(0, len(cities), cities_per_day):
            day_cities = cities[i:i + cities_per_day]
            day_monuments = []
            for city in day_cities:
                day_monuments.extend(monuments_by_city[city])
            
            if not day_monuments:
                continue
            
            # Calculer durée et distance pour cette journée
            day_visit_time = 0
            day_travel_time = 0
            day_distance = 0
            
            activities = []
            prev_coords = None
            
            for idx, monument in enumerate(day_monuments):
                info = self.monuments_info.get(monument, {})
                coords = info.get("coords", [0, 0])
                visit_duration = info.get("visit_duration", 60)
                
                day_visit_time += visit_duration
                
                # Calculer trajet depuis le monument précédent
                if prev_coords:
                    distance = self._haversine_distance(prev_coords, coords)
                    travel_time = self._estimate_travel_time(distance)
                    day_distance += distance
                    day_travel_time += travel_time
                    
                    activities.append({
                        "type": "travel",
                        "distance_km": round(distance, 1),
                        "duration_minutes": travel_time
                    })
                
                # Ajouter la visite
                activities.append({
                    "type": "visit",
                    "monument": monument,
                    "name": info.get("name", monument),
                    "coords": coords,
                    "duration_minutes": visit_duration,
                    "category": info.get("category", "monument"),
                    "description": info.get("description", "")
                })
                
                prev_coords = coords
            
            day_total_time = day_visit_time + day_travel_time
            
            itinerary.append({
                "day": day_idx + 1,
                "date": str(today + timedelta(days=day_idx)),
                "cities": day_cities,
                "monuments": day_monuments,
                "activities": activities,
                "visit_duration_minutes": day_visit_time,
                "travel_duration_minutes": day_travel_time,
                "total_duration_minutes": day_total_time,
                "distance_km": round(day_distance, 1),
                "start_time": "09:00",
                "end_time": self._calculate_end_time("09:00", day_total_time)
            })
            
            total_distance += day_distance
            total_visit_time += day_visit_time
            total_travel_time += day_travel_time
            day_idx += 1
        
        # Préparer les points pour la carte
        map_points = []
        for idx, m in enumerate(monuments):
            info = self.monuments_info.get(m, {})
            coords = info.get("coords", [0, 0])
            map_points.append({
                "name": info.get("name", m),
                "coords": coords,
                "order": idx + 1,
                "category": info.get("category", "monument"),
                "description": info.get("description", ""),
                "visit_duration": info.get("visit_duration", 60)
            })
        
        # Statistiques globales
        total_hours = (total_visit_time + total_travel_time) / 60
        
        return {
            "itinerary": itinerary,
            "map_points": map_points,
            "summary": {
                "total_days": len(itinerary),
                "total_monuments": len(monuments),
                "total_distance_km": round(total_distance, 1),
                "total_visit_hours": round(total_visit_time / 60, 1),
                "total_travel_hours": round(total_travel_time / 60, 1),
                "total_duration_hours": round(total_hours, 1),
                "optimized": optimize
            }
        }

    def _calculate_end_time(self, start_time: str, duration_minutes: int) -> str:
        """Calcule l'heure de fin à partir de l'heure de début et de la durée"""
        try:
            start_hour, start_min = map(int, start_time.split(":"))
            total_minutes = start_hour * 60 + start_min + duration_minutes
            end_hour = (total_minutes // 60) % 24
            end_min = total_minutes % 60
            return f"{end_hour:02d}:{end_min:02d}"
        except:
            return "18:00"

    def suggest_itinerary_by_theme(self, theme: str, city: Optional[str] = None, days: int = 2) -> Dict:
        """Suggère un itinéraire basé sur un thème
        
        Args:
            theme: 'culture', 'history', 'nature', 'CAN2025', 'unesco', 'palace'
            city: Ville spécifique (optionnel)
            days: Nombre de jours
            
        Returns:
            Itinéraire généré
        """
        theme_mapping = {
            "CAN2025": "stadium",
            "culture": ["monument", "artisan", "place"],
            "history": ["monument", "ruins", "unesco"],
            "nature": ["nature", "garden"],
            "palace": ["palace"],
            "unesco": ["unesco"]
        }
        
        target_categories = theme_mapping.get(theme, ["monument"])
        if isinstance(target_categories, str):
            target_categories = [target_categories]
        
        # Filtrer les monuments par catégorie et ville
        selected = []
        for name, info in self.monuments_info.items():
            if city and info.get("city") != city:
                continue
            if info.get("category") in target_categories:
                selected.append(name)
        
        # Limiter à un nombre raisonnable
        max_monuments = days * 4  # 4 monuments par jour max
        selected = selected[:max_monuments]
        
        if not selected:
            # Fallback: monuments populaires
            selected = list(self.MOROCCO_MONUMENTS.keys())[:days * 3]
        
        return self.generate(selected, days=days, optimize=True)

    def suggest_can_2025_itinerary(self, match_city: str, days: int = 3) -> Dict:
        """Crée un itinéraire spécial CAN 2025 autour d'un match
        
        Args:
            match_city: Ville où se déroule le match
            days: Nombre de jours (avant/pendant/après le match)
            
        Returns:
            Itinéraire CAN 2025 avec stade + attractions locales
        """
        # Trouver le stade de la ville
        stadium = None
        for name, info in self.CAN_STADIUMS.items():
            if info["city"] == match_city:
                stadium = name
                break
        
        if not stadium:
            # Fallback sur premier stade
            stadium = list(self.CAN_STADIUMS.keys())[0]
            match_city = self.CAN_STADIUMS[stadium]["city"]
        
        # Sélectionner attractions de la même ville
        local_monuments = [stadium]
        for name, info in self.MOROCCO_MONUMENTS.items():
            if info.get("city") == match_city:
                local_monuments.append(name)
        
        # Limiter à days * 3 attractions
        local_monuments = local_monuments[:days * 3]
        
        itinerary = self.generate(local_monuments, days=days, optimize=True)
        
        # Ajouter info CAN 2025
        itinerary["theme"] = "CAN 2025"
        itinerary["match_city"] = match_city
        itinerary["stadium"] = stadium
        
        return itinerary

    def get_directions_to_monument(
        self, 
        monument_name: str, 
        user_location: Optional[List[float]] = None
    ) -> Dict:
        """Génère les directions depuis la position utilisateur vers un monument
        
        Args:
            monument_name: Nom du monument de destination
            user_location: [latitude, longitude] de l'utilisateur (optionnel)
            
        Returns:
            Dict avec distance, durée, directions textuelles
        """
        # Trouver le monument
        monument_info = None
        matched_name = None
        
        # Recherche exacte ou partielle
        for name, info in self.monuments_info.items():
            if monument_name.lower() in name.lower() or name.lower() in monument_name.lower():
                monument_info = info
                matched_name = name
                break
        
        if not monument_info:
            return {
                "error": f"Monument '{monument_name}' non trouvé",
                "available_monuments": list(self.monuments_info.keys())[:10]
            }
        
        dest_coords = monument_info["coords"]
        dest_name = monument_info["name"]
        dest_city = monument_info.get("city", "")
        
        # Si pas de position utilisateur, on donne juste l'adresse
        if not user_location:
            return {
                "monument": dest_name,
                "city": dest_city,
                "coords": dest_coords,
                "address": f"{dest_name}, {dest_city}, Maroc",
                "description": monument_info.get("description", ""),
                "needs_user_location": True,
                "message": "Pour un itinéraire personnalisé, partagez votre position."
            }
        
        # Calculer distance et durée
        distance_km = self._haversine_distance(user_location, dest_coords)
        travel_time_min = self._estimate_travel_time(distance_km)
        
        # Générer directions textuelles
        bearing = self._calculate_bearing(user_location, dest_coords)
        direction = self._bearing_to_direction(bearing)
        
        # Suggérer mode de transport
        if distance_km < 2:
            transport = "à pied"
            travel_time_min = int(distance_km * 15)  # 15 min/km à pied
        elif distance_km < 10:
            transport = "en taxi ou transport en commun"
        else:
            transport = "en voiture ou train"
        
        return {
            "monument": dest_name,
            "city": dest_city,
            "coords": dest_coords,
            "distance_km": round(distance_km, 2),
            "travel_time_minutes": travel_time_min,
            "direction": direction,
            "bearing_degrees": bearing,
            "transport_mode": transport,
            "user_location": user_location,
            "directions_text": f"Dirigez-vous vers le {direction} sur environ {distance_km:.1f} km. Temps estimé : {travel_time_min} minutes {transport}.",
            "description": monument_info.get("description", ""),
            "visit_duration": monument_info.get("visit_duration", 60)
        }

    def _calculate_bearing(self, coord1: List[float], coord2: List[float]) -> float:
        """Calcule l'angle (bearing) entre deux coordonnées GPS"""
        lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
        lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
        
        dlon = lon2 - lon1
        
        x = math.sin(dlon) * math.cos(lat2)
        y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
        
        bearing = math.atan2(x, y)
        bearing = math.degrees(bearing)
        bearing = (bearing + 360) % 360
        
        return bearing

    def _bearing_to_direction(self, bearing: float) -> str:
        """Convertit un angle en direction cardinale"""
        directions = [
            "nord", "nord-est", "est", "sud-est",
            "sud", "sud-ouest", "ouest", "nord-ouest"
        ]
        index = round(bearing / 45) % 8
        return directions[index]

    def generate_route_from_location(
        self,
        user_location: List[float],
        destinations: List[str],
        days: int = 1
    ) -> Dict:
        """Génère un itinéraire optimisé depuis la position de l'utilisateur
        
        Args:
            user_location: [latitude, longitude] de départ
            destinations: Liste de monuments à visiter
            days: Nombre de jours
            
        Returns:
            Itinéraire avec premier trajet depuis position utilisateur
        """
        if not destinations:
            # Suggérer monuments proches
            nearby = self._find_nearby_monuments(user_location, n=5)
            return {
                "message": "Aucune destination spécifiée. Voici des suggestions à proximité :",
                "nearby_monuments": nearby,
                "user_location": user_location
            }
        
        # Générer itinéraire normal
        itinerary = self.generate(destinations, days=days, optimize=True)
        
        # Ajouter le trajet initial depuis la position utilisateur
        if itinerary["map_points"]:
            first_monument_coords = itinerary["map_points"][0]["coords"]
            initial_distance = self._haversine_distance(user_location, first_monument_coords)
            initial_travel_time = self._estimate_travel_time(initial_distance)
            
            itinerary["initial_journey"] = {
                "from": "Votre position",
                "to": itinerary["map_points"][0]["name"],
                "distance_km": round(initial_distance, 2),
                "travel_time_minutes": initial_travel_time,
                "user_location": user_location
            }
            
            # Ajouter au premier jour
            if itinerary["itinerary"]:
                first_day = itinerary["itinerary"][0]
                first_day["activities"].insert(0, {
                    "type": "initial_travel",
                    "from": "Votre position actuelle",
                    "to": itinerary["map_points"][0]["name"],
                    "distance_km": round(initial_distance, 2),
                    "duration_minutes": initial_travel_time
                })
                first_day["total_duration_minutes"] += initial_travel_time
        
        return itinerary

    def _find_nearby_monuments(self, location: List[float], n: int = 5, max_distance_km: float = 30) -> List[Dict]:
        """Trouve les monuments les plus proches d'une position GPS"""
        distances = []
        
        for name, info in self.monuments_info.items():
            coords = info["coords"]
            dist = self._haversine_distance(location, coords)
            
            if dist <= max_distance_km:
                distances.append({
                    "name": info["name"],
                    "key": name,
                    "city": info.get("city", ""),
                    "distance_km": round(dist, 2),
                    "coords": coords,
                    "category": info.get("category", ""),
                    "description": info.get("description", "")
                })
        
        # Trier par distance
        distances.sort(key=lambda x: x["distance_km"])
        
        return distances[:n]


if __name__ == "__main__":
    gen = ItineraryGenerator()
    
    # Test 1: Itinéraire Marrakech
    print("=== Itinéraire Marrakech 2 jours ===")
    result = gen.generate(["Jemaa el-Fna", "Koutoubia", "Palais Bahia", "Jardin Majorelle"], days=2)
    print(f"Distance totale: {result['summary']['total_distance_km']} km")
    print(f"Durée totale: {result['summary']['total_duration_hours']} heures")
    
    # Test 2: Itinéraire CAN 2025
    print("\n=== Itinéraire CAN 2025 Casablanca ===")
    can_result = gen.suggest_can_2025_itinerary("Casablanca", days=2)
    print(f"Stade: {can_result['stadium']}")
    print(f"Monuments: {len(can_result['map_points'])}")
    
    # Test 3: Suggestions à proximité
    print("\n=== Monuments proches de Jemaa el-Fna ===")
    nearby = gen.suggest_nearby("Jemaa el-Fna", n=5)
    print(nearby)
