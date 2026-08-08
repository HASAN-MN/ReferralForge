from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.deps import get_db
from app.db.models import Job
from app.services import job_service
from app.schemas.job import JobOut, SyncResponse

router = APIRouter()

@router.post("/sync", response_model=SyncResponse)
async def sync(db: AsyncSession = Depends(get_db)):
    result = await job_service.sync_jobs(db)
    return SyncResponse(**result)

@router.get("", response_model=list[JobOut])
async def list_jobs(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Job).order_by(Job.posted_at.desc()))).scalars().all()
    return [JobOut(
        id=j.id, source=j.source, external_id=j.external_id,
        title=j.title, company=j.company, location=j.location,
        url=j.url, tech_tags=j.tech_tags or [], english_required=j.english_required,
        posted_at=j.posted_at,
    ) for j in rows]