import streamlit as st
import requests
import json
import os

# Configuration de la page
st.set_page_config(page_title="CV AI Analyzer", layout="wide")

st.title("📄 Analyseur de CV Multi-documents")
st.write("Analysez une offre d'emploi et comparez plusieurs CV instantanément.")

# URL de votre API FastAPI (assurez-vous qu'elle tourne)
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

# --- SECTION 1 : L'OFFRE ---
st.header("1. L'Offre d'Emploi")
job_offer_text = st.text_area("Collez l'annonce ici :", height=200)

if st.button("Analyser l'offre"):
    if job_offer_text:
        with st.spinner("Analyse des critères en cours..."):
            res = requests.post(
                f"{API_URL}/analyze-offer",
                data={"job_offer_text": job_offer_text},
                timeout=180
            )
            if res.status_code == 200:
                payload = res.json()
                if payload.get("error"):
                    st.error(payload["error"])
                else:
                    st.session_state['criteria'] = payload
                    st.success("Offre analysée !")
            else:
                st.error(f"Erreur lors de l'analyse de l'offre ({res.status_code}).")
    else:
        st.warning("Veuillez coller une offre.")

# Affichage des critères extraits
if 'criteria' in st.session_state:
    c = st.session_state['criteria']
    col1, col2 = st.columns(2)
    with col1:
        st.subheader(f"Rôle : {c.get('role_title', 'Non défini')}")
        st.write("**Must Have :**", ", ".join(c.get('must_have', [])))
    with col2:
        st.write("**Nice to Have :**", ", ".join(c.get('nice_to_have', [])))

# --- SECTION 2 : LES CVS ---
st.divider()
st.header("2. Analyse des CVs")
uploaded_files = st.file_uploader("Téléchargez un ou plusieurs CV (PDF, DOCX, TXT)", 
                                 type=['pdf', 'docx', 'txt'], 
                                 accept_multiple_files=True)

if st.button("Lancer le Scoring") and uploaded_files:
    if 'criteria' not in st.session_state:
        st.error("Veuillez d'abord analyser une offre d'emploi.")
    else:
        results = []
        progress_bar = st.progress(0)
        
        for idx, file in enumerate(uploaded_files):
            # Préparation des données pour l'API
            files = {"file": (file.name, file.getvalue())}
            data = {
                "job_offer": job_offer_text,
                "criteria": json.dumps(st.session_state['criteria'])
            }
            
            with st.spinner(f"Analyse de {file.name}..."):
                res = requests.post(
                    f"{API_URL}/score-cv",
                    data=data,
                    files=files,
                    timeout=300
                )
                if res.status_code == 200:
                    results.append({"name": file.name, "analysis": res.json()})
                else:
                    st.error(f"Erreur API pour {file.name} ({res.status_code}).")
            
            progress_bar.progress((idx + 1) / len(uploaded_files))

        # --- AFFICHAGE DES RÉSULTATS ---
        st.divider()
        st.subheader("Résultats du Classement")
        
        # Tri des résultats par score total
        results = sorted(results, key=lambda x: x['analysis'].get('total_score', 0), reverse=True)

        for r in results:
            with st.expander(f"⭐ Score : {r['analysis'].get('total_score')}/100 - {r['name']}"):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write("**Points forts :**")
                    for s in r['analysis'].get('strengths', []):
                        st.markdown(f"- ✅ {s}")
                with col_b:
                    st.write("**Lacunes :**")
                    for g in r['analysis'].get('gaps', []):
                        st.markdown(f"- ❌ {g}")
                
                st.info(f"**Recommandation :** {r['analysis'].get('short_recommendation')}")



#curl -i http://192.168.1.98:8000/health
