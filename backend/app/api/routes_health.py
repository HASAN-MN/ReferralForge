from fastapi import APIRouter
router = APIRouter()

@router.get("/health")
async def health():
    return {"status": "healthy", "service": "ReferralForge", "target_market": "DACH_EU"}

@router.get("/ready")
async def ready():
    return {"status": "ready", "agent": "LangGraph compiled"}