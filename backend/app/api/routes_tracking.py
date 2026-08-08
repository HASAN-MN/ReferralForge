from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.deps import get_db
from app.services import tracking_service

router = APIRouter()

@router.get("/summary")
async def summary(db: AsyncSession = Depends(get_db)):
    return await tracking_service.funnel_summary(db)