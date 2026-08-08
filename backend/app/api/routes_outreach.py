from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.deps import get_db
from app.db.models import Outreach
from app.services import outreach_service, email_service
from app.schemas.outreach import DraftRequest, DraftOut, ApproveRequest
from app.integrations.gmail import get_auth_url, exchange_code
from fastapi.responses import RedirectResponse

router = APIRouter()

@router.post("/generate", response_model=DraftOut)
async def generate(req: DraftRequest, db: AsyncSession = Depends(get_db)):
    o = await outreach_service.generate_draft(db, req.match_id, req.contact_id)
    return DraftOut(id=o.id, channel=o.channel, subject=o.subject, body=o.body, status=o.status, critique_log=o.critique_log or [])

@router.post("/{outreach_id}/approve", response_model=DraftOut)
async def approve(outreach_id: str, req: ApproveRequest, db: AsyncSession = Depends(get_db)):
    o = await outreach_service.approve(db, outreach_id, req.subject, req.body)
    return DraftOut(id=o.id, channel=o.channel, subject=o.subject, body=o.body, status=o.status, critique_log=o.critique_log or [])

@router.post("/{outreach_id}/send", response_model=DraftOut)
async def send(outreach_id: str, db: AsyncSession = Depends(get_db)):
    try:
        o = await email_service.send_outreach(db, outreach_id)
    except Exception as e:
        raise HTTPException(400, str(e))
    return DraftOut(id=o.id, channel=o.channel, subject=o.subject, body=o.body, status=o.status, critique_log=o.critique_log or [])

@router.get("/gmail/auth")
async def gmail_auth():
    return {"auth_url": get_auth_url()}

@router.get("/gmail/callback")
async def gmail_callback(code: str):
    exchange_code(code)
    return RedirectResponse("http://localhost:5173/settings?gmail=connected")

@router.get("/queue", response_model=list[DraftOut])
async def queue(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Outreach).order_by(Outreach.created_at.desc()))).scalars().all()
    return [DraftOut(id=o.id, channel=o.channel, subject=o.subject, body=o.body, status=o.status, critique_log=o.critique_log or []) for o in rows]