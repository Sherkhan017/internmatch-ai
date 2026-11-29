"""CV improvement recommendation engine (rule-based with optional LLM hook)."""

import re
from typing import Dict, List, Optional


class RecommendationEngine:
    """Generates CV improvement suggestions without inventing candidate experience."""

    WEAK_PATTERNS = [
        {
            "pattern": r"(?i)worked with ([^.\n]+)",
            "issue": "Vague phrase — 'worked with' does not show what you built or achieved",
            "template": "Developed or implemented {0} to [describe specific functionality]",
        },
        {
            "pattern": r"(?i)responsible for ([^.\n]+)",
            "issue": "Passive phrasing — 'responsible for' hides your concrete actions",
            "template": "Designed, built, or maintained {0} using [technologies used]",
        },
        {
            "pattern": r"(?i)helped (?:with |to )?([^.\n]+)",
            "issue": "Understates contribution — 'helped' diminishes your role",
            "template": "Contributed to {0} by implementing [specific feature or fix]",
        },
        {
            "pattern": r"(?i)did ([^.\n]+)",
            "issue": "Weak action verb — 'did' is too generic",
            "template": "Built / Completed / Automated {0}",
        },
    ]

    def analyze_cv(
        self,
        raw_text: str,
        parsed_data: dict,
        target_job_skills: Optional[List[str]] = None,
    ) -> Dict:
        """Analyze a CV and return structured improvement suggestions."""
        suggestions = []
        suggestions.extend(self._check_structure(raw_text, parsed_data))
        suggestions.extend(self._check_descriptions(raw_text))

        if target_job_skills:
            suggestions.extend(self._check_keywords(parsed_data, target_job_skills))

        tips = self._general_tips(parsed_data)
        structure_score = self._structure_score(raw_text, parsed_data)

        return {
            "suggestions": suggestions,
            "tips": tips,
            "structure_score": structure_score,
        }

    def _check_structure(self, text: str, parsed: dict) -> List[Dict]:
        """Check whether essential CV sections are present."""
        issues = []
        text_lower = text.lower()

        if not parsed.get("full_name"):
            issues.append({
                "type": "structure",
                "severity": "high",
                "original": "",
                "issue": "Full name was not clearly detected at the top of the CV.",
                "suggestion": "Place your full name prominently on the first line of your CV.",
            })

        if not parsed.get("education"):
            issues.append({
                "type": "structure",
                "severity": "high",
                "original": "",
                "issue": "Education section is missing or not clearly labeled.",
                "suggestion": "Add an Education section with your university, degree, and graduation year.",
            })

        if len(parsed.get("skills", [])) < 3:
            issues.append({
                "type": "structure",
                "severity": "high",
                "original": "",
                "issue": "Very few technical skills were detected.",
                "suggestion": "Add a dedicated Skills section listing languages, frameworks, and tools.",
            })

        if not re.search(r"(?i)(github|linkedin|portfolio|gitlab)", text_lower):
            issues.append({
                "type": "structure",
                "severity": "medium",
                "original": "",
                "issue": "No links to GitHub, LinkedIn, or portfolio found.",
                "suggestion": "Include clickable links to your GitHub and LinkedIn profiles.",
            })

        return issues

    def _check_descriptions(self, text: str) -> List[Dict]:
        """Detect weak bullet-point phrasing and suggest stronger action verbs."""
        issues = []
        for pattern_info in self.WEAK_PATTERNS:
            for match in re.finditer(pattern_info["pattern"], text):
                captured = match.group(1).strip() if match.groups() else ""
                suggestion = pattern_info["template"].replace("{0}", captured)
                issues.append({
                    "type": "description",
                    "severity": "medium",
                    "original": match.group(0).strip(),
                    "issue": pattern_info["issue"],
                    "suggestion": suggestion,
                })
        return issues[:6]

    def _check_keywords(self, parsed: dict, target_job_skills: List[str]) -> List[Dict]:
        """Compare CV skills with target job skills."""
        issues = []
        cv_skills = {s.lower() for s in parsed.get("skills", [])}
        missing = sorted({s for s in target_job_skills if s.lower() not in cv_skills})

        if missing:
            issues.append({
                "type": "keywords",
                "severity": "high",
                "original": "",
                "issue": f"Target vacancy mentions skills not found in your CV: {', '.join(missing)}",
                "suggestion": "If you have used any of these in coursework or projects, add them explicitly (never invent skills you don't have).",
            })
        return issues

    def _general_tips(self, parsed: dict) -> List[str]:
        """Return general actionable CV tips."""
        tips = []
        if len(parsed.get("projects", [])) < 2:
            tips.append("Include 2–3 personal or university projects with technologies used.")
        tips.extend([
            "Start bullet points with strong action verbs: Built, Developed, Implemented, Designed.",
            "Keep your CV concise (1 page is ideal for internships and junior roles).",
            "Tailor your summary and skills order to match each target vacancy.",
        ])
        return tips

    def _structure_score(self, text: str, parsed: dict) -> int:
        """Compute a 0–100 completeness score."""
        score = 0
        if parsed.get("full_name"):
            score += 20
        if parsed.get("education"):
            score += 20
        if len(parsed.get("skills", [])) >= 3:
            score += 20
        if parsed.get("projects"):
            score += 20
        if parsed.get("languages") or parsed.get("experience"):
            score += 20
        return score
