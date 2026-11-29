"""Seed the database with skills taxonomy and 25 realistic demo vacancies."""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import Base, SessionLocal, engine
from app.models.job import Job, JobSkill
from app.models.skill import Skill

Base.metadata.create_all(bind=engine)

SKILLS_DATA = [
    ("Python", "language"), ("JavaScript", "language"), ("TypeScript", "language"),
    ("Java", "language"), ("C++", "language"), ("C#", "language"),
    ("Go", "language"), ("Rust", "language"), ("SQL", "language"),
    ("HTML", "language"), ("CSS", "language"), ("Dart", "language"),
    ("React", "framework"), ("Vue", "framework"), ("Angular", "framework"),
    ("Next.js", "framework"), ("Node.js", "framework"), ("Express", "framework"),
    ("Django", "framework"), ("Flask", "framework"), ("FastAPI", "framework"),
    ("Spring", "framework"), ("Tailwind CSS", "framework"), ("Flutter", "framework"),
    ("PostgreSQL", "database"), ("MySQL", "database"), ("MongoDB", "database"),
    ("Redis", "database"), ("SQLite", "database"), ("Firebase", "database"),
    ("Docker", "devops"), ("Kubernetes", "devops"), ("CI/CD", "devops"),
    ("AWS", "cloud"), ("Git", "tool"), ("Linux", "tool"), ("Nginx", "tool"),
    ("NumPy", "data"), ("Pandas", "data"), ("Scikit-learn", "ml"),
    ("TensorFlow", "ml"), ("PyTorch", "ml"), ("NLP", "ml"),
    ("Machine Learning", "ml"), ("Deep Learning", "ml"),
    ("Pytest", "testing"), ("Jest", "testing"), ("Selenium", "testing"),
    ("REST API", "concept"), ("Agile", "methodology"), ("OOP", "concept"),
    ("Data Structures", "concept"), ("Algorithms", "concept"), ("Microservices", "concept"),
]

