"""Skill and structured CV information extraction using rules and NLP patterns."""

import re
from typing import Dict, List, Set


class SkillExtractor:
    """Extracts skills and structured information from CV text using rules and NLP."""

    SKILL_TAXONOMY: Dict[str, Dict] = {
        # Programming Languages
        "Python": {"category": "language", "aliases": ["python3", "python 3"]},
        "JavaScript": {"category": "language", "aliases": ["js", "es6", "es2015", "ecmascript"]},
        "TypeScript": {"category": "language", "aliases": ["ts"]},
        "Java": {"category": "language", "aliases": []},
        "C++": {"category": "language", "aliases": ["cpp", "c plus plus"]},
        "C#": {"category": "language", "aliases": ["csharp", "c sharp"]},
        "Go": {"category": "language", "aliases": ["golang"]},
        "Rust": {"category": "language", "aliases": []},
        "PHP": {"category": "language", "aliases": []},
        "Ruby": {"category": "language", "aliases": []},
        "Swift": {"category": "language", "aliases": []},
        "Kotlin": {"category": "language", "aliases": []},
        "Dart": {"category": "language", "aliases": []},
        "R": {"category": "language", "aliases": []},
        "Scala": {"category": "language", "aliases": []},
        "HTML": {"category": "language", "aliases": ["html5"]},
        "CSS": {"category": "language", "aliases": ["css3"]},
        "SQL": {"category": "language", "aliases": []},
        # Frameworks & Libraries
        "React": {"category": "framework", "aliases": ["reactjs", "react.js"]},
        "Vue": {"category": "framework", "aliases": ["vuejs", "vue.js"]},
        "Angular": {"category": "framework", "aliases": ["angularjs"]},
        "Next.js": {"category": "framework", "aliases": ["nextjs"]},
        "Node.js": {"category": "framework", "aliases": ["nodejs", "node"]},
        "Express": {"category": "framework", "aliases": ["expressjs", "express.js"]},
        "Django": {"category": "framework", "aliases": []},
        "Flask": {"category": "framework", "aliases": []},
        "FastAPI": {"category": "framework", "aliases": ["fast api"]},
        "Spring": {"category": "framework", "aliases": ["spring boot", "springboot"]},
        "Laravel": {"category": "framework", "aliases": []},
        "Rails": {"category": "framework", "aliases": ["ruby on rails"]},
        "Flutter": {"category": "framework", "aliases": []},
        "Tailwind CSS": {"category": "framework", "aliases": ["tailwind", "tailwindcss"]},
        "Bootstrap": {"category": "framework", "aliases": []},
        # Databases
        "PostgreSQL": {"category": "database", "aliases": ["postgres", "psql"]},
        "MySQL": {"category": "database", "aliases": []},
        "MongoDB": {"category": "database", "aliases": ["mongo"]},
        "Redis": {"category": "database", "aliases": []},
        "SQLite": {"category": "database", "aliases": []},
        "Firebase": {"category": "database", "aliases": []},
        "Elasticsearch": {"category": "database", "aliases": ["elastic"]},
        # DevOps & Tools
        "Docker": {"category": "devops", "aliases": []},
        "Kubernetes": {"category": "devops", "aliases": ["k8s"]},
        "AWS": {"category": "cloud", "aliases": ["amazon web services"]},
        "Azure": {"category": "cloud", "aliases": ["microsoft azure"]},
        "GCP": {"category": "cloud", "aliases": ["google cloud", "google cloud platform"]},
        "Git": {"category": "tool", "aliases": []},
        "GitHub": {"category": "tool", "aliases": []},
        "GitLab": {"category": "tool", "aliases": []},
        "CI/CD": {"category": "devops", "aliases": ["cicd", "continuous integration"]},
        "Jenkins": {"category": "devops", "aliases": []},
        "Terraform": {"category": "devops", "aliases": []},
        "Linux": {"category": "tool", "aliases": ["ubuntu", "centos", "debian"]},
        "Nginx": {"category": "tool", "aliases": []},
        # Data & AI
        "NumPy": {"category": "data", "aliases": ["numpy"]},
        "Pandas": {"category": "data", "aliases": ["pandas"]},
        "Scikit-learn": {"category": "ml", "aliases": ["sklearn", "scikit learn"]},
        "TensorFlow": {"category": "ml", "aliases": ["tf"]},
        "PyTorch": {"category": "ml", "aliases": ["torch"]},
        "Keras": {"category": "ml", "aliases": []},
        "OpenCV": {"category": "ml", "aliases": ["cv2"]},
        "NLP": {"category": "ml", "aliases": ["natural language processing"]},
        "Machine Learning": {"category": "ml", "aliases": ["ml"]},
        "Deep Learning": {"category": "ml", "aliases": ["dl"]},
        # Testing
        "Pytest": {"category": "testing", "aliases": ["py.test"]},
        "Jest": {"category": "testing", "aliases": []},
        "Selenium": {"category": "testing", "aliases": []},
        "Cypress": {"category": "testing", "aliases": []},
        "JUnit": {"category": "testing", "aliases": []},
        # Concepts
        "REST API": {"category": "concept", "aliases": ["rest", "restful", "rest apis"]},
        "GraphQL": {"category": "concept", "aliases": []},
        "Agile": {"category": "methodology", "aliases": ["scrum", "kanban"]},
        "OOP": {"category": "concept", "aliases": ["object oriented", "object-oriented programming"]},
        "Data Structures": {"category": "concept", "aliases": []},
        "Algorithms": {"category": "concept", "aliases": []},
        "Design Patterns": {"category": "concept", "aliases": []},
        "Microservices": {"category": "concept", "aliases": []},
        # Soft Skills
        "Communication": {"category": "soft", "aliases": []},
        "Teamwork": {"category": "soft", "aliases": ["team work", "team player"]},
        "Problem Solving": {"category": "soft", "aliases": ["problem-solving"]},
        "Leadership": {"category": "soft", "aliases": []},
        "Time Management": {"category": "soft", "aliases": []},
    }

    _skill_lookup: Dict[str, str] = {}
    for skill_name, info in SKILL_TAXONOMY.items():
        _skill_lookup[skill_name.lower()] = skill_name
        for alias in info.get("aliases", []):
            _skill_lookup[alias.lower()] = skill_name

    EXPERIENCE_PATTERNS = {
        "internship": r"(?i)(intern|internship|стажир|стажировка)",
        "entry_level": r"(?i)(entry.?level|начинающ|junior|джуниор|jr\.?)",
        "junior": r"(?i)(junior|jr\.?|джуниор|младш)",
    }

    LANGUAGE_PATTERNS = {
        "English": r"(?i)(english|английск|англ\.?)",
        "Russian": r"(?i)(russian|русск|рус\.?)",
        "Kazakh": r"(?i)(kazakh|казахск|каз\.?|қазақ)",
        "German": r"(?i)(german|немецк|нем\.?|deutsch)",
        "French": r"(?i)(french|французск|франц\.?)",
        "Chinese": r"(?i)(chinese|mandarin|китайск|кит\.?)",
        "Spanish": r"(?i)(spanish|испанск|исп\.?)",
    }

    def extract_all(self, text: str) -> dict:
        """Extract all structured information from CV text."""
        confidence_notes = []

        skills = self.extract_skills(text)
        languages = self.extract_languages(text)
        experience_level = self.detect_experience_level(text)
        full_name = self.extract_name(text)
        education = self.extract_education(text)
        projects = self.extract_projects(text)
        experience = self.extract_experience(text)
        preferred_roles = self.infer_roles(skills, text)
        locations = self.extract_locations(text)

        if not skills:
            confidence_notes.append("No technical skills were confidently identified.")
        if not full_name:
            confidence_notes.append("Could not reliably extract the candidate's name.")
        if experience_level == "Entry Level":
            confidence_notes.append(
                "Experience level defaulted to 'Entry Level' — no explicit level found in CV."
            )

        summary = self._build_summary(full_name, education, skills, experience_level)

        return {
            "full_name": full_name,
            "education": education,
            "experience_level": experience_level,
            "skills": skills,
            "languages": languages,
            "preferred_roles": preferred_roles,
            "preferred_locations": locations,
            "projects": projects,
            "experience": experience,
            "summary": summary,
            "confidence_notes": confidence_notes,
        }

    def extract_skills(self, text: str) -> List[str]:
        """Extract technical and soft skills from text using taxonomy matching."""
        found_skills: Set[str] = set()
        text_lower = text.lower()

        for lookup_key, canonical_name in self._skill_lookup.items():
            if len(lookup_key) <= 2:
                pattern = r"(?<![\w])" + re.escape(lookup_key) + r"(?![\w])"
            else:
                pattern = r"(?i)\b" + re.escape(lookup_key) + r"\b"

            if re.search(pattern, text_lower):
                found_skills.add(canonical_name)

        return sorted(found_skills)

    def extract_languages(self, text: str) -> List[str]:
        """Extract spoken languages from text."""
        found = []
        for lang, pattern in self.LANGUAGE_PATTERNS.items():
            if re.search(pattern, text):
                found.append(lang)
        return found

    def detect_experience_level(self, text: str) -> str:
        """Detect experience level from text."""
        for level, pattern in self.EXPERIENCE_PATTERNS.items():
            if re.search(pattern, text):
                if level == "internship":
                    return "Internship"
                if level in ("entry_level", "junior"):
                    return "Entry Level"
        return "Entry Level"

    def extract_name(self, text: str) -> str:
        """Attempt to extract the candidate's name from the first few lines."""
        lines = text.strip().split("\n")[:5]
        for line in lines:
            line = line.strip()
            if len(line.split()) in (2, 3) and not re.search(
                r"(?i)(resume|cv|curriculum|experience|education|skills)", line
            ):
                words = line.split()
                if all(w[0].isupper() or not w[0].isascii() for w in words if w):
                    return line
        return ""

    def extract_education(self, text: str) -> str:
        """Extract education information."""
        patterns = [
            r"(?i)(bachelor|master|phd|бакалавр|магистр|студент|university|университет)[^\n]*",
            r"(?i)(computer science|software engineering|информатик|программирован)[^\n]*",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
        return ""

    def extract_projects(self, text: str) -> List[str]:
        """Extract project descriptions."""
        projects = []
        lines = text.split("\n")
        in_project_section = False

        for line in lines:
            if re.match(r"(?i)(projects?|проекты)", line.strip()):
                in_project_section = True
                continue
            if in_project_section:
                if re.match(
                    r"(?i)(education|experience|skills|языки|навыки|опыт|образов)", line.strip()
                ):
                    break
                if line.strip() and len(line.strip()) > 10:
                    projects.append(line.strip())

        return projects[:10]

    def extract_experience(self, text: str) -> List[str]:
        """Extract work experience entries."""
        experiences = []
        lines = text.split("\n")
        in_exp_section = False

        for line in lines:
            if re.match(r"(?i)(experience|work\s*experience|опыт\s*работы)", line.strip()):
                in_exp_section = True
                continue
            if in_exp_section:
                if re.match(
                    r"(?i)(education|projects|skills|языки|навыки|проекты|образов)", line.strip()
                ):
                    break
                if line.strip() and len(line.strip()) > 10:
                    experiences.append(line.strip())

        return experiences[:10]

    def extract_locations(self, text: str) -> List[str]:
        """Extract location preferences."""
        locations = []
        location_patterns = {
            "Kazakhstan": r"(?i)(kazakhstan|казахстан|almaty|алматы|astana|астана|нур-султан)",
            "Remote": r"(?i)(remote|удаленн|дистанционн)",
            "USA": r"(?i)(usa|united states|сша|америк)",
            "Europe": r"(?i)(europe|европ|germany|uk|united kingdom)",
            "Russia": r"(?i)(russia|россия|москва|moscow|санкт-петербург)",
        }
        for loc, pattern in location_patterns.items():
            if re.search(pattern, text):
                locations.append(loc)
        return locations if locations else ["Remote"]

    def infer_roles(self, skills: List[str], text: str) -> List[str]:
        """Infer suitable roles based on extracted skills."""
        roles = []
        skill_set = {s.lower() for s in skills}

        if "python" in skill_set:
            roles.append("Python Developer")
        if skill_set & {"react", "vue", "angular", "javascript", "typescript"}:
            roles.append("Frontend Developer")
        if skill_set & {"fastapi", "django", "flask", "node.js", "express"}:
            roles.append("Backend Developer")
        if skill_set & {"react", "vue", "angular"} and skill_set & {"python", "node.js", "java"}:
            roles.append("Full-Stack Developer")
        if skill_set & {"machine learning", "tensorflow", "pytorch", "scikit-learn", "nlp"}:
            roles.append("ML Engineer")
        if skill_set & {"pandas", "numpy", "sql", "r"}:
            roles.append("Data Analyst")
        if skill_set & {"docker", "kubernetes", "aws", "terraform", "ci/cd"}:
            roles.append("DevOps Engineer")

        if not roles:
            roles.append("Software Developer")

        return roles

    def _build_summary(self, name: str, education: str, skills: List[str], level: str) -> str:
        """Build a brief summary from extracted data."""
        parts = []
        if name:
            parts.append(name)
        if education:
            parts.append(education)
        if level:
            parts.append(f"Level: {level}")
        if skills:
            parts.append(f"Key skills: {', '.join(skills[:8])}")
        return ". ".join(parts)
