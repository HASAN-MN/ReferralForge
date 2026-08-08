from __future__ import annotations
import re, json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Candidate, Job, Match
from app.db.vectors import vector_store
from app.integrations.llm import get_llm
from app.config import settings
from app.schemas.match import MatchOut

RUBRIC_PROMPT = """You are a senior AI/ML hiring manager. Score the candidate fit for this role.
CANDIDATE: {candidate_text}
ROLE: {job_text}
Return STRICT JSON: {{"score": <float 0-1>, "strengths": [<3 matching strengths>], "gaps": [<up to 2 gaps>], "evidence": "<one sentence why>"}}"""

async def run_matches(db: AsyncSession) -> dict:
    candidate = (await db.execute(select(Candidate).limit(1))).scalar_one()
    jobs = (await db.execute(select(Job))).scalars().all()
    cand_text = f"{candidate.headline}. {candidate.summary}. Skills: {', '.join(candidate.skills)}"
    cand_vec = vector_store.encode(cand_text)
    evaluated, above = 0, 0
    llm = get_llm(purpose="scoring")
    
    for job in jobs:
        job_text = f"{job.title} at {job.company}. {' '.join(job.tech_tags or [])}. {job.description[:1500]}"
        job_vec = vector_store.encode(job_text)
        sim = float(cand_vec @ job_vec)
        if sim < 0.35: continue
        
        try:
            resp = await llm.ainvoke(RUBRIC_PROMPT.format(candidate_text=cand_text, job_text=job_text))
            m = re.search(r"\{.*\}", resp.content.strip(), re.DOTALL)
            payload = json.loads(m.group(0)) if m else {}
            score, strengths, gaps, evidence = float(payload.get("score", sim)), payload.get("strengths", []), payload.get("gaps", []), payload.get("evidence", "")
        except Exception:
            score, strengths, gaps, evidence = sim, [], [], "LLM scoring failed; using embedding similarity."
            
        existing = (await db.execute(select(Match).where(Match.candidate_id == candidate.id, Match.job_id == job.id))).scalar_one_or_none()
        if existing:
            existing.score, existing.strengths, existing.gaps, existing.evidence = score, strengths, gaps, evidence
        else:
            db.add(Match(candidate_id=candidate.id, job_id=job.id, score=score, strengths=strengths, gaps=gaps, evidence=evidence))
        evaluated += 1
        if score >= settings.MIN_MATCH_SCORE: above += 1
        
    await db.commit()
    return {"evaluated": evaluated, "above_threshold": above}

async def list_matches(db: AsyncSession, min_score: float = 0.0) -> list[MatchOut]:
    stmt = select(Match).where(Match.score >= min_score).order_by(Match.score.desc())
    rows = (await db.execute(stmt)).scalars().all()
    out = []
    for m in rows:
        job = (await db.execute(select(Job).where(Job.id == m.job_id))).scalar_one()
        out.append(MatchOut(id=m.id, job_id=m.job_id, score=m.score, strengths=m.strengths, gaps=m.gaps, evidence=m.evidence, job_title=job.title, job_company=job.company, job_url=job.url))
    return out