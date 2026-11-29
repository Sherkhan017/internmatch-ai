"""Matching, Gap Analysis, and Roadmap Pydantic schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class MatchRequest(BaseModel):
    resume_id: int
    job_ids: Optional[List[int]] = None
    filters: Optional[dict] = None


class MatchResult(BaseModel):
    id: int
    job_id: int
    job_title: str = ""
    company: str = ""
    overall_score: float
    skills_score: float
    semantic_score: float
    experience_score: float
    location_score: float
    language_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    strengths: List[str]
    weaknesses: List[str]
    recommendation: str
    created_at: datetime

    class Config:
        from_attributes = True


class MatchListResponse(BaseModel):
    results: List[MatchResult]
    total: int


class GapAnalysis(BaseModel):
    target_role: str
    current_skills: List[str]
    missing_required: List[str]
    missing_preferred: List[str]
    transferable_skills: List[str]
    priority_skills: List[str]


class RoadmapTask(BaseModel):
    id: Optional[int] = None
    week_number: int
    title: str
    description: str
    skill_name: str
    is_completed: bool = False

    class Config:
        from_attributes = True


class RoadmapResponse(BaseModel):
    id: int
    target_role: str
    total_weeks: int
    tasks: List[RoadmapTask]

    class Config:
        from_attributes = True
