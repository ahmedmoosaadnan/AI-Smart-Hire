# SmartHire AI — shared API contract (v0.1 proposal)

**Status:** Proposed. Ramaz, Hamza and Moosa must approve these shapes before production implementation. API prefix `/api`.

## Jobs
`POST /api/jobs` JSON request: `{ "title": "Python Developer", "description": "Must know Python, FastAPI and SQL", "required_skills": ["Python", "FastAPI", "SQL"] }`

Response (201): `{ "id": 1, "title": "Python Developer", "description": "Must know Python, FastAPI and SQL", "required_skills": ["Python", "FastAPI", "SQL"] }`

`GET /api/jobs` → array of job objects.

## Resumes
`POST /api/jobs/{job_id}/resumes` multipart/form-data: `files` (one or more PDF/DOCX attachments). Backend calls Moosa's parsing/embedding/matching module. Response (202 preferred for async processing): `{ "job_id": 1, "uploads": [{ "resume_id": 10, "status": "queued" }] }`. For synchronous MVP, 201 and `processed` status is permitted if all three agree.

## Ranking
`GET /api/jobs/{job_id}/rankings` → `{ "job_id": 1, "candidates": [{ "resume_id": 10, "candidate_name": "Demo Candidate", "match_score": 82.5, "matched_skills": ["Python", "FastAPI"], "missing_skills": ["SQL"], "evidence": [{ "text": "Built APIs with FastAPI", "source": "resume" }], "processing_status": "completed" }] }`.

Scores are decision-support indicators, not hiring or automatic rejection decisions. Define transparent score weights and handle missing evidence explicitly.

## RAG chat
`POST /api/chat` request `{ "job_id": 1, "question": "Who has FastAPI experience?" }` → response `{ "answer": "...", "sources": [{ "resume_id": 10, "snippet": "Built APIs with FastAPI" }] }`.

## Health
`GET /api/health` → `{ "status": "ok" }`.

## Integration rules
- Ramaz implements HTTP routes, validation, DB models, upload storage and error handling.
- Hamza uses this contract via `frontend/src/services/api.ts`; mock sample responses until backend is ready.
- Moosa implements reusable Python functions under `backend/app/services/ai/`, without starting another server.
- Coordinate embedding model and vector dimension *before* database migrations.
- No real resume data in git. Never commit tokens, API keys or `.env` files.
