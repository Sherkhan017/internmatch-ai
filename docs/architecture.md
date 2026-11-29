# Architecture Documentation

## Layered Design

InternMatch AI separates concerns into four clear layers:

1. **API Layer (`backend/app/api/`)**: HTTP routing, request/response validation via Pydantic schemas, JWT authentication dependencies, and HTTP status codes.
2. **Service Layer (`backend/app/services/`)**: Orchestrates business workflows (`ResumeService`, `MatchingService`, `InterviewService`) without coupling to HTTP transport.
3. **AI Engine (`backend/app/ai/`)**: Independent, testable modules:
   - `document_parser.py`: Extracts raw text from PDF (`PyMuPDF`) and DOCX (`python-docx`).
   - `text_preprocessor.py`: Unicode normalization, whitespace cleanup, and EN/RU section detection.
   - `skill_extractor.py`: Rule-based + regex skill taxonomy matching (~70+ skills with aliases), language detection, and confidence notes.
   - `embedding_service.py`: Lazy-loads `intfloat/multilingual-e5-small` and applies required `"query: "` (CV) and `"passage: "` (job description) prefixes, with a deterministic 384-dim fallback when offline.
   - `match_scorer.py`: Multi-dimensional weighted scorer (Skills 40%, Semantic 30%, Experience 15%, Location 10%, Language 5%).
   - `gap_analyzer.py`: Identifies missing required/preferred skills, transferable paths, and weekly learning tasks.
   - `recommendation_engine.py`: Detects weak CV phrasing and missing sections without fabricating metrics.
4. **Data Layer (`backend/app/models/`)**: SQLAlchemy 2 ORM models compatible with both SQLite (dev) and PostgreSQL (prod).
