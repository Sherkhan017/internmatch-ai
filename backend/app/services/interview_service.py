"""Interview preparation generator service."""

from typing import Optional

from app.models.job import Job
from app.models.matching import JobMatch
from app.models.user import User


class InterviewService:
    """Generates interview preparation content based on job requirements and candidate match."""

    TECHNICAL_TEMPLATES = {
        "Python": [
            {
                "q": "Explain the difference between a list and a tuple in Python.",
                "hint": "Focus on mutability, memory usage, and when to use each.",
            },
            {
                "q": "What are Python decorators and when would you use them?",
                "hint": "Explain wrapping functions/methods for logging, auth, caching.",
            },
        ],
        "JavaScript": [
            {
                "q": "What is the difference between var, let, and const?",
                "hint": "Discuss block vs function scoping, hoisting, and reassignment.",
            },
            {
                "q": "Explain how closures and the event loop work in JavaScript.",
                "hint": "Inner functions retaining outer scope; call stack, callback queue, microtasks.",
            },
        ],
        "React": [
            {
                "q": "What are React hooks (useState, useEffect) and why are they used?",
                "hint": "Managing state and side effects in functional components.",
            },
            {
                "q": "How does React decide when to re-render a component?",
                "hint": "State/props changes, virtual DOM diffing, keys in lists.",
            },
        ],
        "SQL": [
            {
                "q": "What is the difference between INNER JOIN and LEFT JOIN?",
                "hint": "Explain which unmatched rows are preserved in each join.",
            },
            {
                "q": "How would you speed up a slow SQL query?",
                "hint": "Indexes, EXPLAIN plan, avoiding SELECT *, reducing N+1 queries.",
            },
        ],
        "Docker": [
            {
                "q": "What is the difference between a Docker image and a container?",
                "hint": "Read-only template vs running isolated instance.",
            },
        ],
        "Git": [
            {
                "q": "Explain the difference between git merge and git rebase.",
                "hint": "Preserving branch history vs creating a linear commit history.",
            },
        ],
        "FastAPI": [
            {
                "q": "Why does FastAPI use Pydantic and Python type hints?",
                "hint": "Automatic request validation, serialization, and OpenAPI schema generation.",
            },
        ],
        "default": [
            {
                "q": "Describe a technical challenge you faced in a project and how you solved it.",
                "hint": "Use the STAR structure: Situation, Task, Action, Result.",
            },
            {
                "q": "How do you debug an unfamiliar bug in a codebase?",
                "hint": "Reproduce reliably, inspect logs/stack trace, isolate variables, write a test.",
            },
        ],
    }

    HR_QUESTIONS = [
        {
            "q": "Tell me about yourself and why you are interested in this role.",
            "hint": "Summarize your degree, key projects, and what excites you about this position.",
        },
        {
            "q": "Why do you want to work at this company?",
            "hint": "Reference their product, tech stack, or engineering culture.",
        },
        {
            "q": "Describe a time you worked in a team and resolved a disagreement.",
            "hint": "Focus on listening, objective trade-offs, and shared goals.",
        },
        {
            "q": "What is a technical area you are currently working to improve?",
            "hint": "Pick a real skill gap and explain the concrete steps you are taking to learn it.",
        },
    ]

    def generate_preparation(
        self,
        job: Job,
        match: Optional[JobMatch],
        user: User,
    ) -> dict:
        """Generate structured interview preparation content for a vacancy."""
        job_skills = [js.skill.name for js in job.skills if js.skill]

        technical_questions = []
        for skill in job_skills:
            for item in self.TECHNICAL_TEMPLATES.get(skill, [])[:2]:
                technical_questions.append({
                    "category": skill,
                    "question": item["q"],
                    "answer_hint": item["hint"],
                })

        for item in self.TECHNICAL_TEMPLATES["default"]:
            technical_questions.append({
                "category": "General",
                "question": item["q"],
                "answer_hint": item["hint"],
            })

        topics_to_revise = []
        if match and match.missing_skills:
            topics_to_revise.extend(
                f"Review {skill} fundamentals and core terminology"
                for skill in match.missing_skills[:5]
            )
        topics_to_revise.append(f"Research {job.company} products and engineering blog")
        topics_to_revise.append(f"Prepare 2–3 thoughtful questions about the {job.title} team")

        exercises = self._generate_exercises(set(job_skills))

        return {
            "job_title": job.title,
            "company": job.company,
            "experience_level": job.experience_level,
            "technical_questions": technical_questions,
            "hr_questions": self.HR_QUESTIONS,
            "topics_to_revise": topics_to_revise,
            "practical_exercises": exercises,
            "tips": [
                "Use the STAR method (Situation, Task, Action, Result) for behavioral questions.",
                "Be honest about what you know and what you are currently learning.",
                "Walk the interviewer through your thought process out loud during coding tasks.",
            ],
        }

    def _generate_exercises(self, skills: set) -> list:
        """Generate practical coding exercises tailored to job skills."""
        skill_exercises = {
            "Python": "Write a function that groups a list of words by their anagrams without using external libraries.",
            "JavaScript": "Implement a debounce(fn, delay) utility function from scratch.",
            "React": "Build a searchable, filterable list component with loading and empty states.",
            "SQL": "Write a SQL query to find the second-highest salary in each department.",
            "FastAPI": "Create a POST endpoint with Pydantic validation that returns HTTP 422 on invalid input.",
            "Docker": "Write a multi-stage Dockerfile for a Python or Node.js web service.",
        }
        exercises = [
            {"skill": skill, "exercise": skill_exercises[skill]}
            for skill in sorted(skills)
            if skill in skill_exercises
        ]
        if not exercises:
            exercises.append({
                "skill": "General",
                "exercise": "Build a small REST API with two endpoints and unit tests.",
            })
        return exercises
