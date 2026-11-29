"""Skills taxonomy, skill gap analysis, and learning roadmap endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.application import LearningRoadmap, LearningTask
from app.models.skill import Skill
from app.models.user import User
from app.schemas.matching import GapAnalysis, RoadmapResponse, RoadmapTask
from app.services.matching_service import MatchingService

router = APIRouter(prefix="/api/skills", tags=["Skills"])


@router.get("")
def list_skills(
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """List all skills in the taxonomy."""
    query = db.query(Skill)
    if category:
        query = query.filter(Skill.category == category)
    if search:
        query = query.filter(Skill.name.ilike(f"%{search}%"))
    skills = query.order_by(Skill.name).all()
    return [{"id": s.id, "name": s.name, "category": s.category} for s in skills]


@router.get("/gap-analysis", response_model=GapAnalysis)
def get_gap_analysis(
    match_id: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get skill gap analysis for a specific match result."""
    service = MatchingService(db)
    try:
        return service.gap_analysis(user=current_user, match_id=match_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/roadmap", response_model=RoadmapResponse)
def generate_roadmap(
    match_id: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a personalized learning roadmap based on a match result."""
    service = MatchingService(db)
    try:
        return service.generate_roadmap(user=current_user, match_id=match_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/roadmaps", response_model=list[RoadmapResponse])
def list_roadmaps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all learning roadmaps for the current user."""
    roadmaps = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )
    return [
        RoadmapResponse(
            id=r.id,
            target_role=r.target_role,
            total_weeks=r.total_weeks,
            tasks=[
                RoadmapTask(
                    id=t.id,
                    week_number=t.week_number,
                    title=t.title,
                    description=t.description,
                    skill_name=t.skill_name,
                    is_completed=bool(t.is_completed),
                )
                for t in r.tasks
            ],
        )
        for r in roadmaps
    ]


@router.patch("/roadmap-tasks/{task_id}")
def toggle_roadmap_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Toggle completion status of a learning roadmap task."""
    task = (
        db.query(LearningTask)
        .join(LearningRoadmap)
        .filter(LearningTask.id == task_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="Learning task not found")

    task.is_completed = 0 if task.is_completed else 1
    db.commit()
    return {"id": task.id, "is_completed": bool(task.is_completed)}
