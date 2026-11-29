"""InternMatch AI FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models  # noqa: F401 - ensure all models are registered
from app.api import (
    applications,
    auth,
    dashboard,
    interview,
    jobs,
    matching,
    profile,
    resumes,
    saved_jobs,
    skills,
)
from app.core.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="InternMatch AI",
    description="AI-powered career assistant for students seeking internships and junior positions",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(resumes.router)
app.include_router(jobs.router)
app.include_router(matching.router)
app.include_router(skills.router)
app.include_router(applications.router)
app.include_router(saved_jobs.router)
app.include_router(dashboard.router)
app.include_router(interview.router)


@app.get("/")
def root():
    return {"name": "InternMatch AI", "version": "1.0.0", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
