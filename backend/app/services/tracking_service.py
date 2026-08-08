from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.models import Outreach

async def funnel_summary(db: AsyncSession) -> dict:
    total = (await db.execute(select(func.count()).select_from(Outreach))).scalar() or 0
    by_status = (await db.execute(select(Outreach.status, func.count()).group_by(Outreach.status))).all()
    return {"total_outreach": total, "by_status": {s: c for s, c in by_status}, "reply_rate": 0.0}