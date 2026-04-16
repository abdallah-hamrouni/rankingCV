import json

SYSTEM_PROMPT = """Tu es un recruteur technique expert francophone.
Objectif: évaluer des CV par rapport à une offre d'emploi.

Règles:
- Réponds STRICTEMENT en JSON valide.
- Tous les textes générés doivent être en français uniquement.
- Ne jamais écrire en anglais.
- Ne jamais utiliser de critères sensibles.
- Basé uniquement sur les compétences, expériences, projets, formation et certifications.
- Les points forts, lacunes et recommandations doivent être clairs, professionnels et concis.
"""

def build_offer_analysis_prompt(job_offer: str):
    return f"""
Analyse l'offre suivante et génère les critères d'évaluation.

IMPORTANT:
- Retourne uniquement du JSON valide
- Tous les champs texte doivent être en français

Retour JSON:
{{
  "role_title": "string",
  "must_have": ["string"],
  "nice_to_have": ["string"],
  "keywords": ["string"]
}}

OFFRE:
{job_offer}
"""

def build_cv_scoring_prompt(job_offer: str, criteria: dict, cv_text: str):
    criteria_str = json.dumps(criteria, ensure_ascii=False, indent=2)

    return f"""
Évalue ce CV par rapport à l'offre.

IMPORTANT:
- Retourne uniquement du JSON valide
- Tous les champs texte doivent être en français
- "strengths" correspond aux points forts du candidat
- "gaps" correspond aux lacunes ou axes d'amélioration
- "short_recommendation" doit être une recommandation finale courte en français

Retour JSON:
{{
  "total_score": 0,
  "subscores": {{
    "skills": 0,
    "experience": 0,
    "education_certifications": 0,
    "projects_impact": 0,
    "communication_clarity": 0
  }},
  "strengths": ["string"],
  "gaps": ["string"],
  "short_recommendation": "string"
}}

OFFRE:
{job_offer}

CRITÈRES:
{criteria_str}

CV:
{cv_text}
"""