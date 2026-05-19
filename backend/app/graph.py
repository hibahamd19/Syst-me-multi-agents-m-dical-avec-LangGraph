from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver  # ✅ Nécessaire pour interrupt

from backend.app.state import MedicalState
from backend.app.nodes.supervisor import supervisor
from backend.app.nodes.diagnostic_agent import diagnostic_agent
from backend.app.nodes.physician_review import physician_review
from backend.app.nodes.report_agent import report_agent

builder = StateGraph(MedicalState)

builder.add_node("supervisor", supervisor)
builder.add_node("diagnostic_agent", diagnostic_agent)
builder.add_node("physician_review", physician_review)
builder.add_node("report_agent", report_agent)

builder.set_entry_point("supervisor")

builder.add_conditional_edges(
    "supervisor",
    lambda state: state.get("next", "diagnostic_agent"),
    {
        "diagnostic_agent": "diagnostic_agent",
        "physician_review": "physician_review",
        "report_agent": "report_agent",
        "FINISH": END
    }
)

builder.add_conditional_edges(
    "diagnostic_agent",
    lambda state: state["next"],
    {
        "WAITING_PATIENT": END,        # ✅ Stop ici, attend la réponse du patient
        "physician_review": "supervisor" # ✅ Continue vers physician via supervisor
    }
)

builder.add_edge("physician_review", "supervisor")
builder.add_edge("report_agent", END)

# ✅ Checkpointer obligatoire pour persister l'état entre les appels
memory = MemorySaver()

graph = builder.compile(
    
    debug=False
).with_config({
    "run_name": "medical_diagnostic_graph",
    "tags": ["medical-diagnostic-system"]
})