# Database Schema Documentation

InternMatch AI uses a normalized relational schema with 12 tables:

| Table | Purpose | Key Relationships |
|-------|---------|-------------------|
| `users` | Account credentials & preferences | 1:1 `candidate_profiles`, 1:N `resumes`, `applications`, `saved_jobs` |
| `candidate_profiles` | Extracted/edited student profile | N:1 `users`, 1:N `candidate_skills` |
| `skills` | Canonical skill taxonomy & aliases | Referenced by `candidate_skills` and `job_skills` |
| `candidate_skills` | Join table linking profiles to skills | N:1 `candidate_profiles`, N:1 `skills` |
| `resumes` | Uploaded CV metadata, text, parsed JSON, embedding | N:1 `users`, 1:N `job_matches` |
| `jobs` | Vacancy listings & embeddings | 1:N `job_skills`, `job_matches`, `applications`, `saved_jobs` |
| `job_skills` | Required vs. preferred skills per job | N:1 `jobs`, N:1 `skills` |
| `job_matches` | Multi-dimensional match scores & explanations | N:1 `resumes`, N:1 `jobs`, N:1 `users` |
| `saved_jobs` | Bookmarked vacancies per user | N:1 `users`, N:1 `jobs` |
| `applications` | Application status tracker (`saved` → `offer`) | N:1 `users`, N:1 `jobs` |
| `learning_roadmaps` | Personalized study plans | N:1 `users`, N:1 `job_matches`, 1:N `learning_tasks` |
| `learning_tasks` | Weekly actionable tasks with completion state | N:1 `learning_roadmaps` |

## Migrations

Alembic is configured in `backend/alembic.ini` and `backend/migrations/`. During local SQLite development, `Base.metadata.create_all(bind=engine)` also initializes tables automatically on startup.
