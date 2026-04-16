#  CV Analyzer – Classement intelligent de CV
##  Description du projet

Ce projet consiste à développer une application web permettant d’analyser automatiquement des CV en les comparant à une offre d’emploi.  
L’objectif est d’aider les recruteurs et responsables RH à **gagner du temps** et à **améliorer la prise de décision** grâce à une analyse assistée par intelligence artificielle.

L’application permet de :
- analyser une offre d’emploi pour en extraire les critères importants ;
- importer plusieurs CV ;
- évaluer automatiquement chaque CV ;
- classer les candidats selon leur pertinence ;
- afficher une synthèse claire des résultats.
##  Objectifs

- Automatiser la pré-analyse des candidatures
- Identifier rapidement les meilleurs profils
- Mettre en évidence les forces et faiblesses de chaque candidat
- Fournir une aide à la décision pour les recruteurs
##  Fonctionnalités principales

### 1️ Analyse de l’offre d’emploi
L’utilisateur peut :
- saisir une offre d’emploi en texte
- ou importer un fichier (PDF, DOCX, TXT)

Le système extrait automatiquement :
- le titre du poste
- les compétences obligatoires
- les compétences souhaitées
- les mots-clés importants



### 2️ Import des CV
- Import de plusieurs CV simultanément
- Formats supportés : PDF, DOCX, TXT
- Affichage des fichiers sélectionnés avant analyse
###  Scoring automatique des CV
Chaque CV est analysé par rapport à l’offre selon plusieurs critères :
- compétences techniques
- expérience
- formation
- pertinence globale

Un score sur 100 est attribué à chaque candidat.



### 4️ Classement des CV
Les CV sont triés automatiquement :
- du plus pertinent au moins pertinent
- avec un rang (Top 1, Top 2, etc.)
### 5️ Affichage détaillé des résultats
Une section dédiée permet d’afficher :

####  Classement global
- Vue synthétique de tous les CV
- Score et position de chaque candidat

####  Analyse individuelle
Pour chaque CV :
- score global
- points forts 
- axes d’amélioration 
- recommandation finale 






# CV Ranking AI

Application de scoring de CV avec:
- API `FastAPI` (analyse offre + scoring CV)
- Interface `Streamlit`
- LLM local via `llama-cpp-python` + modèle GGUF Hugging Face

## 1) Lancement local (sans Docker)

### Prérequis
- Python 3.11+

### Commandes
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Terminal 1 (API):
```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

Terminal 2 (front):
```bash
API_URL=http://127.0.0.1:8000 streamlit run interface.py
```

## 2) Déploiement Docker (recommandé)

### Prérequis
- Docker
- Docker Compose

Copier la config:
```bash
cp .env.example .env
```

Lancer:
```bash
docker compose up --build -d
```

Accès:
- Frontend: `http://localhost:8501`
- API: `http://localhost:8000`
- Healthcheck API: `http://localhost:8000/health`

Arrêter:
```bash
docker compose down
```

## Variables d'environnement utiles

- `MODEL_REPO`, `MODEL_FILE`: modèle GGUF à charger.
- `HF_TOKEN`: token Hugging Face (si nécessaire).
- `LLM_N_THREADS`: nombre de threads CPU.
- `LLM_N_GPU_LAYERS`: `0` en CPU, valeur > 0 si GPU.
- `CORS_ORIGINS`: origines autorisées pour l'API.

## Notes prod

- Au premier démarrage, le modèle est téléchargé dans le volume Docker `model_cache`.
- Le dossier `models/` local est ignoré au build Docker pour garder des images légères.
