"""Skill gap analyzer and learning roadmap task generator."""

from typing import Dict, List, Set

from app.schemas.matching import GapAnalysis


class GapAnalyzer:
    """Analyzes skill gaps and generates actionable weekly learning tasks."""

    TRANSFERABLE: Dict[str, List[str]] = {
        "Python": ["Django", "Flask", "FastAPI"],
        "JavaScript": ["TypeScript", "React", "Vue", "Node.js"],
        "SQL": ["PostgreSQL", "MySQL"],
        "Java": ["Kotlin", "Spring"],
        "React": ["Next.js", "Vue"],
    }

    LEARNING_TEMPLATES: Dict[str, List[Dict]] = {
        "FastAPI": [
            {
                "title": "Learn FastAPI fundamentals",
                "desc": "Study FastAPI path operations, Pydantic request/response models, and dependency injection.",
            },
            {
                "title": "Build a small REST API with FastAPI",
                "desc": "Create a CRUD service connected to SQLite/PostgreSQL with automatic OpenAPI docs.",
            },
        ],
        "Docker": [
            {
                "title": "Understand Docker containers & images",
                "desc": "Learn Dockerfile syntax, image layers, and port/volume mapping.",
            },
            {
                "title": "Containerize an application",
                "desc": "Write a Dockerfile and docker-compose.yml for a backend + database stack.",
            },
        ],
        "PostgreSQL": [
            {
                "title": "Practice PostgreSQL & SQL queries",
                "desc": "Practice JOINs, aggregations, subqueries, and indexing strategies.",
            },
        ],
        "React": [
            {
                "title": "React components and hooks",
                "desc": "Build reusable functional components using useState, useEffect, and custom hooks.",
            },
        ],
        "TypeScript": [
            {
                "title": "TypeScript type system basics",
                "desc": "Practice interfaces, union types, generics, and typing React props/API responses.",
            },
        ],
        "Git": [
            {
                "title": "Git branching and collaboration workflow",
                "desc": "Practice feature branches, pull requests, resolving merge conflicts, and clean commits.",
            },
        ],
        "Pytest": [
            {
                "title": "Write unit and API tests with Pytest",
                "desc": "Use Pytest fixtures, parametrize, and FastAPI TestClient to test endpoints.",
            },
        ],
        "CI/CD": [
            {
                "title": "Set up a GitHub Actions CI pipeline",
                "desc": "Automate linting and unit test execution on every pull request.",
            },
        ],
        "Kubernetes": [
            {
                "title": "Kubernetes core concepts",
                "desc": "Learn Pods, Deployments, and Services using a local cluster.",
            },
        ],
        "AWS": [
            {
                "title": "AWS core cloud services",
                "desc": "Explore EC2, S3, and RDS fundamentals and deploy a sample web service.",
            },
        ],
    }

    DEFAULT_TEMPLATE = {
        "title": "Learn {skill} fundamentals",
        "desc": "Study official {skill} documentation and build a small hands-on mini-project.",
    }

    def analyze(
        self,
        target_role: str,
        candidate_skills: Set[str],
        required_skills: Set[str],
        preferred_skills: Set[str],
    ) -> GapAnalysis:
        """Perform skill gap analysis."""
        candidate_lower = {s.lower(): s for s in candidate_skills}
        required_lower = {s.lower(): s for s in required_skills}
        preferred_lower = {s.lower(): s for s in preferred_skills}

        current = [
            candidate_lower[s]
            for s in candidate_lower
            if s in (required_lower.keys() | preferred_lower.keys())
        ]
        missing_req = [required_lower[s] for s in required_lower if s not in candidate_lower]
        missing_pref = [preferred_lower[s] for s in preferred_lower if s not in candidate_lower]

        transferable = []
        for skill in candidate_skills:
            for related in self.TRANSFERABLE.get(skill, []):
                if related.lower() in required_lower or related.lower() in preferred_lower:
                    entry = f"{skill} → {related}"
                    if entry not in transferable:
                        transferable.append(entry)

        priority = sorted(missing_req)[:5] + sorted(missing_pref)[:3]

        return GapAnalysis(
            target_role=target_role,
            current_skills=sorted(current),
            missing_required=sorted(missing_req),
            missing_preferred=sorted(missing_pref),
            transferable_skills=transferable,
            priority_skills=priority,
        )

    def generate_tasks(self, priority_skills: List[str], target_role: str) -> List[Dict]:
        """Generate weekly learning tasks for priority skills."""
        tasks = []
        week = 1

        if not priority_skills:
            tasks.append({
                "week": 1,
                "title": f"Build a portfolio project for {target_role}",
                "description": "Combine your existing skills into a well-tested, documented GitHub project.",
                "skill": "Portfolio",
            })
            return tasks

        for skill in priority_skills:
            templates = self.LEARNING_TEMPLATES.get(skill, [])
            if not templates:
                tasks.append({
                    "week": week,
                    "title": self.DEFAULT_TEMPLATE["title"].format(skill=skill),
                    "description": self.DEFAULT_TEMPLATE["desc"].format(skill=skill),
                    "skill": skill,
                })
            else:
                for tmpl in templates:
                    tasks.append({
                        "week": week,
                        "title": tmpl["title"],
                        "description": tmpl["desc"],
                        "skill": skill,
                    })
            week += 1

        return tasks
