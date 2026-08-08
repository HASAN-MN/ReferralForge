from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Job, Candidate
from app.db.vectors import vector_store
from app.integrations import job_apis

async def sync_jobs(db: AsyncSession) -> dict:
    # Get the candidate's target roles and skills to use as search queries
    candidate = (await db.execute(select(Candidate).limit(1))).scalar_one_or_none()
    search_queries = []
    if candidate:
        search_queries = (candidate.target_roles or []) + (candidate.skills or [])
        # Limit to top 5 most relevant queries to avoid API overload
        search_queries = list(set(search_queries))[:5] 

    raw_jobs = await job_apis.fetch_all(search_queries)
    added, skipped = 0, 0
    for rj in raw_jobs:
        stmt = select(Job).where(Job.source == rj["source"], Job.external_id == rj["external_id"])
        existing = (await db.execute(stmt)).scalar_one_or_none()
        if existing:
            skipped += 1
            continue
        job = Job(**rj)
        db.add(job)
        await db.flush()
        embed_text = f"{job.title} at {job.company}. {job.location}. {' '.join(job.tech_tags or [])}. {job.description[:2000]}"
        vector_store.upsert(id=job.id, kind="job", text=embed_text)
        job.embedding_ref = job.id
        added += 1
    await db.commit()
    return {"added": added, "skipped_duplicates": skipped, "sources": ["arbeitnow", "remotive",  "adzuna", "remoteok"]}