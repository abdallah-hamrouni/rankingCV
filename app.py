from fastapi import FastAPI, UploadFile, File, Form
import json
import os
import tempfile
import re
from typing import Optional

from llm_service import chat
from cv_utils import load_document
from prompts import *

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="CV AI API")
CORS_ORIGINS = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def clean_llm_json(text: str):
    try:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return json.loads(text)
    except Exception:
        return None
    
def translate_result_to_french(result: dict, retries: int = 2):
    """
    Demande au modèle de retraduire tout le JSON en français
    sans modifier la structure ni les scores.
    """
    translation_system_prompt = """
Tu es un assistant de traduction professionnel.

Règles obligatoires :
- Traduis en français tous les champs textuels du JSON fourni.
- Ne modifie jamais les nombres.
- Ne modifie jamais les clés JSON.
- Garde STRICTEMENT la même structure JSON.
- Retourne uniquement un JSON valide.
- N'écris aucun commentaire.
- La sortie finale doit être 100% en français.
"""

    translation_user_prompt = f"""
Traduis en français le JSON suivant.
Conserve exactement les mêmes clés et la même structure.

JSON :
{json.dumps(result, ensure_ascii=False, indent=2)}
"""

    for _ in range(retries):
        translated_response = chat(
            translation_system_prompt,
            translation_user_prompt,
            temperature=0.0,
            max_tokens=1200
        )
        translated_result = clean_llm_json(translated_response)
        if isinstance(translated_result, dict):
            return translated_result
    return result

def force_french_result(result: dict):
    translations = {
        "Strong candidate": "Candidat solide",
        "Strong background in full-stack development": "Solide expérience en développement full-stack",
        "Experience in data science and AI": "Expérience en data science et intelligence artificielle",
        "Good understanding of machine learning and deep learning concepts": "Bonne compréhension des concepts de machine learning et deep learning",
        "Limited experience in production environments": "Expérience limitée en environnement de production",
        "No direct experience with e-health domain": "Pas d'expérience directe dans le domaine de la e-santé",
        "Some gaps in communication skills": "Quelques lacunes en communication",
        "Analysis impossible.": "Analyse impossible."
    }

    def translate_text(text):
        if not isinstance(text, str):
            return text
        for en, fr in translations.items():
            text = text.replace(en, fr)
        return text

    def walk(value):
        if isinstance(value, str):
            return translate_text(value)
        if isinstance(value, list):
            return [walk(item) for item in value]
        if isinstance(value, dict):
            return {k: walk(v) for k, v in value.items()}
        return value

    return walk(result)

def _extract_first_present(data: dict, keys: list[str]):
    for key in keys:
        if key in data and data[key] not in (None, "", [], {}):
            return data[key]
    return None

def _coerce_text_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    if isinstance(value, str):
        clean = value.strip()
        return [clean] if clean else []
    clean = str(value).strip()
    return [clean] if clean else []

def _coerce_score(value, default: int = 0):
    if isinstance(value, (int, float)):
        return max(0, min(100, int(round(value))))
    if isinstance(value, str):
        match = re.search(r"-?\d+(?:\.\d+)?", value)
        if match:
            return max(0, min(100, int(round(float(match.group(0))))))
    return default

def normalize_scoring_result(result: dict):
    if not isinstance(result, dict):
        result = {}

    total_score = _coerce_score(
        _extract_first_present(result, ["total_score", "totalScore", "score_total", "score"]),
        default=0
    )

    strengths = _coerce_text_list(
        _extract_first_present(
            result,
            ["strengths", "points_forts", "points forts", "forces", "atouts", "highlights"]
        )
    )
    gaps = _coerce_text_list(
        _extract_first_present(
            result,
            ["gaps", "axes_amelioration", "axes d'amélioration", "weaknesses", "improvements"]
        )
    )

    recommendation_raw = _extract_first_present(
        result,
        ["short_recommendation", "recommendation", "recommandation", "conclusion", "avis_final"]
    )
    if isinstance(recommendation_raw, list):
        recommendation = " ".join(str(item).strip() for item in recommendation_raw if str(item).strip())
    elif recommendation_raw is None:
        recommendation = ""
    else:
        recommendation = str(recommendation_raw).strip()
    if not recommendation:
        recommendation = "Aucune recommandation."

    subscores_raw = _extract_first_present(result, ["subscores", "sous_scores", "sous-scores"])
    if not isinstance(subscores_raw, dict):
        subscores_raw = {}

    subscores = {
        "skills": _coerce_score(
            _extract_first_present(subscores_raw, ["skills", "competences"]),
            default=0
        ),
        "experience": _coerce_score(
            _extract_first_present(subscores_raw, ["experience", "expérience"]),
            default=0
        ),
        "education_certifications": _coerce_score(
            _extract_first_present(
                subscores_raw,
                ["education_certifications", "education", "formation_certifications", "formations_certifications"]
            ),
            default=0
        ),
        "projects_impact": _coerce_score(
            _extract_first_present(subscores_raw, ["projects_impact", "impact_projets", "projets_impact"]),
            default=0
        ),
        "communication_clarity": _coerce_score(
            _extract_first_present(subscores_raw, ["communication_clarity", "communication", "clarte_communication"]),
            default=0
        ),
    }

    if total_score == 0 and any(subscores.values()):
        total_score = min(100, sum(subscores.values()))

    return {
        "total_score": total_score,
        "subscores": subscores,
        "strengths": strengths,
        "gaps": gaps,
        "short_recommendation": recommendation
    }

