"""Explainable JD to CV matching: recruiter aid, not automatic hiring."""
from __future__ import annotations
import re
from collections.abc import Sequence
from .embeddings import cosine_similarity, embed_texts
from .parser import clean_text

SKILL_ALIASES = {
    "javascript": ["javascript", "java script", "js"],
    "typescript": ["typescript", "type script", "ts"],
    "postgresql": ["postgresql", "postgres", "psql"],
    "machine learning": ["machine learning", "ml"],
    "artificial intelligence": ["artificial intelligence", "ai"],
    "fastapi": ["fastapi", "fast api"],
    "react": ["react", "reactjs", "react.js"],
    "node.js": ["node.js", "nodejs"],
    "c++": ["c++"],
    "c#": ["c#", "c sharp"],
    "aws": ["aws", "amazon web services"],
}

def _has_phrase(text: str, term: str) -> bool:
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(term.strip()) + r"(?![a-z0-9])", text, re.I))

def find_skills(cv_text: str, required_skills: Sequence[str]) -> tuple[list[str],list[str]]:
    matched, missing = [], []
    for skill in dict.fromkeys(s.strip() for s in required_skills if isinstance(s,str) and s.strip()):
        aliases = SKILL_ALIASES.get(skill.casefold(), [skill])
        (matched if any(_has_phrase(cv_text,a) for a in aliases) else missing).append(skill)
    return matched, missing

def _evidence(cv_text: str, matched_skills: Sequence[str], max_snippets: int=5) -> list[dict]:
    snippets = []
    lines = [x.strip() for x in re.split(r"[\n.!?]+", cv_text) if x.strip()]
    for skill in matched_skills:
        aliases = SKILL_ALIASES.get(skill.casefold(), [skill])
        line = next((p for p in lines if any(_has_phrase(p,a) for a in aliases)), None)
        if line and line not in [x["text"] for x in snippets]:
            snippets.append({"text":line[:350],"source":"resume","skill":skill})
        if len(snippets) >= max_snippets:
            break
    return snippets

def score_resume(jd_text: str, cv_text: str, required_skills: Sequence[str]=(),
                 jd_embedding: Sequence[float]|None=None, cv_embedding: Sequence[float]|None=None) -> dict:
    jd_text, cv_text = clean_text(jd_text), clean_text(cv_text)
    if not jd_text or not cv_text:
        raise ValueError("Both JD and CV must have text.")
    if jd_embedding is None or cv_embedding is None:
        vectors = embed_texts([jd_text,cv_text])
        jd_embedding,cv_embedding = vectors
    similarity = max(0.0,cosine_similarity(jd_embedding,cv_embedding))
    required = list(dict.fromkeys(s.strip() for s in required_skills if isinstance(s,str) and s.strip()))
    matched, missing = find_skills(cv_text, required)
    coverage = len(matched)/len(required) if required else None
    score = 0.65*similarity+0.35*coverage if required else similarity
    return {"match_score":round(max(0,min(1,score))*100,2),
            "semantic_similarity":round(similarity,4),
            "skills_coverage":round(coverage,4) if coverage is not None else None,
            "matched_skills":matched,"missing_skills":missing,
            "evidence":_evidence(cv_text,matched),
            "scoring_method":"65% semantic + 35% required skills" if required else "100% semantic"}
