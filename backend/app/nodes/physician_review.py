import logging

from langgraph.types import interrupt

logger = logging.getLogger(__name__)

def physician_review(state):
    """
    Physician review node that interrupts the workflow for human physician input.
    This is a Human-in-the-Loop (HITL) pattern where the physician must validate
    the diagnostic summary and provide treatment recommendations.
    """
    
    logger.info("[PHYSICIAN_REVIEW] Initiating physician review interrupt")
    
    # Get the diagnostic summary for physician review
    diagnostic_summary = state.get("diagnostic_summary", "Non disponible")
    interim_care = state.get("interim_care", "Non disponible")
    
    # Create the physician review prompt
    review_prompt = f"""
    === REVUE MÉDICALE REQUISE ===
    
    Synthèse clinique IA :
    {diagnostic_summary}
    
    Recommandation intermédiaire :
    {interim_care}
    
    Veuillez valider et compléter le plan de traitement.
    """
    
    # Interrupt the workflow for physician input
    logger.info("[PHYSICIAN_REVIEW] Waiting for physician input...")
    physician_input = interrupt({
        "type": "physician_review",
        "message": review_prompt,
        "required_fields": ["treatment"]
    })
    
    # Resume with physician's treatment
    treatment = physician_input.get("treatment", "Non fourni")
    logger.info(f"[PHYSICIAN_REVIEW] Physician provided treatment, routing to report_agent")
    
    return {
        "physician_treatment": treatment,
        "next": "report_agent"
    }