"""Job Pydantic schemas."""

from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    company: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=10)
    experience_level: str = Field(default="entry_level")
    employment_type: str = Field(default="full_time")
    location: str = Field(default="")
    work_mode: str = Field(default="on_site")
    salary_range: str = Field(default="")
    required_languages: List[str] = []
    application_url: str = Field(default="")
    source: str = Field(default="InternMatch Demo")
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    published_at: Optional[date] = None
    expires_at: Optional[date] = None


class JobUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    description: Optional[str] = None
    experience_level: Optional[str] = None
    employment_type: Optional[str] = None
    location: Optional[str] = None
    work_mode: Optional[str] = None
    salary_range: Optional[str] = None
    required_languages: Optional[List[str]] = None
    application_url: Optional[str] = None


class JobSkillInfo(BaseModel):
    name: str
    is_required: bool

    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    description: str
    experience_level: str
    employment_type: str
    location: str
    work_mode: str
    salary_range: str
    required_languages: List[str]
    application_url: str
    source: str
    is_demo: bool
    skills: List[JobSkillInfo] = []
    published_at: Optional[date] = None
    expires_at: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    jobs: List[JobResponse]
    total: int
    page: int
    per_page: int
