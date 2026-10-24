# Moosa AI Integration

Model: sentence-transformers/all-MiniLM-L6-v2, embedding dimension **384**. Ramaz must use PostgreSQL pgvector `VECTOR(384)` and cosine search `<=>`.

Install: `pip install -r backend/requirements-ai.txt`

Backend API usage:

```python
from app.services.ai import extract_resume_text, chunk_resume, embed_texts, embed_query, score_resume, answer_question
cv_text = extract_resume_text(upload_bytes, filename)
chunks = chunk_resume(cv_text)
chunk_embeddings = embed_texts(chunks)
result = score_resume(jd_text, cv_text, required_skills)
qvec = embed_query(question)
# Ramaz: perform job_id-scoped, permission-checked pgvector similarity retrieval.
answer = answer_question(question, retrieved_chunks)
```

Score output: `match_score`, `semantic_similarity`, `skills_coverage`, `matched_skills`, `missing_skills`, `evidence`, `scoring_method`. Formula with required skills: 65% semantic / 35% explicit coverage; without: 100% semantic. This is not a hiring probability or automatic rejection signal.

RAG: pass retrieved rows containing `resume_id` and `text`, optionally `candidate_name`. Supply `OPENAI_API_KEY` for grounded generated responses, or default to source excerpts. Model download needed on first embedding call. Never commit private CVs or keys.
