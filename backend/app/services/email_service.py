from __future__ import annotations
import asyncio
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.models import Outreach, Contact, Event
from app.integrations.gmail import send_email
from app.core.ratelimit import email_bucket
from app.config import settings

async def send_outreach(db: AsyncSession, outreach_id: str) -> Outreach:
    o = (await db.execute(select(Outreach).where(Outreach.id == outreach_id))).scalar_one()
    if o.status == "sent": return o
    if o.status != "approved": raise ValueError("Outreach must be approved before sending")
    
    contact = (await db.execute(select(Contact).where(Contact.id == o.contact_id))).scalar_one()
    if not contact.email: raise ValueError("Contact has no email")
    
    today = datetime.utcnow().date()
    sent_today = (await db.execute(select(func.count()).select_from(Outreach).where(Outreach.status == "sent", func.date(Outreach.sent_at) == today))).scalar() or 0
    if sent_today >= settings.MAX_DAILY_EMAIL_SENDS: raise RuntimeError("Daily email cap reached")
    if not email_bucket.consume(): raise RuntimeError("Rate limit: slow down")
    
    thread_ref = await asyncio.to_thread(send_email, contact.email, o.subject or "", o.body)
    o.status, o.sent_at, o.thread_ref = "sent", datetime.utcnow(), thread_ref
    db.add(Event(outreach_id=o.id, type="sent", payload={"thread_ref": thread_ref}))
    await db.commit()
    await db.refresh(o)
    return o