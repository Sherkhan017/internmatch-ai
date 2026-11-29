"""Comprehensive unit and integration tests for InternMatch AI backend."""

import io
import os
import pytest
from docx import Document
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.ai.gap_analyzer import GapAnalyzer
from app.ai.match_scorer import MatchScorer
from app.ai.recommendation_engine import RecommendationEngine
from app.ai.skill_extractor import SkillExtractor
from app.ai.text_preprocessor import TextPreprocessor
from app.core.database import Base, get_db
from app.main import app
from app.models.job import Job, JobSkill
from app.models.skill import Skill

TEST_DB_URL = "sqlite:///./test_internmatch.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    # Seed minimal test jobs
    db = TestingSessionLocal()
    py = Skill(name="Python", category="language")
    sql = Skill(name="SQL", category="language")
    docker = Skill(name="Docker", category="devops")
    db.add_all([py, sql, docker])
    db.flush()

    job = Job(
        title="Python Developer Intern",
        company="TestCorp",
        description="Build Python and SQL backend services with REST APIs.",
        experience_level="internship",
        location="Almaty, Kazakhstan",
        work_mode="hybrid",
        required_languages=["English"],
        is_demo=True,
    )
    db.add(job)
    db.flush()
    db.add_all([
        JobSkill(job_id=job.id, skill_id=py.id, is_required=True),
        JobSkill(job_id=job.id, skill_id=sql.id, is_required=True),
        JobSkill(job_id=job.id, skill_id=docker.id, is_required=False),
    ])
    db.commit()
    db.close()

    yield

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("test_internmatch.db"):
        os.remove("test_internmatch.db")


def _register_and_login(email: str, password: str = "secret123", name: str = "Test Student") -> str:
    res = client.post(
        "/api/auth/register",
        json={"email": email, "password": password, "full_name": name},
    )
    assert res.status_code == 201
    return res.json()["access_token"]


def _make_docx_bytes(text: str) -> bytes:
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


# --- AI Engine Unit Tests ---

def test_skill_extractor_extracts_skills_and_languages():
    extractor = SkillExtractor()
    text = """
    Aruzhan Serikova
    Software Engineering Student at KBTU, Almaty, Kazakhstan
    Skills: Python, SQL, Git, React, FastAPI
    Languages: English, Russian, Kazakh
    """
    result = extractor.extract_all(text)
    assert "Python" in result["skills"]
    assert "SQL" in result["skills"]
    assert "FastAPI" in result["skills"]
    assert "English" in result["languages"]
    assert "Kazakh" in result["languages"]
    assert "Kazakhstan" in result["preferred_locations"]


def test_skill_extractor_handles_empty_cv():
    extractor = SkillExtractor()
    result = extractor.extract_all("")
    assert result["skills"] == []
    assert len(result["confidence_notes"]) >= 1


def test_text_preprocessor_cleans_whitespace():
    preprocessor = TextPreprocessor()
    cleaned = preprocessor.clean("Hello   world\n\n\n\nNext   line")
    assert "Hello world" in cleaned
    assert "Next line" in cleaned
    assert "   " not in cleaned


def test_match_scorer_explainable_scores():
    scorer = MatchScorer()
    result = scorer.score(
        candidate_skills={"python", "sql", "git"},
        required_skills={"python", "sql"},
        preferred_skills={"docker"},
        resume_embedding=[0.1] * 384,
        job_embedding=[0.1] * 384,
        candidate_experience="Internship",
        job_experience="internship",
        candidate_locations=["Almaty"],
        job_location="Almaty, Kazakhstan",
        job_work_mode="hybrid",
        candidate_languages=["English"],
        job_languages=["English"],
    )
    assert 0 <= result["overall_score"] <= 100
    assert result["skills_score"] >= 70
    assert "Python" in result["matched_skills"]
    assert "Docker" in result["missing_skills"]
    assert len(result["strengths"]) > 0


def test_gap_analyzer_and_roadmap():
    analyzer = GapAnalyzer()
    gap = analyzer.analyze(
        target_role="Junior Python Developer",
        candidate_skills={"Python", "SQL"},
        required_skills={"Python", "SQL", "FastAPI"},
        preferred_skills={"Docker"},
    )
    assert "FastAPI" in gap.missing_required
    assert "Docker" in gap.missing_preferred
    tasks = analyzer.generate_tasks(gap.priority_skills, "Junior Python Developer")
    assert len(tasks) >= 2


def test_recommendation_engine_detects_weak_phrases():
    engine_rec = RecommendationEngine()
    res = engine_rec.analyze_cv("Worked with Python and databases.", {"skills": ["Python"]})
    assert any(s["type"] == "description" for s in res["suggestions"])


# --- API Integration & Authorization Tests ---

def test_auth_flow_and_duplicate_email():
    token = _register_and_login("student1@example.com")
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "student1@example.com"

    dup = client.post(
        "/api/auth/register",
        json={"email": "student1@example.com", "password": "secret123", "full_name": "Dup"},
    )
    assert dup.status_code == 409


def test_resume_upload_validation_and_isolation():
    token1 = _register_and_login("user_a@example.com")
    token2 = _register_and_login("user_b@example.com")

    # Reject unsupported file type
    bad = client.post(
        "/api/resumes/upload",
        headers={"Authorization": f"Bearer {token1}"},
        files={"file": ("malware.exe", b"abc", "application/octet-stream")},
    )
    assert bad.status_code == 400

    # Reject empty file
    empty = client.post(
        "/api/resumes/upload",
        headers={"Authorization": f"Bearer {token1}"},
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert empty.status_code == 400

    # Upload valid DOCX
    cv_bytes = _make_docx_bytes(
        "Alex Johnson\nComputer Science Student\nSkills: Python, SQL, Git\nLanguages: English"
    )
    up = client.post(
        "/api/resumes/upload",
        headers={"Authorization": f"Bearer {token1}"},
        files={
            "file": (
                "cv.docx",
                cv_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert up.status_code == 201
    resume_id = up.json()["id"]

    # User B cannot access User A's resume
    forbidden = client.get(
        f"/api/resumes/{resume_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert forbidden.status_code == 404

    # Analyze resume
    analysis = client.post(
        f"/api/resumes/{resume_id}/analyze",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert analysis.status_code == 200
    assert "Python" in analysis.json()["skills"]

    # Run matching
    match_res = client.post(
        "/api/matching/analyze",
        headers={"Authorization": f"Bearer {token1}"},
        json={"resume_id": resume_id},
    )
    assert match_res.status_code == 200
    matches = match_res.json()
    assert len(matches) >= 1
    match_id = matches[0]["id"]

    # Gap analysis & Roadmap
    gap_res = client.get(
        f"/api/skills/gap-analysis?match_id={match_id}",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert gap_res.status_code == 200

    roadmap_res = client.post(
        f"/api/skills/roadmap?match_id={match_id}",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert roadmap_res.status_code == 200
    assert len(roadmap_res.json()["tasks"]) >= 1

    # Save job & Track application
    job_id = matches[0]["job_id"]
    save_res = client.post(
        f"/api/saved-jobs/{job_id}",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert save_res.status_code == 201

    app_res = client.post(
        "/api/applications",
        headers={"Authorization": f"Bearer {token1}"},
        json={"job_id": job_id, "status": "applied", "notes": "Applied online"},
    )
    assert app_res.status_code == 201

    # Dashboard summary reflects real DB counts
    dash = client.get(
        "/api/dashboard/summary",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert dash.status_code == 200
    assert dash.json()["total_jobs_analyzed"] >= 1
    assert dash.json()["saved_jobs_count"] == 1
    assert dash.json()["applications_count"] == 1
