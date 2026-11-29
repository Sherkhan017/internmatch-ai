"""Resume processing and analysis service."""

from sqlalchemy.orm import Session

from app.ai.document_parser import DocumentParser
from app.ai.embedding_service import EmbeddingService
from app.ai.recommendation_engine import RecommendationEngine
from app.ai.skill_extractor import SkillExtractor
from app.ai.text_preprocessor import TextPreprocessor
from app.models.resume import Resume
from app.models.skill import Skill
from app.models.user import CandidateProfile, CandidateSkill, User
from app.schemas.resume import ResumeAnalysis


class ResumeService:
    """Service for resume parsing, analysis, and profile synchronization."""

    def __init__(self, db: Session):
        self.db = db
        self.parser = DocumentParser()
        self.preprocessor = TextPreprocessor()
        self.extractor = SkillExtractor()
        self.embedding_service = EmbeddingService()
        self.recommender = RecommendationEngine()

    def analyze(self, resume: Resume, user: User) -> ResumeAnalysis:
        """Analyze a resume: extract text, skills, embeddings, and update profile."""
        resume.status = "analyzing"
        self.db.commit()

        try:
            raw_text = self.parser.parse(resume.file_path, resume.file_type)
            if not raw_text.strip():
                resume.status = "error"
                self.db.commit()
                return ResumeAnalysis(
                    confidence_notes=["Could not extract any text from the uploaded document."]
                )

            cleaned_text = self.preprocessor.clean(raw_text)
            extracted = self.extractor.extract_all(cleaned_text)
            embedding = self.embedding_service.embed_query(cleaned_text)

            resume.raw_text = raw_text
            resume.parsed_data = extracted
            resume.embedding = embedding
            resume.status = "analyzed"

            self._update_profile(user, extracted)
            self.db.commit()

            return ResumeAnalysis(
                full_name=extracted.get("full_name", ""),
                education=extracted.get("education", ""),
                experience_level=extracted.get("experience_level", "Entry Level"),
                skills=extracted.get("skills", []),
                languages=extracted.get("languages", []),
                preferred_roles=extracted.get("preferred_roles", []),
                preferred_locations=extracted.get("preferred_locations", []),
                projects=extracted.get("projects", []),
                experience=extracted.get("experience", []),
                summary=extracted.get("summary", ""),
                raw_text_preview=cleaned_text[:500],
                confidence_notes=extracted.get("confidence_notes", []),
            )
        except Exception:
            resume.status = "error"
            self.db.commit()
            raise

    def get_improvements(self, resume: Resume, target_job_skills: list[str] | None = None) -> dict:
        """Return CV improvement suggestions for an analyzed resume."""
        return self.recommender.analyze_cv(
            raw_text=resume.raw_text or "",
            parsed_data=resume.parsed_data or {},
            target_job_skills=target_job_skills,
        )

    def _update_profile(self, user: User, extracted: dict) -> None:
        """Update or create the candidate profile from extracted CV fields."""
        profile = (
            self.db.query(CandidateProfile)
            .filter(CandidateProfile.user_id == user.id)
            .first()
        )
        if not profile:
            profile = CandidateProfile(user_id=user.id)
            self.db.add(profile)
            self.db.flush()

        if extracted.get("education"):
            profile.education = extracted["education"]
        if extracted.get("experience_level"):
            profile.experience_level = extracted["experience_level"]
        if extracted.get("preferred_roles"):
            profile.preferred_roles = extracted["preferred_roles"]
        if extracted.get("preferred_locations"):
            profile.preferred_locations = extracted["preferred_locations"]
        if extracted.get("languages"):
            profile.languages = extracted["languages"]
        if extracted.get("summary"):
            profile.summary = extracted["summary"]

        for skill_name in extracted.get("skills", []):
            skill = self.db.query(Skill).filter(Skill.name == skill_name).first()
            if not skill:
                skill = Skill(name=skill_name)
                self.db.add(skill)
                self.db.flush()

            existing = (
                self.db.query(CandidateSkill)
                .filter(
                    CandidateSkill.profile_id == profile.id,
                    CandidateSkill.skill_id == skill.id,
                )
                .first()
            )
            if not existing:
                self.db.add(
                    CandidateSkill(
                        profile_id=profile.id,
                        skill_id=skill.id,
                        source="cv",
                    )
                )
