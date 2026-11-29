"""Job and JobSkill ORM models."""

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    company = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    experience_level = Column(String(50), nullable=False)  # internship, entry_level, junior
    employment_type = Column(String(50), default="full_time")
    location = Column(String(255), default="")
    work_mode = Column(String(50), default="on_site")  # remote, hybrid, on_site
    salary_range = Column(String(100), default="")
    required_languages = Column(JSON, default=list)
    application_url = Column(String(500), default="")
    source = Column(String(255), default="InternMatch Demo")
    embedding = Column(JSON, default=list)
    is_demo = Column(Boolean, default=False)
    published_at = Column(Date, nullable=True)
    expires_at = Column(Date, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    skills = relationship("JobSkill", back_populates="job", cascade="all, delete-orphan")
    matches = relationship("JobMatch", back_populates="job", cascade="all, delete-orphan")
    saved_by = relationship("SavedJob", back_populates="job", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")


class JobSkill(Base):
    __tablename__ = "job_skills"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    is_required = Column(Boolean, default=True)

    job = relationship("Job", back_populates="skills")
    skill = relationship("Skill")
