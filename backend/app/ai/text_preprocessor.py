"""
Text preprocessing utilities for cleaning and structuring raw CV/resume text.
Handles Unicode normalization, whitespace cleanup, PDF artifact removal,
and section extraction for both English and Russian CVs.
"""

import re
import unicodedata
from typing import Dict, List, Optional


class TextPreprocessor:
    """Cleans raw text extracted from CVs and identifies structural sections."""

    # Section header patterns for English and Russian CVs
    SECTION_PATTERNS: Dict[str, List[str]] = {
        "education": [
            r"(?i)(?:^|\n)\s*(?:education|academic\s+background|qualifications|degrees?)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:образование|обучение|учебная\s+подготовка|квалификация)\s*[:\-]?\s*\n",
        ],
        "experience": [
            r"(?i)(?:^|\n)\s*(?:(?:work|professional|job)\s+experience|employment(?:\s+history)?|career\s+history)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:опыт\s+работы|профессиональный\s+опыт|трудовая\s+деятельность|стаж)\s*[:\-]?\s*\n",
        ],
        "skills": [
            r"(?i)(?:^|\n)\s*(?:(?:technical\s+)?skills|competenc(?:ies|es)|expertise|technologies|tech\s+stack)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:навыки|умения|компетенции|технологии|технический\s+стек)\s*[:\-]?\s*\n",
        ],
        "projects": [
            r"(?i)(?:^|\n)\s*(?:projects|personal\s+projects|portfolio|academic\s+projects)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:проекты|личные\s+проекты|портфолио|учебные\s+проекты)\s*[:\-]?\s*\n",
        ],
        "languages": [
            r"(?i)(?:^|\n)\s*(?:languages|language\s+skills|linguistic\s+skills)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:языки|языковые\s+навыки|владение\s+языками)\s*[:\-]?\s*\n",
        ],
        "certifications": [
            r"(?i)(?:^|\n)\s*(?:certifications?|certificates?|licens(?:es|ing)|accreditations?)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:сертификаты?|лицензии?|аккредитации?)\s*[:\-]?\s*\n",
        ],
        "summary": [
            r"(?i)(?:^|\n)\s*(?:summary|(?:professional\s+)?profile|objective|about(?:\s+me)?|overview)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:резюме|профиль|цель|обо\s+мне|обзор)\s*[:\-]?\s*\n",
        ],
        "interests": [
            r"(?i)(?:^|\n)\s*(?:interests|hobbies|activities|extracurricular)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:интересы|хобби|увлечения|внеучебная\s+деятельность)\s*[:\-]?\s*\n",
        ],
        "awards": [
            r"(?i)(?:^|\n)\s*(?:awards?|honors?|achievements?|accomplishments?)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:награды?|достижения?|почётные?\s+грамоты?)\s*[:\-]?\s*\n",
        ],
        "references": [
            r"(?i)(?:^|\n)\s*(?:references?|referees?|recommendations?)\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:рекомендации|рекомендатели|отзывы)\s*[:\-]?\s*\n",
        ],
        "contact": [
            r"(?i)(?:^|\n)\s*(?:contact(?:\s+information)?|personal\s+(?:information|details))\s*[:\-]?\s*\n",
            r"(?i)(?:^|\n)\s*(?:контакт(?:ная\s+информация|ы)?|личн(?:ая\s+информация|ые\s+данные))\s*[:\-]?\s*\n",
        ],
    }

    # PDF artifacts commonly left after extraction
    _PDF_ARTIFACT_PATTERNS = [
        r"\x0c",                              # Form feed characters
        r"[\x00-\x08\x0b\x0e-\x1f\x7f]",     # Control characters (except \t \n \r)
        r"\ufffd",                             # Unicode replacement character
        r"\.{5,}",                             # Long dot leaders (table of contents)
        r"\-{5,}",                             # Long dash separators
        r"_{5,}",                              # Long underscores
        r"={5,}",                              # Long equals signs
        r"Page\s+\d+\s*(?:of\s+\d+)?",        # "Page X of Y"
        r"Страница\s+\d+\s*(?:из\s+\d+)?",    # Russian page numbers
    ]

    def clean(self, text: str) -> str:
        """
        Clean and normalize raw text extracted from a document.

        Steps:
          1. Unicode normalization (NFC form).
          2. Remove PDF extraction artifacts.
          3. Normalize line endings and whitespace.
          4. Remove blank-line runs.
          5. Strip leading/trailing whitespace from each line.

        Args:
            text: Raw extracted text.

        Returns:
            Cleaned text ready for further processing.
        """
        if not text:
            return ""

        # 1. Unicode normalization
        text = unicodedata.normalize("NFC", text)

        # 2. Remove PDF artifacts
        for pattern in self._PDF_ARTIFACT_PATTERNS:
            text = re.sub(pattern, " ", text, flags=re.IGNORECASE)

        # 3. Normalize line endings to \n
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # 4. Replace tabs with a single space
        text = text.replace("\t", " ")

        # 5. Collapse multiple spaces on each line into one
        text = re.sub(r"[^\S\n]+", " ", text)

        # 6. Clean up each line: strip whitespace
        lines = [line.strip() for line in text.split("\n")]

        # 7. Collapse 3+ consecutive blank lines into 2
        cleaned_lines: List[str] = []
        blank_count = 0
        for line in lines:
            if line == "":
                blank_count += 1
                if blank_count <= 2:
                    cleaned_lines.append(line)
            else:
                blank_count = 0
                cleaned_lines.append(line)

        # 8. Join and strip
        result = "\n".join(cleaned_lines).strip()

        return result

    def extract_sections(self, text: str) -> Dict[str, str]:
        """
        Identify and extract common CV sections from cleaned text.

        Uses regex patterns in both English and Russian to locate section headers,
        then extracts content between consecutive headers.

        Args:
            text: Cleaned CV text.

        Returns:
            Dictionary mapping section names to their content.
            Includes a special '_full_text' key with the complete input.
        """
        if not text:
            return {"_full_text": ""}

        # Find all section header matches with their positions
        section_matches: List[tuple] = []  # (position, section_name, match_end)

        for section_name, patterns in self.SECTION_PATTERNS.items():
            for pattern in patterns:
                for match in re.finditer(pattern, text):
                    section_matches.append(
                        (match.start(), section_name, match.end())
                    )

        # Sort by position in text
        section_matches.sort(key=lambda x: x[0])

        sections: Dict[str, str] = {"_full_text": text}

        if not section_matches:
            return sections

        # Extract content between section headers
        for i, (start_pos, section_name, content_start) in enumerate(section_matches):
            # Content runs from end of header match to start of next section (or EOF)
            if i + 1 < len(section_matches):
                content_end = section_matches[i + 1][0]
            else:
                content_end = len(text)

            content = text[content_start:content_end].strip()

            # If the same section appears multiple times, merge content
            if section_name in sections:
                sections[section_name] += "\n\n" + content
            else:
                sections[section_name] = content

        # Extract header / top section (content before the first identified section)
        first_section_start = section_matches[0][0]
        header_content = text[:first_section_start].strip()
        if header_content:
            sections["header"] = header_content

        return sections
