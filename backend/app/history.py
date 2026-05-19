"""
Consultation history persistence module (bonus feature)
Stores completed consultations in JSON format for future reference
"""

import json
import os
from datetime import datetime
from typing import Dict, Any
from pathlib import Path


class ConsultationHistory:
    """Manages consultation history persistence"""
    
    def __init__(self, history_dir: str = "consultation_history"):
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(exist_ok=True)
    
    def save_consultation(self, thread_id: str, state: Dict[str, Any]) -> str:
        """
        Save a completed consultation to history
        
        Args:
            thread_id: Unique identifier for the consultation
            state: Final state of the consultation
            
        Returns:
            Path to the saved history file
        """
        if not state.get("final_report"):
            raise ValueError("Cannot save incomplete consultation (no final report)")
        
        # Create filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"consultation_{thread_id}_{timestamp}.json"
        filepath = self.history_dir / filename
        
        # Prepare history entry
        history_entry = {
            "thread_id": thread_id,
            "timestamp": datetime.now().isoformat(),
            "patient_case": state.get("patient_case"),
            "question_count": state.get("question_count"),
            "patient_answers": state.get("patient_answers"),
            "diagnostic_summary": state.get("diagnostic_summary"),
            "interim_care": state.get("interim_care"),
            "physician_treatment": state.get("physician_treatment"),
            "final_report": state.get("final_report"),
            "pdf_file": state.get("pdf_file"),
            "status": "completed"
        }
        
        # Save to JSON file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(history_entry, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def get_consultation(self, thread_id: str) -> Dict[str, Any]:
        """
        Retrieve a consultation from history by thread_id
        
        Args:
            thread_id: Unique identifier for the consultation
            
        Returns:
            Consultation history entry or None if not found
        """
        # Search for files matching the thread_id
        for filepath in self.history_dir.glob(f"consultation_{thread_id}_*.json"):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return None
    
    def list_consultations(self, limit: int = 10) -> list:
        """
        List recent consultations
        
        Args:
            limit: Maximum number of consultations to return
            
        Returns:
            List of consultation summaries
        """
        consultations = []
        
        # Get all history files sorted by modification time (newest first)
        files = sorted(
            self.history_dir.glob("consultation_*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )
        
        for filepath in files[:limit]:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                consultations.append({
                    "thread_id": data.get("thread_id"),
                    "timestamp": data.get("timestamp"),
                    "patient_case": data.get("patient_case"),
                    "status": data.get("status")
                })
        
        return consultations
    
    def search_by_case(self, keyword: str) -> list:
        """
        Search consultations by keyword in patient case
        
        Args:
            keyword: Keyword to search for
            
        Returns:
            List of matching consultations
        """
        results = []
        keyword_lower = keyword.lower()
        
        for filepath in self.history_dir.glob("consultation_*.json"):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                patient_case = data.get("patient_case", "")
                
                if keyword_lower in patient_case.lower():
                    results.append({
                        "thread_id": data.get("thread_id"),
                        "timestamp": data.get("timestamp"),
                        "patient_case": patient_case,
                        "status": data.get("status")
                    })
        
        return results


# Global history instance
history = ConsultationHistory()
