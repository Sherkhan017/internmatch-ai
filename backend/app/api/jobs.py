"""Job listing, search, filtering, and CSV import endpoints."""

import csv
import io
from typing import Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.job import Job, JobSkill
from app.models.skill import Skill
from app.models.user import User
from app.schemas.job import JobCreate, JobListResponse, JobResponse, JobSkillInfo, JobUpdate

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


def _get_or_create_skill(db: Session, name: str) -> Skill:
    skill = db.query(Skill).filter(Skill.name == name).first()
    if not skill:
        skill = Skill(name=name)
        db.add(skill)
        db.flush()
    return skill


def _job_to_response(job: Job) -> JobResponse:
    skills = [
        JobSkillInfo(name=js.skill.name, is_required=js.is_required)
        for js in job.skills
        if js.skill
    ]
    return JobResponse(
        id=job.id,
        title=job.title,
        company=job.company,
        description=job.description,
        experience_level=job.experience_level,
        employment_type=job.employment_type,
        location=job.location or "",
        work_mode=job.work_mode or "on_site",
        salary_range=job.salary_range or "",
        required_languages=job.required_languages or [],
        application_url=job.application_url or "",
        source=job.source or "",
        is_demo=job.is_demo,
        skills=skills,
        published_at=job.published_at,
        expires_at=job.expires_at,
        created_at=job.created_at,
    )


@router.get("", response_model=JobListResponse)
def list_jobs(
    page: int = Query(1, ge=1),
    per_page: int = Query(12, ge=1, le=50),
    search: Optional[str] = None,
    experience_level: Optional[str] = None,
    work_mode: Optional[str] = None,
    location: Optional[str] = None,
    skill: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """List jobs with search, filtering, and pagination."""
    query = db.query(Job)

    if search:
        term = f"%{search}%"
        query = query.filter(
            (Job.title.ilike(term)) | (Job.company.ilike(term)) | (Job.description.ilike(term))
        )
    if experience_level:
        query = query.filter(Job.experience_level == experience_level)
    if work_mode:
        query = query.filter(Job.work_mode == work_mode)
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    if skill:
        query = query.join(JobSkill).join(Skill).filter(Skill.name.ilike(f"%{skill}%"))

    total = query.count()
    jobs = (
        query.order_by(Job.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return JobListResponse(
        jobs=[_job_to_response(j) for j in jobs],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get a single job by ID."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return _job_to_response(job)


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    job_data: JobCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new job listing."""
    job = Job(
        title=job_data.title,
        company=job_data.company,
        description=job_data.description,
        experience_level=job_data.experience_level,
        employment_type=job_data.employment_type,
        location=job_data.location,
        work_mode=job_data.work_mode,
        salary_range=job_data.salary_range,
        required_languages=job_data.required_languages,
        application_url=job_data.application_url,
        source=job_data.source,
        published_at=job_data.published_at,
        expires_at=job_data.expires_at,
    )
    db.add(job)
    db.flush()

    for skill_name in job_data.required_skills:
        skill = _get_or_create_skill(db, skill_name.strip())
        db.add(JobSkill(job_id=job.id, skill_id=skill.id, is_required=True))
    for skill_name in job_data.preferred_skills:
        skill = _get_or_create_skill(db, skill_name.strip())
        db.add(JobSkill(job_id=job.id, skill_id=skill.id, is_required=False))

    db.commit()
    db.refresh(job)
    return _job_to_response(job)


@router.post("/import", status_code=status.HTTP_201_CREATED)
async def import_jobs_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Import jobs from a CSV file (columns: title, company, description, experience_level, location, work_mode, required_skills)."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are supported")

    raw = await file.read()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    created_count = 0

    for row in reader:
        title = (row.get("title") or "").strip()
        company = (row.get("company") or "").strip()
        description = (row.get("description") or "").strip()
        if not title or not company or len(description) < 10:
            continue

        job = Job(
            title=title,
            company=company,
            description=description,
            experience_level=(row.get("experience_level") or "entry_level").strip(),
            location=(row.get("location") or "Remote").strip(),
            work_mode=(row.get("work_mode") or "remote").strip(),
            salary_range=(row.get("salary_range") or "").strip(),
            source=(row.get("source") or "CSV Import").strip(),
            is_demo=False,
        )
        db.add(job)
        db.flush()

        for s in (row.get("required_skills") or "").split(","):
            if s.strip():
                sk = _get_or_create_skill(db, s.strip())
                db.add(JobSkill(job_id=job.id, skill_id=sk.id, is_required=True))

        created_count += 1

    db.commit()
    return {"imported": created_count}


@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    update: JobUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a job listing."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    for field, value in update.model_dump(exclude_unset=True).items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return _job_to_response(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a job listing."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
