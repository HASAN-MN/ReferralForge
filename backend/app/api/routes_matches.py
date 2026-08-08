from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.deps import get_db
from app.services import match_service
from app.schemas.match import MatchOut, RunMatchesResponse

router = APIRouter()

@router.post("/run", response_model=RunMatchesResponse)
async def run(db: AsyncSession = Depends(get_db)):
    result = await match_service.run_matches(db)
    return RunMatchesResponse(**result)

@router.get("", response_model=list[MatchOut])
async def list_matches(min_score: float = 0.0, db: AsyncSession = Depends(get_db)):
    return await match_service.list_matches(db, min_score=min_score)