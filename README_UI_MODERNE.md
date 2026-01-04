# Guide d'intégration de l'UI Moderne (React/Vite)

Ce dossier contient une nouvelle interface utilisateur moderne basée sur React, Three.js (pour l'avatar 3D) et Leaflet (pour la carte).

## Prérequis

*   **Node.js** (version 16 ou supérieure)
*   **npm** (ou yarn)

## Installation

1.  Ouvrez un terminal dans le dossier `src/ui_moderne` :
    ```bash
    cd src/ui_moderne
    ```

2.  Installez les dépendances JavaScript :
    ```bash
    npm install
    ```

## Lancement

Il faut lancer deux composants en parallèle (dans deux terminaux séparés) :

### 1. Le Backend (FastAPI)
C'est le cerveau de l'application (IA, RAG, TTS).

Depuis la racine du projet (`/home/red/Documents/GitHub/Atlas`) :
```bash
# Activez votre environnement virtuel si nécessaire
# source .venv/bin/activate
uvicorn src.main:app --reload --port 8000
```

### 2. Le Frontend (UI Moderne)
C'est l'interface visuelle.

Depuis le dossier `src/ui_moderne` :
```bash
npm run dev
```
Cela lancera le serveur de développement Vite, généralement accessible sur `http://localhost:5173`.

## Fonctionnalités supportées par cette UI

*   **Avatar 3D** : Animation et synchronisation labiale (basique pour l'instant).
*   **Carte Interactive** : Affichage des points d'intérêt et itinéraires.
*   **Chat Multimodal** : Texte, Voix (enregistrement navigateur) et Image (upload).

## Notes Techniques

*   L'API Backend a été adaptée pour renvoyer l'audio en Base64 et des données de visèmes (mouvements de bouche) simulées, ce qui est requis par cette UI.
*   Assurez-vous que le port 8000 est libre pour le backend.
