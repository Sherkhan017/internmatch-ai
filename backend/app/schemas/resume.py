"""Resume Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List
from pydantic import BaseModel


class ResumeResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    status: str
    parsed_data: Dict[str, Any] = {}
    uploaded_at: datetime

    class Config:
        from_attributes = True


class ResumeAnalysis(BaseModel):
    full_name: str = ""
    education: str = ""
    experience_level: str = ""
    skills: List[str] = []
    languages: List[str] = []
    preferred_roles: List[str] = []
    preferred_locations: List[str] = []
    projects: List[str] = []
    experience: List[str] = []
    summary: str = ""
    raw_text_preview: str = ""
    confidence_notes: List[str] = []
