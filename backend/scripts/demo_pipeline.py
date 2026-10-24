"""Run a real-model ATS ranking + in-memory RAG retrieval demo.

Run from backend/:
    .\.venv\Scripts\python.exe -m scripts.demo_pipeline
Optional generated LLM answer (requires OPENAI_API_KEY, incurs API usage):
    .\.venv\Scripts\python.exe -m scripts.demo_pipeline --llm

All CVs are synthetic. This tests AI functions, NOT PostgreSQL/pgvector storage.
"""
import argparse
import os

from app.services.ai import (
    answer_question,
    chunk_resume,
    embed_query,
    embed_texts,
    extract_resume_text,
    score_resume,
)
from app.services.ai.embeddings import cosine_similarity

JD = (
    "Hiring Python Backend Developer to build REST APIs using FastAPI, "
    "PostgreSQL and Docker. Must have Python, FastAPI, PostgreSQL, and Docker skills."
)
SKILLS = ["Python", "FastAPI", "PostgreSQL", "Docker"]
QUESTION = "Which candidates have FastAPI and PostgreSQL experience?"

# These are fictitious candidates and fictitious CVs for local development only.
CVS = [
    {
        "resume_id": 1,
        "candidate_name": "Ayesha Demo",
        "text": "Python backend developer. Built REST APIs with FastAPI. "
                "Stored production data in PostgreSQL. Packaged applications using Docker.",
    },
    {
        "resume_id": 2,
        "candidate_name": "Bilal Demo",
        "text": "Frontend developer working with React, TypeScript and CSS. "
                "Built browser interfaces and design systems.",
    },
    {
        "resume_id": 3,
        "candidate_name": "Sara Demo",
        "text": "Python developer. Created Flask web APIs and SQL reports. "
                "Used Docker to package internal applications.",
    },
]


def run(use_llm: bool = False) -> None:
    print("SMART HIRE AI — Multi-CV demonstration")
    print(f"Job: {JD}")
    print("Generating JD and resume embeddings...")

    resumes = []
    for cv in CVS:
        cv_text = extract_resume_text(cv["text"].encode("utf-8"), f"demo-{cv['resume_id']}.txt")
        resumes.append({**cv, "text": cv_text})

    vectors = embed_texts([JD] + [cv["text"] for cv in resumes])
    jd_vector = vectors[0]
    ranking = []
    chunk_rows = []

    for cv, cv_vector in zip(resumes, vectors[1:]):
        result = score_resume(
            JD, cv["text"], SKILLS,
            jd_embedding=jd_vector, cv_embedding=cv_vector,
        )
        ranking.append({**cv, **result})

        chunks = chunk_resume(cv["text"], chunk_size=200, overlap=25)
        for text in chunks:
            chunk_rows.append({
                "resume_id": cv["resume_id"],
                "candidate_name": cv["candidate_name"],
                "text": text,
            })

    ranking.sort(key=lambda r: r["match_score"], reverse=True)
    print("\nCANDIDATE RANKINGS")
    for position, result in enumerate(ranking, start=1):
        print(
            f"{position}. {result['candidate_name']}: "
            f"{result['match_score']:.2f}% | "
            f"matched={result['matched_skills']} | "
            f"missing={result['missing_skills']}"
        )

    print("\nRAG RETRIEVAL")
    query_vector = embed_query(QUESTION)
    all_chunk_vectors = embed_texts([row["text"] for row in chunk_rows])
    ranked_chunks = sorted(
        (
            {**row, "similarity": cosine_similarity(query_vector, vector)}
            for row, vector in zip(chunk_rows, all_chunk_vectors)
        ),
        key=lambda row: row["similarity"],
        reverse=True,
    )
    evidence = ranked_chunks[:4]
    print(f"Question: {QUESTION}")
    for row in evidence:
        print(
            f"  [CV #{row['resume_id']}] "
            f"{row['candidate_name']} | similarity={row['similarity']:.3f} | "
            f"{row['text'][:140]}"
        )

    if not use_llm:
        # Demo retrieval is free by default; only --llm allows a paid LLM call.
        os.environ["OPENAI_API_KEY"] = ""
    elif not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("Set OPENAI_API_KEY before running --llm.")

    response = answer_question(QUESTION, evidence)
    print("\nGROUNDED RESPONSE")
    print(response["answer"])
    print(f"\nCited source chunks: {len(response['sources'])}")
    print("\nAI-only demonstration finished. Database persistence remains Ramaz's integration task.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--llm", action="store_true", help="Enable paid OpenAI-generated RAG answer")
    args = parser.parse_args()
    run(use_llm=args.llm)
