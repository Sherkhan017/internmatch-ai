"""Job matching, skill gap analysis, and learning roadmap service."""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.ai.embedding_service import EmbeddingService
from app.ai.gap_analyzer import GapAnalyzer
from app.ai.match_scorer import MatchScorer
from app.models.application import LearningRoadmap, LearningTask
from app.models.job import Job
from app.models.matching import JobMatch
from app.models.resume import Resume
from app.models.user import CandidateProfile, User
from app.schemas.matching import GapAnalysis, MatchResult, RoadmapResponse, RoadmapTask


class MatchingService:
    """Orchestrates AI matching, skill gap analysis, and roadmap generation."""

    def __init__(self, db: Session):
        self.db = db
        self.scorer = MatchScorer()
        self.gap_analyzer = GapAnalyzer()
        self.embedding_service = EmbeddingService()

    def match(
        self,
        user: User,
        resume_id: int,
        job_ids: Optional[List[int]] = None,
        filters: Optional[dict] = None,
    ) -> List[MatchResult]:
        """Run multi-dimensional matching between a resume and available jobs."""
        resume = (
            self.db.query(Resume)
            .filter(Resume.id == resume_id, Resume.user_id == user.id)
            .first()
        )
        if not resume:
            raise ValueError("Resume not found")
        if resume.status != "analyzed":
            raise ValueError("Resume must be analyzed before matching")

        profile = (
            self.db.query(CandidateProfile)
            .filter(CandidateProfile.user_id == user.id)
            .first()
        )

        candidate_skills = set()
        if profile:
            for cs in profile.skills:
                if cs.skill:
                    candidate_skills.add(cs.skill.name.lower())

        jobs_query = self.db.query(Job)
        if job_ids:
            jobs_query = jobs_query.filter(Job.id.in_(job_ids))
        jobs = jobs_query.all()

        if filters:
            jobs = self._apply_filters(jobs, filters)

        if not jobs:
            return []

        for job in jobs:
            if not job.embedding:
                job.embedding = self.embedding_service.embed_passage(
                    f"{job.title} {job.company} {job.description}"
                )
        self.db.commit()

        results: List[MatchResult] = []
        for job in jobs:
            required_skills = set()
            preferred_skills = set()
            for js in job.skills:
                if js.skill:
                    if js.is_required:
                        required_skills.add(js.skill.name.lower())
                    else:
                        preferred_skills.add(js.skill.name.lower())

            score_result = self.scorer.score(
                candidate_skills=candidate_skills,
                required_skills=required_skills,
                preferred_skills=preferred_skills,
                resume_embedding=resume.embedding or [],
                job_embedding=job.embedding or [],
                candidate_experience=profile.experience_level if profile else "Entry Level",
                job_experience=job.experience_level,
                candidate_locations=profile.preferred_locations if profile else [],
                job_location=job.location or "",
                job_work_mode=job.work_mode or "on_site",
                candidate_languages=profile.languages if profile else [],
                job_languages=job.required_languages or [],
            )

            self.db.query(JobMatch).filter(
                JobMatch.user_id == user.id,
                JobMatch.resume_id == resume.id,
                JobMatch.job_id == job.id,
            ).delete()

            match_record = JobMatch(
                resume_id=resume.id,
                job_id=job.id,
                user_id=user.id,
                overall_score=score_result["overall_score"],
                skills_score=score_result["skills_score"],
                semantic_score=score_result["semantic_score"],
                experience_score=score_result["experience_score"],
                location_score=score_result["location_score"],
                language_score=score_result["language_score"],
                matched_skills=score_result["matched_skills"],
                missing_skills=score_result["missing_skills"],
                strengths=score_result["strengths"],
                weaknesses=score_result["weaknesses"],
                recommendation=score_result["recommendation"],
            )
            self.db.add(match_record)
            self.db.flush()

            results.append(
                MatchResult(
                    id=match_record.id,
                    job_id=job.id,
                    job_title=job.title,
                    company=job.company,
                    overall_score=match_record.overall_score,
                    skills_score=match_record.skills_score,
                    semantic_score=match_record.semantic_score,
                    experience_score=match_record.experience_score,
                    location_score=match_record.location_score,
                    language_score=match_record.language_score,
                    matched_skills=match_record.matched_skills,
                    missing_skills=match_record.missing_skills,
                    strengths=match_record.strengths,
                    weaknesses=match_record.weaknesses,
                    recommendation=match_record.recommendation,
                    created_at=match_record.created_at,
                )
            )

        self.db.commit()
        results.sort(key=lambda r: r.overall_score, reverse=True)
        return results

    def gap_analysis(self, user: User, match_id: int) -> GapAnalysis:
        """Perform skill gap analysis for a specific match result."""
        match_record = (
            self.db.query(JobMatch)
            .filter(JobMatch.id == match_id, JobMatch.user_id == user.id)
            .first()
        )
        if not match_record:
            raise ValueError("Match not found")

        job = match_record.job
        profile = (
            self.db.query(CandidateProfile)
            .filter(CandidateProfile.user_id == user.id)
            .first()
        )

        candidate_skills = set()
        if profile:
            for cs in profile.skills:
                if cs.skill:
                    candidate_skills.add(cs.skill.name)

        required = set()
        preferred = set()
        for js in job.skills:
            if js.skill:
                if js.is_required:
                    required.add(js.skill.name)
                else:
                    preferred.add(js.skill.name)

        return self.gap_analyzer.analyze(
            target_role=job.title,
            candidate_skills=candidate_skills,
            required_skills=required,
            preferred_skills=preferred,
        )

    def generate_roadmap(self, user: User, match_id: int) -> RoadmapResponse:
        """Generate and persist a personalized learning roadmap for a match."""
        match_record = (
            self.db.query(JobMatch)
            .filter(JobMatch.id == match_id, JobMatch.user_id == user.id)
            .first()
        )
        if not match_record:
            raise ValueError("Match not found")

        gap = self.gap_analysis(user, match_id)
        job = match_record.job

        tasks_data = self.gap_analyzer.generate_tasks(gap.priority_skills, job.title)
        total_weeks = max((t["week"] for t in tasks_data), default=1)

        roadmap = LearningRoadmap(
            user_id=user.id,
            job_match_id=match_record.id,
            target_role=job.title,
            total_weeks=total_weeks,
        )
        self.db.add(roadmap)
        self.db.flush()

        for task_data in tasks_data:
            self.db.add(
                LearningTask(
                    roadmap_id=roadmap.id,
                    week_number=task_data["week"],
                    title=task_data["title"],
                    description=task_data["description"],
                    skill_name=task_data["skill"],
                )
            )

        self.db.commit()
        self.db.refresh(roadmap)

        return RoadmapResponse(
            id=roadmap.id,
            target_role=roadmap.target_role,
            total_weeks=roadmap.total_weeks,
            tasks=[
                RoadmapTask(
                    id=t.id,
                    week_number=t.week_number,
                    title=t.title,
                    description=t.description,
                    skill_name=t.skill_name,
                    is_completed=bool(t.is_completed),
                )
                for t in roadmap.tasks
            ],
        )

    def _apply_filters(self, jobs: list, filters: dict) -> list:
        """Apply optional hard filters to the job list."""
        filtered = jobs
        if filters.get("work_mode"):
            filtered = [j for j in filtered if j.work_mode == filters["work_mode"]]
        if filters.get("experience_level"):
            filtered = [j for j in filtered if j.experience_level == filters["experience_level"]]
        if filters.get("location"):
            loc = filters["location"].lower()
            filtered = [
                j
                for j in filtered
                if loc in (j.location or "").lower() or j.work_mode == "remote"
            ]
        return filtered
