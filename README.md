# AI Smart Hire

AI-powered Applicant Tracking System (ATS) for an internship team project.

## Team ownership
- **Ramaz — Backend & Database:** FastAPI routes, PostgreSQL/pgvector schema, persistence, authentication and validation.
- **Hamza — Frontend:** React + TypeScript UI, forms, ranking and chat interfaces, HTTP API integration.
- **Moosa — AI/ML & Integration:** CV text extraction, embeddings, explainable JD matching, pgvector retrieval and RAG pipeline.

## MVP workflow
1. HR creates a job description (JD).
2. HR uploads PDF/DOCX resumes.
3. Backend parses and stores candidate/resume data.
4. AI service generates embeddings and evidence-based match scores.
5. HR reviews candidate rankings and supporting CV evidence.
6. RAG assistant answers questions using retrieved resume excerpts, citing candidates.

**Important:** Scores are decision support only. Do not automatically reject or hire candidates. Use synthetic resumes for demos; never commit real applicant data, `.env` files, credentials or API keys.

## Stack
React + Vite + TypeScript | FastAPI (Python) | PostgreSQL + pgvector | Sentence Transformers | Docker Compose | optional LLM for RAG.

## Layout
- `frontend/` — Hamza
- `backend/app/api/`, `backend/app/models/` — Ramaz
- `backend/app/services/ai/` — Moosa
- `docs/` — shared team API contract and project notes
- `docker-compose.yml` — local services, added during integration

## Workflow
Start from `main`, create your own `feature/...` branch, push commits, and open a pull request. Agree on API endpoints and request/response formats before integrating. Keep `main` stable.