DEMO_JOBS = [
    {
        "title": "Python Developer Intern",
        "company": "TechFlow Solutions (Demo)",
        "description": "Join our backend team to build and maintain Python-based services. You will work with experienced developers on real projects, write unit tests, and participate in code reviews.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "hybrid",
        "salary_range": "150,000 - 250,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "SQL", "Git"],
        "preferred_skills": ["FastAPI", "Docker", "PostgreSQL", "Pytest"],
    },
    {
        "title": "Junior Backend Developer",
        "company": "DataBridge Inc. (Demo)",
        "description": "Develop RESTful APIs, work with relational databases, and implement business logic in Python. Knowledge of FastAPI or Django is a strong plus.",
        "experience_level": "junior",
        "employment_type": "full_time",
        "location": "Astana, Kazakhstan",
        "work_mode": "on_site",
        "salary_range": "300,000 - 450,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "SQL", "REST API", "Git"],
        "preferred_skills": ["FastAPI", "Django", "PostgreSQL", "Docker", "Pytest"],
    },
    {
        "title": "Frontend Developer Intern",
        "company": "PixelCraft Studio (Demo)",
        "description": "Build modern user interfaces using React and TypeScript, collaborate with designers, and learn best practices in responsive web development.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "hybrid",
        "salary_range": "120,000 - 200,000 KZT/month",
        "required_languages": ["English"],
        "required_skills": ["JavaScript", "React", "HTML", "CSS"],
        "preferred_skills": ["TypeScript", "Tailwind CSS", "Git", "REST API"],
    },
    {
        "title": "Junior Full-Stack Developer",
        "company": "CloudNest Technologies (Demo)",
        "description": "Build features end-to-end using React on the frontend and Python/Node.js on the backend in a collaborative remote team with mentorship.",
        "experience_level": "junior",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$800 - $1,500/month",
        "required_languages": ["English"],
        "required_skills": ["JavaScript", "React", "Python", "SQL", "Git"],
        "preferred_skills": ["TypeScript", "Node.js", "PostgreSQL", "Docker", "REST API"],
    },
    {
        "title": "Data Analyst Intern",
        "company": "InsightHub Analytics (Demo)",
        "description": "Analyze business datasets, write SQL queries, and build Python reports and dashboards to support data-driven product decisions.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "on_site",
        "salary_range": "140,000 - 220,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "SQL", "Pandas"],
        "preferred_skills": ["NumPy", "Git", "PostgreSQL"],
    },
    {
        "title": "Junior ML Engineer",
        "company": "NeuralPath AI (Demo)",
        "description": "Work on data preprocessing, feature engineering, model training, and evaluation using Python and scikit-learn or TensorFlow.",
        "experience_level": "entry_level",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$1,000 - $2,000/month",
        "required_languages": ["English"],
        "required_skills": ["Python", "Machine Learning", "NumPy", "Pandas"],
        "preferred_skills": ["Scikit-learn", "TensorFlow", "SQL", "Docker", "Git"],
    },
    {
        "title": "Software Engineering Intern",
        "company": "GlobalTech Partners (Demo)",
        "description": "Summer rotational internship for CS/SE students across backend, frontend, and DevOps with senior engineer mentorship.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Astana, Kazakhstan",
        "work_mode": "on_site",
        "salary_range": "180,000 - 280,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "Git", "OOP"],
        "preferred_skills": ["JavaScript", "SQL", "Docker", "Agile", "REST API"],
    },
    {
        "title": "React Developer (Junior)",
        "company": "WebForge Digital (Demo)",
        "description": "Implement responsive UI components in React + TypeScript, integrate with REST APIs, and write automated component tests.",
        "experience_level": "junior",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$1,200 - $2,000/month",
        "required_languages": ["English"],
        "required_skills": ["React", "JavaScript", "TypeScript", "HTML", "CSS"],
        "preferred_skills": ["Tailwind CSS", "Jest", "REST API", "Git", "Next.js"],
    },
    {
        "title": "Junior DevOps Engineer",
        "company": "ScaleStack Infrastructure (Demo)",
        "description": "Manage cloud infrastructure, set up CI/CD pipelines, and containerize services using Docker and Linux.",
        "experience_level": "entry_level",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$1,000 - $1,800/month",
        "required_languages": ["English"],
        "required_skills": ["Linux", "Docker", "Git", "CI/CD"],
        "preferred_skills": ["Kubernetes", "AWS", "Python", "Nginx"],
    },
    {
        "title": "Backend Python Developer",
        "company": "FinServe Technologies (Demo)",
        "description": "Build secure fintech APIs in Python, design PostgreSQL schemas, and write thorough unit and integration tests.",
        "experience_level": "junior",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "hybrid",
        "salary_range": "350,000 - 550,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "PostgreSQL", "SQL", "REST API", "Git"],
        "preferred_skills": ["FastAPI", "Docker", "Redis", "Pytest", "CI/CD"],
    },
    {
        "title": "AI/ML Intern",
        "company": "DeepVision Labs (Demo)",
        "description": "Research-oriented internship in deep learning and NLP. Preprocess datasets, train neural networks, and evaluate metrics.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$600 - $1,000/month",
        "required_languages": ["English"],
        "required_skills": ["Python", "Machine Learning", "NumPy"],
        "preferred_skills": ["PyTorch", "TensorFlow", "Deep Learning", "Pandas", "Git"],
    },
    {
        "title": "Junior Java Developer",
        "company": "Enterprise Logic Corp (Demo)",
        "description": "Develop enterprise microservices with Java and Spring Boot, design SQL schemas, and collaborate in Agile sprints.",
        "experience_level": "junior",
        "employment_type": "full_time",
        "location": "Astana, Kazakhstan",
        "work_mode": "on_site",
        "salary_range": "350,000 - 500,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Java", "Spring", "SQL", "Git"],
        "preferred_skills": ["PostgreSQL", "Docker", "REST API", "Microservices", "Agile"],
    },
    {
        "title": "Frontend Engineer Intern",
        "company": "UXPrime Design (Demo)",
        "description": "Work closely with UX designers to turn Figma mockups into clean, accessible web interfaces.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "hybrid",
        "salary_range": "130,000 - 200,000 KZT/month",
        "required_languages": ["English"],
        "required_skills": ["HTML", "CSS", "JavaScript"],
        "preferred_skills": ["React", "TypeScript", "Tailwind CSS", "Git"],
    },
    {
        "title": "Junior Python/Django Developer",
        "company": "EduTech Platform (Demo)",
        "description": "Develop backend features for an online learning platform using Django, PostgreSQL, and REST APIs.",
        "experience_level": "entry_level",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$900 - $1,600/month",
        "required_languages": ["English"],
        "required_skills": ["Python", "Django", "SQL", "Git"],
        "preferred_skills": ["PostgreSQL", "REST API", "Docker", "Redis", "HTML"],
    },
    {
        "title": "QA Engineer Intern",
        "company": "QualityFirst Software (Demo)",
        "description": "Write test cases, automate web and API checks with Python and Pytest/Selenium, and report bugs.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "on_site",
        "salary_range": "120,000 - 180,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "SQL", "Git"],
        "preferred_skills": ["Pytest", "Selenium", "REST API", "Agile"],
    },
    {
        "title": "Mobile Developer Intern (Flutter)",
        "company": "AppCraft Mobile (Demo)",
        "description": "Build cross-platform mobile apps using Flutter and Dart and connect them to RESTful backends.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Astana, Kazakhstan",
        "work_mode": "hybrid",
        "salary_range": "150,000 - 230,000 KZT/month",
        "required_languages": ["English"],
        "required_skills": ["Dart", "Flutter", "Git"],
        "preferred_skills": ["REST API", "Firebase", "OOP"],
    },
    {
        "title": "Junior Data Engineer",
        "company": "DataStream Analytics (Demo)",
        "description": "Build ETL pipelines in Python, optimize PostgreSQL queries, and maintain analytics warehouses.",
        "experience_level": "entry_level",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$1,200 - $2,200/month",
        "required_languages": ["English"],
        "required_skills": ["Python", "SQL", "PostgreSQL", "Git"],
        "preferred_skills": ["Docker", "AWS", "Pandas", "Linux", "CI/CD"],
    },
    {
        "title": "Vue.js Developer (Junior)",
        "company": "GreenTech Innovations (Demo)",
        "description": "Build dashboards for sustainability analytics using Vue.js, TypeScript, and Tailwind CSS.",
        "experience_level": "junior",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$1,000 - $1,800/month",
        "required_languages": ["English"],
        "required_skills": ["Vue", "JavaScript", "HTML", "CSS", "Git"],
        "preferred_skills": ["TypeScript", "REST API", "Tailwind CSS", "Node.js"],
    },
    {
        "title": "C++ Developer Intern",
        "company": "GameForge Studios (Demo)",
        "description": "Work with our engine team on performance-critical C++ modules, data structures, and algorithms.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "on_site",
        "salary_range": "160,000 - 250,000 KZT/month",
        "required_languages": ["English"],
        "required_skills": ["C++", "OOP", "Data Structures", "Algorithms", "Git"],
        "preferred_skills": ["Python", "Linux"],
    },
    {
        "title": "Junior Cloud Engineer",
        "company": "SkyNet Cloud Services (Demo)",
        "description": "Manage AWS infrastructure, automate deployments with Docker and CI/CD, and monitor Linux servers.",
        "experience_level": "entry_level",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$1,500 - $2,500/month",
        "required_languages": ["English"],
        "required_skills": ["AWS", "Linux", "Docker", "Git"],
        "preferred_skills": ["Kubernetes", "CI/CD", "Python", "Nginx"],
    },
    {
        "title": "Full-Stack Developer Intern",
        "company": "StartupHub Incubator (Demo)",
        "description": "Prototype MVPs for early-stage startups across frontend (React) and backend (Python/Node.js).",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Almaty, Kazakhstan",
        "work_mode": "hybrid",
        "salary_range": "170,000 - 270,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["JavaScript", "Python", "HTML", "CSS", "Git"],
        "preferred_skills": ["React", "Node.js", "SQL", "Docker", "REST API"],
    },
    {
        "title": "NLP Engineer Intern",
        "company": "LangTech AI (Demo)",
        "description": "Research internship focused on NLP for Kazakh, Russian, and English text classification and embeddings.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Astana, Kazakhstan",
        "work_mode": "hybrid",
        "salary_range": "180,000 - 300,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "NLP", "Machine Learning", "NumPy"],
        "preferred_skills": ["PyTorch", "Pandas", "Deep Learning", "Git"],
    },
    {
        "title": "Junior Backend Developer (Node.js)",
        "company": "StreamLine Services (Demo)",
        "description": "Build scalable REST APIs using Node.js, Express, and MongoDB with clean TypeScript code.",
        "experience_level": "junior",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$1,100 - $1,900/month",
        "required_languages": ["English"],
        "required_skills": ["JavaScript", "Node.js", "Express", "MongoDB", "Git"],
        "preferred_skills": ["TypeScript", "Docker", "REST API", "Redis"],
    },
    {
        "title": "Junior Software Developer",
        "company": "CivicTech Solutions (Demo)",
        "description": "Develop digital public services using Python, JavaScript, and PostgreSQL in an Agile team.",
        "experience_level": "entry_level",
        "employment_type": "full_time",
        "location": "Astana, Kazakhstan",
        "work_mode": "on_site",
        "salary_range": "280,000 - 400,000 KZT/month",
        "required_languages": ["English", "Russian"],
        "required_skills": ["Python", "JavaScript", "SQL", "Git", "REST API"],
        "preferred_skills": ["React", "PostgreSQL", "Docker", "Agile"],
    },
    {
        "title": "Machine Learning Intern",
        "company": "HealthAI Research (Demo)",
        "description": "Preprocess tabular datasets, train predictive models with Scikit-learn, and document experiments.",
        "experience_level": "internship",
        "employment_type": "full_time",
        "location": "Remote",
        "work_mode": "remote",
        "salary_range": "$700 - $1,200/month",
        "required_languages": ["English"],
        "required_skills": ["Python", "Machine Learning", "Pandas", "NumPy"],
        "preferred_skills": ["Scikit-learn", "SQL", "Git", "Deep Learning"],
    },
]


