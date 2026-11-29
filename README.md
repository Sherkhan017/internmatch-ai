# InternMatch AI — AI Career Assistant for Students

InternMatch AI is a full-stack, AI-powered career assistant designed for Computer Science and Software Engineering students preparing for internships and junior developer roles (focused on Kazakhstan and international remote opportunities).

## Problem Statement

Students applying for their first IT internships often struggle to understand:
- Which vacancies realistically match their current skill set.
- Why they are a good or weak fit for a specific role.
- Which missing skills they should prioritize learning next.
- How to improve their CV and prepare for technical interviews.

InternMatch AI solves this by combining deterministic NLP skill extraction, multilingual semantic embeddings (`intfloat/multilingual-e5-small`), and an explainable multi-dimensional scoring engine.

---

## Main Features

1. **User Authentication & Data Isolation**: JWT-based registration/login, bcrypt password hashing, and strict user-level data ownership.
2. **CV Upload & Analysis**: Supports PDF (`PyMuPDF`) and DOCX (`python-docx`), extracts skills, education, languages, and projects, and flags low-confidence inferences transparently.
3. **Job Database**: Searchable, filterable, paginated vacancy catalog with 25 labeled demo vacancies across Kazakhstan (Almaty/Astana) and international remote roles, plus CSV import.
4. **Explainable AI Job Matching Engine**:
   - **Skills Compatibility (40%)**: Exact + transferable skill matching (weighted toward required skills).
   - **Semantic Similarity (30%)**: Cosine similarity using `intfloat/multilingual-e5-small` with proper `"query: "` and `"passage: "` E5 prefixes.
   - **Experience Level (15%)**: Compatibility matrix across Internship, Entry Level, and Junior.
   - **Location & Work Mode (10%)**: Remote/hybrid/on-site preference matching.
   - **Language Compatibility (5%)**: Required spoken language overlap.
5. **Skill Gap Analysis & Learning Roadmap**: Identifies missing required/preferred skills, transferable skills, and generates a week-by-week interactive study plan.
6. **CV Improvement & Interview Preparation**: Detects vague CV phrasing (without inventing fake metrics) and generates role-specific technical questions, HR prompts, and coding exercises.
7. **Application Tracker & Real-Time Dashboard**: Track applications (`Saved → Applied → Interview → Offer → Rejected`) with live database-backed charts.
8. **Bilingual UI (EN / RU)**: Instant English/Russian switching with an extensible i18n context ready for Kazakh.

---

## Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, React Router, Axios, Recharts, Lucide Icons, Vitest + React Testing Library
- **Backend**: Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, Pytest
- **Database**: SQLite (zero-config local dev) / PostgreSQL (production via Docker Compose)
- **AI / NLP**: `sentence-transformers` (`intfloat/multilingual-e5-small`), Scikit-learn, NumPy, Pandas
- **Document Parsing**: `PyMuPDF` (PDF), `python-docx` (DOCX)

---

## Architecture Diagram

```mermaid
flowchart LR
    UI["React + TypeScript SPA"] -->|REST + JWT| API["FastAPI REST Layer"]
    API --> Services["Business Services"]
    Services --> AI["AI Engine (Parser, SkillExtractor, E5 Embeddings, MatchScorer)"]
    Services --> DB["SQLAlchemy ORM (SQLite / PostgreSQL)"]
```

See [docs/architecture.md](docs/architecture.md) and [docs/database.md](docs/database.md) for detailed diagrams and schema documentation.

---

## How to Run Locally

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp ../.env.example .env
python seed_data.py
uvicorn app.main:app --reload --port 8000
```

Interactive Swagger API documentation is available at `http://localhost:8000/docs`.

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

### 3. Running with Docker Compose

```bash
cp .env.example .env
docker-compose up --build
```

---

## Running Tests

**Backend (Pytest):**
```bash
cd backend
pytest -v
```

**Frontend (Vitest):**
```bash
cd frontend
npm test
```

---

## Security & Data Privacy

- Passwords are hashed with `bcrypt` via `passlib`.
- Uploaded CVs are stored with UUID filenames in a private `uploads/` directory and are never exposed via public URLs.
- Every protected endpoint verifies resource ownership (`user_id == current_user.id`).
- Deleting a resume deletes both the database record and the physical file on disk.

---

## Known Limitations & Future Improvements

- **Known Limitations**:
  - Demo vacancies are sample data for portfolio demonstration; live job board integrations require authorized APIs.
  - Skill extraction uses a curated taxonomy; very niche or newly coined tools may require adding aliases.
- **Future Improvements**:
  - Add Kazakh (`kk`) translations to `I18nContext`.
  - Enable `pgvector` in PostgreSQL for large-scale vector indexing (>10,000 jobs).
  - Add optional LLM-powered bullet point rewriting when `LLM_API_KEY` is configured.
