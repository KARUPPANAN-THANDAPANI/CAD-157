from pydantic import BaseModel
from typing import Optional

class ReportRequest(BaseModel):
    doctor_notes: str
    # Add validation for note length, content, etc.

def validate_medical_notes(notes: str) -> dict:
    """Validate doctor's notes for medical appropriateness"""
    if len(notes) < 10:
        return {"valid": False, "error": "Notes too short"}
    
    if any(word in notes.lower() for word in ["fuck", "shit", "damn"]):
        return {"valid": False, "error": "Inappropriate language detected"}
    
    return {"valid": True}

def sanitize_input(text: str) -> str:
    """Sanitize input to prevent injection attacks"""
    # Remove potentially harmful characters
    import re
    return re.sub(r'[<>{}]', '', text)