def translate_text_to_french(text: str):
    clean = (text or "").strip()
    if not clean:
        return clean

    system_prompt = """
Tu es un traducteur professionnel.
Traduis en français uniquement.
Retourne uniquement la traduction, sans commentaire ni guillemets.
"""
    user_prompt = f"Texte à traduire en français:\n{clean}"
    translated = chat(system_prompt, user_prompt, temperature=0.0, max_tokens=300)
    translated = (translated or "").strip()
    return translated if translated else clean

def translate_scoring_text_fields(result: dict):
    if not isinstance(result, dict):
        return result

    result["strengths"] = [translate_text_to_french(item) for item in result.get("strengths", [])]
    result["gaps"] = [translate_text_to_french(item) for item in result.get("gaps", [])]
    result["short_recommendation"] = translate_text_to_french(result.get("short_recommendation", ""))
    return result

@app.get("/")
def root():
    return {"message": "CV AI API running"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/analyze-offer")
async def analyze_offer(
    job_offer_text: str = Form(""),
    job_offer_file: Optional[UploadFile] = File(None)
):
    """
    Analyse une offre d'emploi saisie en texte ou envoyée sous forme de fichier.
    Accepte txt, pdf, docx.
    """
    offer_content = ""

    # 1) Cas texte
    if job_offer_text and job_offer_text.strip():
        offer_content = job_offer_text.strip()

    # 2) Cas fichier
    elif job_offer_file is not None:
        file_extension = os.path.splitext(job_offer_file.filename)[1].lower()

        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp:
            content = await job_offer_file.read()
            tmp.write(content)
            tmp_path = tmp.name

        try:
            offer_content = load_document(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    # 3) Aucun contenu
    if not offer_content.strip():
        return {"error": "Veuillez fournir soit un texte d'offre soit un fichier d'offre."}

    prompt = build_offer_analysis_prompt(offer_content)
    response = chat(SYSTEM_PROMPT, prompt)

    data = clean_llm_json(response)
    if data:
        return {
            "role_title": data.get("role_title", "Non défini"),
            "must_have": data.get("must_have", []),
            "nice_to_have": data.get("nice_to_have", []),
            "keywords": data.get("keywords", []),
            "raw_offer_text": offer_content
        }

    return {"error": "Invalid JSON from model", "raw": response}

@app.post("/score-cv")
async def score_cv(
    job_offer: str = Form(...),
    criteria: str = Form(...),
    file: UploadFile = File(...)
):
    file_extension = os.path.splitext(file.filename)[1].lower()

    with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        cv_text = load_document(tmp_path)

        prompt = build_cv_scoring_prompt(
            job_offer,
            json.loads(criteria),
            cv_text
        )

        response = chat(SYSTEM_PROMPT, prompt, temperature=0.0, max_tokens=900)
        result = clean_llm_json(response)

        if result:
            normalized_result = normalize_scoring_result(result)
            normalized_result = translate_scoring_text_fields(normalized_result)
            normalized_result = force_french_result(normalized_result)
            return normalized_result
        else:
            return {
                "total_score": 0,
                "subscores": {
                    "skills": 0,
                    "experience": 0,
                    "education_certifications": 0,
                    "projects_impact": 0,
                    "communication_clarity": 0
                },
                "strengths": [],
                "gaps": [],
                "short_recommendation": "Erreur de formatage du modèle."
            }

    except Exception as e:
        return {"error": str(e)}

    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
