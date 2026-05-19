import logging

logger = logging.getLogger(__name__)

def supervisor(state):
    """
    Supervisor orchestrates the workflow by determining which agent to call next.
    
    Workflow logic:
    - If no next specified, start with diagnostic_agent
    - If waiting for patient, continue with diagnostic_agent
    - If waiting for physician, route to physician_review
    - If physician review complete, route to report_agent
    - If report complete, finish
    """
    next_step = state.get("next", "diagnostic_agent")
    
    # Log transition for LangGraph Studio visibility
    logger.info(f"[SUPERVISOR] Current state: {next_step}")
    
    # Handle special states
    if next_step == "WAITING_PATIENT":
        # Continue diagnostic process
        logger.info("[SUPERVISOR] Routing to diagnostic_agent (WAITING_PATIENT)")
        return {"next": "diagnostic_agent"}
    elif next_step == "WAITING_PHYSICIAN":
        # Need physician review
        logger.info("[SUPERVISOR] Routing to physician_review (WAITING_PHYSICIAN)")
        return {"next": "physician_review"}
    elif state.get("physician_treatment"):
        # Physician has provided treatment, generate report
        logger.info("[SUPERVISOR] Routing to report_agent (physician_treatment present)")
        return {"next": "report_agent"}
    elif next_step == "FINISH":
        # Workflow complete
        logger.info("[SUPERVISOR] Workflow finished")
        return {"next": "FINISH"}
    
    # Default: route to the specified next step
    logger.info(f"[SUPERVISOR] Routing to {next_step}")
    return {"next": next_step}