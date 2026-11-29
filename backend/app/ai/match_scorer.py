"""Multi-dimensional explainable job matching scorer."""

from typing import Dict, List, Set

from app.core.config import settings
from app.ai.embedding_service import EmbeddingService


class MatchScorer:
    """Multi-dimensional job matching scorer.

    Scoring dimensions:
    - Skills compatibility (40%): Exact + transferable matching
    - Semantic similarity (30%): Cosine similarity between E5 embeddings
    - Experience level (15%): Rule-based compatibility matrix
    - Location & work mode (10%): Preference matching
    - Language (5%): Required language intersection
    """

    RELATED_SKILLS: Dict[str, List[str]] = {
        "python": ["django", "flask", "fastapi"],
        "javascript": ["typescript", "react", "vue", "angular", "node.js"],
        "typescript": ["javascript", "react", "angular"],
        "react": ["javascript", "typescript", "next.js"],
        "vue": ["javascript", "typescript"],
        "angular": ["javascript", "typescript"],
        "django": ["python", "flask", "fastapi"],
        "flask": ["python", "django", "fastapi"],
        "fastapi": ["python", "django", "flask"],
        "postgresql": ["sql", "mysql", "sqlite"],
        "mysql": ["sql", "postgresql", "sqlite"],
        "sql": ["postgresql", "mysql", "sqlite"],
        "docker": ["kubernetes", "ci/cd"],
        "aws": ["gcp", "azure"],
        "git": ["github", "gitlab"],
        "numpy": ["pandas", "scikit-learn"],
        "pandas": ["numpy", "sql"],
        "scikit-learn": ["numpy", "pandas", "machine learning"],
        "tensorflow": ["pytorch", "keras", "deep learning"],
        "pytorch": ["tensorflow", "keras", "deep learning"],
    }

    EXPERIENCE_COMPAT: Dict[str, Dict[str, float]] = {
        "Internship": {"internship": 100.0, "entry_level": 75.0, "junior": 45.0},
        "Entry Level": {"internship": 85.0, "entry_level": 100.0, "junior": 75.0},
        "Junior": {"internship": 60.0, "entry_level": 85.0, "junior": 100.0},
    }

    def __init__(self):
        self.embedding_service = EmbeddingService()

    def score(
        self,
        candidate_skills: Set[str],
        required_skills: Set[str],
        preferred_skills: Set[str],
        resume_embedding: List[float],
        job_embedding: List[float],
        candidate_experience: str,
        job_experience: str,
        candidate_locations: List[str],
        job_location: str,
        job_work_mode: str,
        candidate_languages: List[str],
        job_languages: List[str],
    ) -> Dict:
        """Calculate multi-dimensional match score with transparent explanations."""
        skills_result = self._score_skills(candidate_skills, required_skills, preferred_skills)
        semantic_score = self._score_semantic(resume_embedding, job_embedding)
        experience_score = self._score_experience(candidate_experience, job_experience)
        location_score = self._score_location(candidate_locations, job_location, job_work_mode)
        language_score = self._score_language(candidate_languages, job_languages)

        overall = (
            skills_result["score"] * settings.MATCH_WEIGHT_SKILLS
            + semantic_score * settings.MATCH_WEIGHT_SEMANTIC
            + experience_score * settings.MATCH_WEIGHT_EXPERIENCE
            + location_score * settings.MATCH_WEIGHT_LOCATION
            + language_score * settings.MATCH_WEIGHT_LANGUAGE
        )

        strengths, weaknesses = self._build_explanation(
            skills_result,
            semantic_score,
            experience_score,
            location_score,
            language_score,
            candidate_experience,
            job_experience,
            job_work_mode,
            candidate_languages,
            job_languages,
        )

        return {
            "overall_score": round(overall, 1),
            "skills_score": round(skills_result["score"], 1),
            "semantic_score": round(semantic_score, 1),
            "experience_score": round(experience_score, 1),
            "location_score": round(location_score, 1),
            "language_score": round(language_score, 1),
            "matched_skills": skills_result["matched"],
            "missing_skills": skills_result["missing"],
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendation": self._get_recommendation(overall),
        }

    def _score_skills(
        self,
        candidate: Set[str],
        required: Set[str],
        preferred: Set[str],
    ) -> Dict:
        """Score skill compatibility."""
        candidate_lower = {s.lower() for s in candidate}
        required_lower = {s.lower() for s in required}
        preferred_lower = {s.lower() for s in preferred}
        all_job_skills = required_lower | preferred_lower

        if not all_job_skills:
            return {"score": 50.0, "matched": [], "missing": [], "transferable": []}

        matched = candidate_lower & all_job_skills
        missing_required = required_lower - candidate_lower
        missing_preferred = preferred_lower - candidate_lower

        transferable_matches = set()
        for missing_skill in (missing_required | missing_preferred):
            related = self.RELATED_SKILLS.get(missing_skill, [])
            if any(r in candidate_lower for r in related):
                transferable_matches.add(missing_skill)

        required_rate = (
            len(matched & required_lower) / len(required_lower) if required_lower else 1.0
        )
        preferred_rate = (
            len(matched & preferred_lower) / len(preferred_lower) if preferred_lower else 1.0
        )
        transferable_bonus = len(transferable_matches) * 0.5 / max(len(all_job_skills), 1)

        score = (required_rate * 0.7 + preferred_rate * 0.3) * 100.0
        score = min(100.0, score + transferable_bonus * 20.0)

        def fmt(s: str) -> str:
            return s.upper() if len(s) <= 3 else s.title()

        matched_display = sorted(fmt(s) for s in matched)
        missing_display = sorted(
            fmt(s) for s in (missing_required | missing_preferred) - transferable_matches
        )

        return {
            "score": score,
            "matched": matched_display,
            "missing": missing_display,
            "transferable": sorted(fmt(s) for s in transferable_matches),
        }

    def _score_semantic(self, resume_emb: List[float], job_emb: List[float]) -> float:
        """Score semantic similarity between CV and job description."""
        if not resume_emb or not job_emb:
            return 50.0

        sim = self.embedding_service.cosine_similarity(resume_emb, job_emb)
        # Map cosine similarity (typically 0.3–0.9 for E5, or 0.0–0.6 for fallback) to 0–100
        score = max(0.0, min(100.0, (sim - 0.2) / 0.65 * 100.0))
        return score

    def _score_experience(self, candidate_level: str, job_level: str) -> float:
        """Score experience level compatibility."""
        compat = self.EXPERIENCE_COMPAT.get(candidate_level, {})
        return compat.get(job_level, 65.0)

    def _score_location(
        self, candidate_locations: List[str], job_location: str, work_mode: str
    ) -> float:
        """Score location and work mode compatibility."""
        if work_mode == "remote":
            return 100.0
        if not candidate_locations or not job_location:
            return 70.0

        candidate_lower = [loc.lower() for loc in candidate_locations]
        job_lower = job_location.lower()

        if any(loc in job_lower for loc in candidate_lower):
            return 100.0
        if "remote" in candidate_lower and work_mode == "hybrid":
            return 70.0
        return 35.0

    def _score_language(self, candidate_langs: List[str], job_langs: List[str]) -> float:
        """Score language compatibility."""
        if not job_langs:
            return 100.0
        if not candidate_langs:
            return 50.0  # Transparent neutral score when CV lacks language info

        candidate_lower = {lang.lower() for lang in candidate_langs}
        job_lower = {lang.lower() for lang in job_langs}
        matched = candidate_lower & job_lower
        return (len(matched) / len(job_lower)) * 100.0

    def _build_explanation(
        self,
        skills_result: Dict,
        semantic: float,
        experience: float,
        location: float,
        language: float,
        cand_exp: str,
        job_exp: str,
        work_mode: str,
        cand_langs: List[str],
        job_langs: List[str],
    ) -> tuple:
        """Build human-readable strengths and weaknesses."""
        strengths = []
        weaknesses = []

        if skills_result["score"] >= 70:
            strengths.append(f"Strong skills match ({len(skills_result['matched'])} matching skills)")
        elif skills_result["score"] >= 40:
            strengths.append(f"Partial skills match ({len(skills_result['matched'])} matching skills)")
        else:
            weaknesses.append(
                f"Limited skills overlap — {len(skills_result['missing'])} key skills missing"
            )

        if skills_result.get("transferable"):
            strengths.append(
                f"Transferable background for: {', '.join(skills_result['transferable'])}"
            )

        if semantic >= 70:
            strengths.append("CV content aligns well with the role description")
        elif semantic < 40:
            weaknesses.append("CV description differs significantly from the job posting")

        if experience >= 80:
            strengths.append(f"Experience level ({cand_exp}) fits the {job_exp} requirement")
        elif experience < 50:
            weaknesses.append(f"Experience level ({cand_exp}) may be a stretch for {job_exp}")

        if location >= 80:
            if work_mode == "remote":
                strengths.append("Remote position — location is flexible")
            else:
                strengths.append("Location matches your preferences")
        elif location < 50:
            weaknesses.append("On-site location may not match your preferred regions")

        if not cand_langs and job_langs:
            weaknesses.append(
                f"Languages not detected in CV (job requires {', '.join(job_langs)})"
            )
        elif language >= 80 and job_langs:
            strengths.append("Language requirements are satisfied")
        elif language < 50:
            weaknesses.append("Some required languages are not listed in the CV")

        return strengths, weaknesses

    def _get_recommendation(self, score: float) -> str:
        """Get a clear recommendation label based on the overall score."""
        if score >= 80:
            return "Excellent match — strongly recommended to apply"
        if score >= 65:
            return "Good match — worth applying"
        if score >= 50:
            return "Moderate match — consider building missing skills first"
        if score >= 35:
            return "Weak match — significant skill gaps exist"
        return "Low match — not recommended without further preparation"
