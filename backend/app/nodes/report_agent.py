import logging

from backend.app.pdf_generator import generate_pdf

logger = logging.getLogger(__name__)

def report_agent(state):
    logger.info("[REPORT_AGENT] Generating final report")
    
    report = f"""
RAPPORT FINAL

Synthèse clinique :
{state.get("diagnostic_summary", "Non disponible")}

Recommandation intermédiaire :
{state.get("interim_care", "Non disponible")}

Avis médecin :
{state.get("physician_treatment", "Non disponible")}

Ce système ne remplace pas une consultation médicale.
"""
    
    pdf_file = generate_pdf(report)
    logger.info(f"[REPORT_AGENT] Report generated: {pdf_file}")
    
    return {
        "final_report": report,
        "pdf_file": pdf_file,
        "next": "FINISH"
    }