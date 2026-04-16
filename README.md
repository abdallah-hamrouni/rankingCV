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
