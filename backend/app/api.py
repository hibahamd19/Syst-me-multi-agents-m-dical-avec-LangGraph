from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

from backend.app.graph import graph
from backend.app.history import history


app = FastAPI()

# Session storage with thread_id as key
sessions = {}


class SessionStartRequest(BaseModel):
    patient_case: str


class ConsultationRequest(BaseModel):
    thread_id: str
    patient_case: str
    question_count: int = 0


class ResumeRequest(BaseModel):
    thread_id: str
    answer: str


class PhysicianRequest(BaseModel):
    thread_id: str
    treatment: str


class ConsultationResponse(BaseModel):
    thread_id: str | None = None
    current_question: str | None = None
    question_count: int | None = None
    diagnostic_summary: str | None = None
    interim_care: str | None = None
    physician_treatment: str | None = None
    final_report: str | None = None
    pdf_file: str | None = None
    next: str | None = None
    status: str | None = None


@app.get("/")
def home():
    return {
        "message": "Medical Multi-Agent API",
        "version": "2.0",
        "endpoints": [
            "POST /sessions/start",
            "POST /consultation/start",
            "POST /consultation/resume",
            "POST /consultation/physician",
            "GET /consultation/{thread_id}",
            "GET /consultation/{thread_id}/report",
            "GET /history",
            "GET /history/{thread_id}",
            "GET /history/search"
        ]
    }


@app.post("/sessions/start")
def start_session(data: SessionStartRequest):
    """Create a new session with a unique thread_id"""
    thread_id = str(uuid.uuid4())
    
    initial_state = {
        "patient_case": data.patient_case,
        "question_count": 0,
        "patient_answers": [],
        "next": "diagnostic_agent"
    }
    
    sessions[thread_id] = {
        "state": initial_state,
        "created_at": datetime.now().isoformat(),
        "status": "active"
    }
    
    return {
        "thread_id": thread_id,
        "message": "Session created successfully",
        "status": "active"
    }


@app.post("/consultation/start", response_model=ConsultationResponse)
def start_consultation(data: ConsultationRequest):
    """Start a consultation with an existing thread_id"""
    thread_id = data.thread_id
    
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    
    state = {
        "patient_case": data.patient_case,
        "question_count": 0,
        "patient_answers": [],
        "next": "diagnostic_agent"
    }
    
    try:
        result = graph.invoke(state)
        sessions[thread_id]["state"] = result
        result["thread_id"] = thread_id
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/consultation/resume", response_model=ConsultationResponse)
def resume_consultation(data: ResumeRequest):
    """Resume consultation with patient answer"""
    thread_id = data.thread_id
    
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    
    state = sessions[thread_id]["state"]
    answers = list(state.get("patient_answers", []))
    answers.append(data.answer)
   
    updated_state = {
        **state,
        "patient_answers": answers,
        "next": "diagnostic_agent"   # repart du diagnostic
    }
    
    try:
        result = graph.invoke(updated_state)
        sessions[thread_id]["state"] = result
        result["thread_id"] = thread_id
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/consultation/physician", response_model=ConsultationResponse)
def physician_consultation(data: PhysicianRequest):
    thread_id = data.thread_id

    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = sessions[thread_id]["state"]

    # ✅ Injecte le traitement médecin et relance depuis supervisor
    updated_state = {
        **state,
        "physician_treatment": data.treatment,
        "next": "report_agent"  # supervisor verra physician_treatment et routera ici
    }

    try:
        result = graph.invoke(updated_state)  # ✅ Pas de config, pas de Command
        sessions[thread_id]["state"] = result
        result["thread_id"] = thread_id

        if result.get("final_report"):
            try:
                history.save_consultation(thread_id, result)
            except Exception as e:
                print(f"Warning: Failed to save history: {e}")

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/consultation/{thread_id}", response_model=ConsultationResponse)
def get_consultation(thread_id: str):
    """Get current consultation state"""
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = sessions[thread_id]["state"]
    state["thread_id"] = thread_id
    return state


@app.get("/consultation/{thread_id}/report")
def get_consultation_report(thread_id: str):
    """Get final report for a consultation"""
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = sessions[thread_id]["state"]
    
    if not state.get("final_report"):
        raise HTTPException(status_code=400, detail="Report not yet generated")
    
    return {
        "thread_id": thread_id,
        "final_report": state["final_report"],
        "pdf_file": state.get("pdf_file"),
        "diagnostic_summary": state.get("diagnostic_summary"),
        "interim_care": state.get("interim_care"),
        "physician_treatment": state.get("physician_treatment")
    }


@app.get("/history")
def get_history(limit: int = 10):
    """Get consultation history (bonus feature)"""
    try:
        consultations = history.list_consultations(limit=limit)
        return {
            "count": len(consultations),
            "consultations": consultations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history/{thread_id}")
def get_history_by_thread(thread_id: str):
    """Get specific consultation from history"""
    try:
        consultation = history.get_consultation(thread_id)
        if not consultation:
            raise HTTPException(status_code=404, detail="Consultation not found in history")
        return consultation
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history/search")
def search_history(keyword: str):
    """Search consultation history by keyword"""
    try:
        results = history.search_by_case(keyword)
        return {
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))