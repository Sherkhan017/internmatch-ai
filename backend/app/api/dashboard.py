"""Dashboard analytics summary endpoint."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.application import Application, SavedJob
from app.models.matching import JobMatch
from app.models.user import User
from app.schemas.application import DashboardSummary

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Calculate real-time dashboard statistics from database records."""
    matches = db.query(JobMatch).filter(JobMatch.user_id == current_user.id).all()

    total_analyzed = len(matches)
    best_score = max((m.overall_score for m in matches), default=0.0)
    avg_score = (
        sum(m.overall_score for m in matches) / total_analyzed if total_analyzed > 0 else 0.0
    )

    missing_counts: dict[str, int] = {}
    for m in matches:
        for skill in m.missing_skills or []:
            missing_counts[skill] = missing_counts.get(skill, 0) + 1
    top_missing = sorted(missing_counts, key=missing_counts.get, reverse=True)[:5]

    saved_count = db.query(SavedJob).filter(SavedJob.user_id == current_user.id).count()
    apps_count = db.query(Application).filter(Application.user_id == current_user.id).count()
    interviews = (
        db.query(Application)
        .filter(
            Application.user_id == current_user.id,
            Application.status == "interview",
            Application.interview_at >= datetime.now(timezone.utc).date(),
        )
        .count()
    )

    recent_matches = sorted(matches, key=lambda m: m.overall_score, reverse=True)[:5]
    recent_data = [
        {
            "match_id": m.id,
            "job_id": m.job_id,
            "job_title": m.job.title if m.job else "",
            "company": m.job.company if m.job else "",
            "score": round(m.overall_score, 1),
        }
        for m in recent_matches
    ]

    return DashboardSummary(
        total_jobs_analyzed=total_analyzed,
        best_match_score=round(best_score, 1),
        average_match_score=round(avg_score, 1),
        saved_jobs_count=saved_count,
        applications_count=apps_count,
        interviews_upcoming=interviews,
        top_missing_skills=top_missing,
        recent_matches=recent_data,
    )
