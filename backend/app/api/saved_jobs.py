"""Saved jobs endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.application import SavedJob
from app.models.job import Job
from app.models.user import User

router = APIRouter(prefix="/api/saved-jobs", tags=["Saved Jobs"])


@router.get("")
def list_saved_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all saved jobs for the current user."""
    saved = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id)
        .order_by(SavedJob.saved_at.desc())
        .all()
    )
    return [
        {
            "id": s.id,
            "job_id": s.job_id,
            "job_title": s.job.title if s.job else "",
            "company": s.job.company if s.job else "",
            "location": s.job.location if s.job else "",
            "work_mode": s.job.work_mode if s.job else "",
            "saved_at": s.saved_at.isoformat() if s.saved_at else "",
        }
        for s in saved
    ]


@router.post("/{job_id}", status_code=status.HTTP_201_CREATED)
def save_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Bookmark a job for later."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    existing = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == job_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Job already saved")

    db.add(SavedJob(user_id=current_user.id, job_id=job_id))
    db.commit()
    return {"message": "Job saved", "job_id": job_id}


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def unsave_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove a job from the saved list."""
    saved = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == job_id)
        .first()
    )
    if not saved:
        raise HTTPException(status_code=404, detail="Saved job not found")
    db.delete(saved)
    db.commit()
