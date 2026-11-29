"""Skill taxonomy ORM model."""

from sqlalchemy import Column, Integer, JSON, String

from app.core.database import Base


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(100), default="general")
    aliases = Column(JSON, default=list)
