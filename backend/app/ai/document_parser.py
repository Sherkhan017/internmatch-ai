"""
Document parsing module for extracting text from PDF and DOCX files.
Uses PyMuPDF (fitz) for PDFs and python-docx for Word documents.
Handles import errors gracefully with descriptive messages.
"""

import os
from pathlib import Path
from typing import Optional


class DocumentParser:
    """Parses PDF and DOCX documents to extract raw text content."""

    SUPPORTED_TYPES = {"pdf", "docx"}

    def parse(self, file_path: str, file_type: Optional[str] = None) -> str:
        """
        Extract text from a document file.

        Args:
            file_path: Absolute or relative path to the document.
            file_type: Explicit file type ('pdf' or 'docx').
                       If None, inferred from the file extension.

        Returns:
            Extracted raw text from the document.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file type is unsupported or cannot be determined.
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")

        if file_type is None:
            file_type = path.suffix.lstrip(".").lower()

        file_type = file_type.lower().strip(".")

        if file_type == "pdf":
            return self._parse_pdf(str(path))
        elif file_type == "docx":
            return self._parse_docx(str(path))
        else:
            raise ValueError(
                f"Unsupported file type: '{file_type}'. "
                f"Supported types: {', '.join(sorted(self.SUPPORTED_TYPES))}."
            )

    def _parse_pdf(self, file_path: str) -> str:
        """
        Extract text from a PDF file using PyMuPDF.

        Args:
            file_path: Path to the PDF file.

        Returns:
            Concatenated text from all pages.

        Raises:
            ImportError: If PyMuPDF is not installed.
            RuntimeError: If text extraction fails.
        """
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise ImportError(
                "PyMuPDF is required for PDF parsing but is not installed. "
                "Install it with: pip install PyMuPDF\n"
                "Note: The package name on PyPI is 'PyMuPDF', but it is imported as 'fitz'."
            )

        try:
            doc = fitz.open(file_path)
            pages_text = []

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                page_text = page.get_text("text")
                if page_text and page_text.strip():
                    pages_text.append(page_text)

            doc.close()

            if not pages_text:
                return ""

            return "\n\n".join(pages_text)

        except Exception as e:
            if "fitz" in str(type(e).__module__ or ""):
                raise RuntimeError(
                    f"Failed to extract text from PDF '{file_path}': {e}. "
                    "The file may be corrupted, password-protected, or contain only images."
                )
            raise

    def _parse_docx(self, file_path: str) -> str:
        """
        Extract text from a DOCX file using python-docx.

        Extracts text from both paragraphs and tables to ensure
        complete content capture.

        Args:
            file_path: Path to the DOCX file.

        Returns:
            Extracted text from all paragraphs and table cells.

        Raises:
            ImportError: If python-docx is not installed.
            RuntimeError: If text extraction fails.
        """
        try:
            import docx
        except ImportError:
            raise ImportError(
                "python-docx is required for DOCX parsing but is not installed. "
                "Install it with: pip install python-docx\n"
                "Note: The package name on PyPI is 'python-docx', but it is imported as 'docx'."
            )

        try:
            document = docx.Document(file_path)
            parts = []

            # Extract text from paragraphs
            for paragraph in document.paragraphs:
                text = paragraph.text.strip()
                if text:
                    parts.append(text)

            # Extract text from tables
            for table in document.tables:
                for row in table.rows:
                    row_cells = []
                    for cell in row.cells:
                        cell_text = cell.text.strip()
                        if cell_text:
                            row_cells.append(cell_text)
                    if row_cells:
                        parts.append(" | ".join(row_cells))

            return "\n".join(parts)

        except Exception as e:
            raise RuntimeError(
                f"Failed to extract text from DOCX '{file_path}': {e}. "
                "The file may be corrupted or in an unsupported format."
            )