def seed_database() -> None:
    """Seed skills and 25 demo jobs if the database is empty."""
    db = SessionLocal()
    try:
        if db.query(Job).count() > 0:
            print("Database already seeded. Skipping.")
            return

        skill_map = {}
        for existing in db.query(Skill).all():
            skill_map[existing.name] = existing.id

        for name, category in SKILLS_DATA:
            if name not in skill_map:
                skill = Skill(name=name, category=category)
                db.add(skill)
                db.flush()
                skill_map[name] = skill.id

        for job_data in DEMO_JOBS:
            job = Job(
                title=job_data["title"],
                company=job_data["company"],
                description=job_data["description"],
                experience_level=job_data["experience_level"],
                employment_type=job_data["employment_type"],
                location=job_data["location"],
                work_mode=job_data["work_mode"],
                salary_range=job_data.get("salary_range", ""),
                required_languages=job_data.get("required_languages", []),
                source="InternMatch Demo Data",
                is_demo=True,
                published_at=date.today(),
            )
            db.add(job)
            db.flush()

            for skill_name in job_data.get("required_skills", []):
                if skill_name in skill_map:
                    db.add(JobSkill(job_id=job.id, skill_id=skill_map[skill_name], is_required=True))
            for skill_name in job_data.get("preferred_skills", []):
                if skill_name in skill_map:
                    db.add(JobSkill(job_id=job.id, skill_id=skill_map[skill_name], is_required=False))

        db.commit()
        print(f"Seeded {len(skill_map)} skills and {len(DEMO_JOBS)} demo jobs.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
