from typing import TypedDict, Literal


class MedicalState(TypedDict, total=False):
    messages: list
    next: Literal[
        "diagnostic_agent",
        "physician_review",
        "report_agent",
        "WAITING_PATIENT",
        "FINISH"
    ]
    patient_case: str
    question_count: int
    patient_answers: list
    current_question: str
    current_answer: str
    diagnostic_summary: str
    interim_care: str
    physician_treatment: str
    final_report: str
    pdf_file: str
    physician_review_required: bool