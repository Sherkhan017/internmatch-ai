"""Interview preparation endpoint."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.job import Job
from app.models.matching import JobMatch
from app.models.user import User
from app.services.interview_service import InterviewService

router = APIRouter(prefix="/api/interview", tags=["Interview"])


@router.post("/prepare")
def prepare_interview(
    job_id: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate tailored interview preparation content for a selected job."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    match = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id, JobMatch.job_id == job_id)
        .first()
    )

    service = InterviewService()
    return service.generate_preparation(job, match, current_user)
