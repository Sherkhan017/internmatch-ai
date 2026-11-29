"""Candidate profile endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.skill import Skill
from app.models.user import CandidateProfile, CandidateSkill, User
from app.schemas.profile import ProfileResponse, ProfileUpdate

router = APIRouter(prefix="/api/profile", tags=["Profile"])


@router.get("", response_model=ProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the current user's candidate profile."""
    profile = (
        db.query(CandidateProfile)
        .filter(CandidateProfile.user_id == current_user.id)
        .first()
    )
    if not profile:
        profile = CandidateProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)

    skills_list = [
        {
            "id": cs.skill_id,
            "name": cs.skill.name if cs.skill else "",
            "category": cs.skill.category if cs.skill else "",
            "proficiency": cs.proficiency_level,
            "source": cs.source,
        }
        for cs in profile.skills
    ]

    return ProfileResponse(
        id=profile.id,
        education=profile.education or "",
        experience_level=profile.experience_level or "Entry Level",
        preferred_roles=profile.preferred_roles or [],
        preferred_locations=profile.preferred_locations or [],
        languages=profile.languages or [],
        summary=profile.summary or "",
        skills=skills_list,
    )


@router.patch("", response_model=ProfileResponse)
def update_profile(
    update: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the current user's candidate profile (including manual skills)."""
    profile = (
        db.query(CandidateProfile)
        .filter(CandidateProfile.user_id == current_user.id)
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    update_data = update.model_dump(exclude_unset=True)
    skills_input = update_data.pop("skills", None)

    for field, value in update_data.items():
        setattr(profile, field, value)

    if skills_input is not None:
        db.query(CandidateSkill).filter(CandidateSkill.profile_id == profile.id).delete()
        for skill_name in skills_input:
            cleaned = skill_name.strip()
            if not cleaned:
                continue
            skill = db.query(Skill).filter(Skill.name == cleaned).first()
            if not skill:
                skill = Skill(name=cleaned)
                db.add(skill)
                db.flush()
            db.add(
                CandidateSkill(
                    profile_id=profile.id,
                    skill_id=skill.id,
                    source="manual",
                )
            )

    db.commit()
    db.refresh(profile)
    return get_profile(current_user=current_user, db=db)
