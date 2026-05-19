import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Medical AI Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* =========================================================
   GLOBAL
========================================================= */

.stApp {
    background: linear-gradient(135deg, #f8f5ef 0%, #eef7f1 100%);
    color: #2d3748;
}

/* =========================================================
   HERO
========================================================= */

.hero-card {
    background: rgba(255,255,255,0.75);
    border: 1px solid rgba(180, 210, 190, 0.35);
    backdrop-filter: blur(12px);
    border-radius: 28px;
    padding: 40px;
    margin-bottom: 28px;
    box-shadow: 0 10px 30px rgba(120, 150, 120, 0.08);
}

.hero-title {
    font-size: 42px;
    font-weight: 800;
    color: #5f7d68;
    margin-bottom: 10px;
}

.hero-subtitle {
    color: #6b7280;
    font-size: 17px;
    line-height: 1.8;
}

/* =========================================================
   GLASS CARD
========================================================= */

.glass-card {
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(170, 210, 185, 0.25);
    border-radius: 26px;
    padding: 30px;
    margin-top: 22px;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 24px rgba(100, 140, 110, 0.08);
}

.section-title {
    font-size: 24px;
    font-weight: 700;
    color: #557164;
    margin-bottom: 20px;
}

/* =========================================================
   INPUTS
========================================================= */

textarea, input {
    background: #fcfbf8 !important;
    color: #374151 !important;
    border-radius: 16px !important;
    border: 1px solid #d7e6d9 !important;
    padding: 12px !important;
}

textarea:focus, input:focus {
    border: 1px solid #9bc7a7 !important;
    box-shadow: 0 0 0 2px rgba(155,199,167,0.2) !important;
}

/* =========================================================
   BUTTONS
========================================================= */

.stButton > button {
    width: 100%;
    height: 52px;
    border: none;
    border-radius: 16px;
    font-weight: 700;
    font-size: 15px;
    transition: 0.3s ease;
    background: linear-gradient(135deg, #a8c9a5, #bfd8b8);
    color: #35523c;
    box-shadow: 0 6px 16px rgba(120, 160, 120, 0.15);
}

.stButton > button:hover {
    transform: translateY(-2px);
    background: linear-gradient(135deg, #9ec39b, #b5d4b3);
    box-shadow: 0 10px 20px rgba(120, 160, 120, 0.2);
}

/* =========================================================
   CHAT BUBBLES
========================================================= */

.user-bubble {
    background: linear-gradient(135deg, #b9d7b4, #a7cfa1);
    padding: 18px;
    border-radius: 20px 20px 4px 20px;
    margin-top: 15px;
    color: #2f4a35;
    width: fit-content;
    margin-left: auto;
    max-width: 80%;
    box-shadow: 0 4px 12px rgba(120, 160, 120, 0.12);
}

.ai-bubble {
    background: #f9f6f0;
    border: 1px solid #e7efe5;
    padding: 18px;
    border-radius: 20px 20px 20px 4px;
    margin-top: 15px;
    color: #4b5563;
    width: fit-content;
    max-width: 80%;
    box-shadow: 0 4px 12px rgba(140, 160, 140, 0.06);
}

/* =========================================================
   SUCCESS CARD
========================================================= */

.success-card {
    background: linear-gradient(135deg, #edf7ee, #f7f4ec);
    border: 1px solid #cfe4d1;
    border-radius: 24px;
    padding: 30px;
    margin-top: 22px;
    color: #48614d;
}

/* =========================================================
   ALERTS
========================================================= */

.stAlert {
    border-radius: 18px !important;
}

/* =========================================================
   HIDE STREAMLIT
========================================================= */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "started": False,
    "finished": False,
    "waiting_physician": False,
    "messages": [],
    "thread_id": None,
    "current_question": None,
    "question_count": 0,
    "diagnostic_summary": None,
    "interim_care": None,
    "final_report": None,
    "pdf_file": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================================
# HERO SECTION
# =========================================================

st.markdown("""
<div class="hero-card">
    <div class="hero-title">🩺 Medical Multi-Agent AI</div>
    <div class="hero-subtitle">
        Système intelligent de diagnostic médical basé sur des agents IA collaboratifs.
        Analyse clinique • Questions dynamiques • Validation médecin • Rapport PDF
    </div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# START CONSULTATION
# =========================================================

if not st.session_state.started:

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">📋 Nouvelle Consultation</div>',
        unsafe_allow_html=True
    )

    patient_case = st.text_area(
        "Décrivez votre problème médical",
        height=180,
        placeholder="Exemple : J'ai de la fièvre, des douleurs thoraciques et une toux sèche depuis 3 jours...",
        label_visibility="collapsed"
    )

    col1, col2 = st.columns([4, 1])

    with col1:
        start = st.button("🚀 Démarrer Consultation")

    with col2:
        reset = st.button("🗑️ Reset")

    if reset:
        st.session_state.clear()
        st.rerun()

    if start:

        if patient_case.strip():

            try:
                # ✅ Étape 1 : créer la session pour obtenir thread_id
                session_resp = requests.post(
                    f"{API_URL}/sessions/start",
                    json={"patient_case": patient_case}
                )
                session_resp.raise_for_status()
                session_data = session_resp.json()
                thread_id = session_data.get("thread_id")
                st.session_state.thread_id = thread_id

                # ✅ Étape 2 : démarrer la consultation avec thread_id
                response = requests.post(
                    f"{API_URL}/consultation/start",
                    json={
                        "thread_id": thread_id,
                        "patient_case": patient_case,
                        "question_count": 0
                    }
                )
                response.raise_for_status()
                data = response.json()

                st.session_state.started = True
                st.session_state.current_question = data.get("current_question")
                st.session_state.question_count = data.get("question_count", 0)

                st.session_state.messages.append({
                    "role": "user",
                    "content": patient_case
                })
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": data.get("current_question") or "Consultation démarrée, décrivez vos symptômes."
                })

                st.rerun()

            except Exception as e:
                st.error(f"Erreur API : {e}")

        else:
            st.warning("Veuillez décrire votre problème médical.")

    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# CONSULTATION CHAT
# =========================================================

elif not st.session_state.finished:

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    st.markdown(
        f'<div class="section-title">💬 Consultation Active • Question {st.session_state.get("question_count", 0)}/5</div>',
        unsafe_allow_html=True
    )

    # CHAT HISTORY
    for msg in st.session_state.messages:

        if msg["role"] == "user":
            st.markdown(
                f'<div class="user-bubble">{msg["content"]}</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="ai-bubble">{msg["content"]}</div>',
                unsafe_allow_html=True
            )

    # INPUT
    answer = st.text_input(
        "Votre réponse",
        placeholder="Tapez votre réponse ici..."
    )

    col1, col2 = st.columns([4, 1])

    with col1:
        send = st.button("📤 Envoyer")

    with col2:
        reset = st.button("🔄 Reset")

    if reset:
        st.session_state.clear()
        st.rerun()

    if send:

        if answer.strip():

            st.session_state.messages.append({
                "role": "user",
                "content": answer
            })

            try:
                # ✅ thread_id envoyé à chaque fois
                response = requests.post(
                    f"{API_URL}/consultation/resume",
                    json={
                        "thread_id": st.session_state.thread_id,
                        "answer": answer
                    }
                )
                response.raise_for_status()
                data = response.json()

                next_val = data.get("next", "")
                physician_required = data.get("physician_review_required", False)

                # ✅ Détecte toutes les formes de transition vers le médecin
                if next_val in ("physician_review", "WAITING_PHYSICIAN") or physician_required:
                    st.session_state.waiting_physician = True
                    st.session_state.finished = True  # arrête le chat
                    st.session_state.diagnostic_summary = data.get("diagnostic_summary")
                    st.session_state.interim_care = data.get("interim_care")
                else:
                    question = data.get("current_question") or "..."
                    st.session_state.current_question = question
                    st.session_state.question_count = data.get("question_count", 0)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": question
                    })

                st.rerun()

            except Exception as e:
                st.error(f"Erreur API : {e}")

        else:
            st.warning("Veuillez répondre à la question.")

    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# PHYSICIAN PANEL
# =========================================================

if st.session_state.get("waiting_physician", False):

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">👨‍⚕️ Validation du Médecin</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Synthèse Clinique")
        st.info(st.session_state.get("diagnostic_summary") or "En attente...")

    with col2:
        st.markdown("### 💊 Recommandations")
        st.info(st.session_state.get("interim_care") or "En attente...")

    treatment = st.text_area(
        "Traitement et Diagnostic du médecin",
        height=180,
        placeholder="Ex: Paracétamol 500mg x3/jour pendant 5 jours...",
        label_visibility="collapsed"
    )

    if st.button("✅ Générer Rapport Final"):

        if treatment.strip():

            try:
                # ✅ thread_id envoyé
                response = requests.post(
                    f"{API_URL}/consultation/physician",
                    json={
                        "thread_id": st.session_state.thread_id,
                        "treatment": treatment
                    }
                )
                response.raise_for_status()
                data = response.json()

                st.session_state.final_report = data.get("final_report")
                st.session_state.pdf_file = data.get("pdf_file")
                st.session_state.finished = True
                st.session_state.waiting_physician = False

                st.rerun()

            except Exception as e:
                st.error(f"Erreur API : {e}")

        else:
            st.warning("Veuillez entrer le traitement.")

    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# FINAL REPORT
# =========================================================

if st.session_state.get("finished", False) and not st.session_state.get("waiting_physician", False):

    st.markdown("""
    <div class="success-card">
        <h2>✅ Consultation Terminée</h2>
        <p>Le rapport médical final a été généré avec succès.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">📄 Rapport Médical Final</div>',
        unsafe_allow_html=True
    )

    st.write(st.session_state.get("final_report") or "")

    pdf_path = st.session_state.get("pdf_file")

    if pdf_path:
        try:
            with open(pdf_path, "rb") as pdf_file:
                st.download_button(
                    label="⬇️ Télécharger le Rapport PDF",
                    data=pdf_file,
                    file_name="rapportMedical.pdf",
                    mime="application/pdf"
                )
        except Exception:
            st.warning("PDF introuvable.")

    if st.button("🔄 Nouvelle Consultation"):
        st.session_state.clear()
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)