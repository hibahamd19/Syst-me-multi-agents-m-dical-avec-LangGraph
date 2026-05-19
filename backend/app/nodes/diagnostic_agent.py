import logging

from backend.app.llm import llm
from backend.app.tools.mcp_client import get_drug_info

logger = logging.getLogger(__name__)

def diagnostic_agent(state):
    """
    Diagnostic agent that asks questions to the patient and generates a clinical summary.
    Returns control to supervisor after each interaction.
    """
    count = state.get("question_count", 0)
    answers = state.get("patient_answers", [])

    last_answer = state.get("current_answer")
    if last_answer:
        answers = answers + [last_answer]

    questions = [
        "Depuis quand avez-vous les symptômes ?",
        "Avez-vous de la fièvre ?",
        "Avez-vous une toux ?",
        "Avez-vous des douleurs ?",
        "Prenez-vous des médicaments ?"
    ]

    # Still asking questions
    if count < 5:
        question = questions[count]
        logger.info(f"[DIAGNOSTIC_AGENT] Question {count + 1}/5: {question}")
        return {
            "current_question": question,
            "patient_answers": answers, 
            "question_count": count + 1,
            "next": "WAITING_PATIENT"  # Will be routed back to diagnostic_agent by supervisor
        }

    # All questions answered, generate diagnostic summary
    logger.info("[DIAGNOSTIC_AGENT] Generating diagnostic summary")
    
    prompt = f"""
    Voici les réponses du patient :
    {answers}

    Génère une synthèse clinique prudente et une recommandation intermédiaire.
    Ne jamais donner un diagnostic définitif.
    
    """

    response = llm.invoke(prompt)
    drug_info = get_drug_info("paracetamol")

    
    
    return {
        "patient_answers": answers,
        "diagnostic_summary": f"""{response.content}

Information médicament MCP :
Usage : {drug_info["usage"]}
Dosage : {drug_info["dosage"]}
""",
        "interim_care": "Repos\nHydratation\nSurveillance",
        "physician_review_required": True,
        "next": "physician_review"
    }