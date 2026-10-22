# Three-member team workflow

- Ramaz: `feature/ramaz-api` owns `backend/app/api/`, data models and migrations.
- Hamza: `feature/hamza-frontend` owns `frontend/`.
- Moosa: `feature/moosa-ai` owns `backend/app/services/ai/` and AI tests.

1. Clone repository and fetch all branches.
2. `git switch YOUR_FEATURE_BRANCH`.
3. Code only in owned modules; communicate interface changes in `docs/API_CONTRACT.md` via PR.
4. `git add . && git commit -m "type: describe change" && git push -u origin YOUR_FEATURE_BRANCH`.
5. Open PR to `main`; one teammate reviews, then merge after smoke tests.
6. Before new work: `git fetch origin`, `git switch main`, `git pull origin main`, switch feature branch, `git merge main` (resolve conflicts if any).
7. Integrate early: first React→FastAPI upload, then FastAPI→AI, then PostgreSQL/pgvector, then RAG.

For each daily update share branch, changes, pending endpoints/functions, blockers and PR link. Separate ChatGPT chats do not share context automatically: GitHub files, commits and PRs are the source of truth.
