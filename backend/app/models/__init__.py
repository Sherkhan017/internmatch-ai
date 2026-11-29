"""Import all ORM models for SQLAlchemy metadata and Alembic autodiscovery."""

from app.models.user import User, CandidateProfile, CandidateSkill
from app.models.resume import Resume
from app.models.skill import Skill
from app.models.job import Job, JobSkill
from app.models.matching import JobMatch
from app.models.application import SavedJob, Application, LearningRoadmap, LearningTask

__all__ = [
    "User",
    "CandidateProfile",
    "CandidateSkill",
    "Resume",
    "Skill",
    "Job",
    "JobSkill",
    "JobMatch",
    "SavedJob",
    "Application",
    "LearningRoadmap",
    "LearningTask",
]
