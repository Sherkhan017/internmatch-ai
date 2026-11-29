"""AI Job Matching endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.matching import JobMatch
from app.models.user import User
from app.schemas.matching import MatchListResponse, MatchRequest, MatchResult
from app.services.matching_service import MatchingService

router = APIRouter(prefix="/api/matching", tags=["Matching"])


@router.post("/analyze", response_model=list[MatchResult])
def run_matching(
    request: MatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Run AI matching between a resume and available jobs."""
    service = MatchingService(db)
    try:
        return service.match(
            user=current_user,
            resume_id=request.resume_id,
            job_ids=request.job_ids,
            filters=request.filters,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/results", response_model=MatchListResponse)
def list_matches(
    resume_id: Optional[int] = Query(None),
    min_score: float = Query(0.0, ge=0.0, le=100.0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List saved match results for the current user."""
    query = db.query(JobMatch).filter(
        JobMatch.user_id == current_user.id,
        JobMatch.overall_score >= min_score,
    )
    if resume_id is not None:
        query = query.filter(JobMatch.resume_id == resume_id)

    matches = query.order_by(JobMatch.overall_score.desc()).all()
    results = [
        MatchResult(
            id=m.id,
            job_id=m.job_id,
            job_title=m.job.title if m.job else "",
            company=m.job.company if m.job else "",
            overall_score=m.overall_score,
            skills_score=m.skills_score,
            semantic_score=m.semantic_score,
            experience_score=m.experience_score,
            location_score=m.location_score,
            language_score=m.language_score,
            matched_skills=m.matched_skills or [],
            missing_skills=m.missing_skills or [],
            strengths=m.strengths or [],
            weaknesses=m.weaknesses or [],
            recommendation=m.recommendation or "",
            created_at=m.created_at,
        )
        for m in matches
    ]
    return MatchListResponse(results=results, total=len(results))


@router.get("/results/{match_id}", response_model=MatchResult)
def get_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific match result by ID."""
    match = (
        db.query(JobMatch)
        .filter(JobMatch.id == match_id, JobMatch.user_id == current_user.id)
        .first()
    )
    if not match:
        raise HTTPException(status_code=404, detail="Match result not found")

    return MatchResult(
        id=match.id,
        job_id=match.job_id,
        job_title=match.job.title if match.job else "",
        company=match.job.company if match.job else "",
        overall_score=match.overall_score,
        skills_score=match.skills_score,
        semantic_score=match.semantic_score,
        experience_score=match.experience_score,
        location_score=match.location_score,
        language_score=match.language_score,
        matched_skills=match.matched_skills or [],
        missing_skills=match.missing_skills or [],
        strengths=match.strengths or [],
        weaknesses=match.weaknesses or [],
        recommendation=match.recommendation or "",
        created_at=match.created_at,
    )
