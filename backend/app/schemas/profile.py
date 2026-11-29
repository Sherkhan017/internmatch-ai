"""Candidate profile Pydantic schemas."""

from typing import List, Optional
from pydantic import BaseModel


class ProfileResponse(BaseModel):
    id: int
    education: str
    experience_level: str
    preferred_roles: List[str]
    preferred_locations: List[str]
    languages: List[str]
    summary: str
    skills: List[dict] = []

    class Config:
        from_attributes = True


class ProfileUpdate(BaseModel):
    education: Optional[str] = None
    experience_level: Optional[str] = None
    preferred_roles: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    languages: Optional[List[str]] = None
    summary: Optional[str] = None
    skills: Optional[List[str]] = None
