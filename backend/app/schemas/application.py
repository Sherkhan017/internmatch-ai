"""Application Tracker and Dashboard Pydantic schemas."""

from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ApplicationCreate(BaseModel):
    job_id: int
    status: str = Field(default="saved")
    notes: str = Field(default="")
    applied_at: Optional[date] = None


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    applied_at: Optional[date] = None
    interview_at: Optional[date] = None


class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    job_title: str = ""
    company: str = ""
    status: str
    notes: str
    applied_at: Optional[date]
    interview_at: Optional[date]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DashboardSummary(BaseModel):
    total_jobs_analyzed: int = 0
    best_match_score: float = 0.0
    average_match_score: float = 0.0
    saved_jobs_count: int = 0
    applications_count: int = 0
    interviews_upcoming: int = 0
    top_missing_skills: List[str] = []
    recent_matches: List[dict] = []
