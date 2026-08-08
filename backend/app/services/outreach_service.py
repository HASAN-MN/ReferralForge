from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Match, Contact, Outreach, Job, Candidate
from app.agent.graph import build_outreach_graph

async def generate_draft(db: AsyncSession, match_id: str, contact_id: str) -> Outreach:
    match = (await db.execute(select(Match).where(Match.id == match_id))).scalar_one()
    contact = (await db.execute(select(Contact).where(Contact.id == contact_id))).scalar_one()
    job = (await db.execute(select(Job).where(Job.id == match.job_id))).scalar_one()
    candidate = (await db.execute(select(Candidate).where(Candidate.id == match.candidate_id))).scalar_one()
    
    graph = build_outreach_graph()
    initial_state = {
        "candidate": {"name": candidate.name, "headline": candidate.headline, "skills": candidate.skills, "summary": candidate.summary},
        "job": {"title": job.title, "company": job.company, "description": job.description[:3000], "location": job.location, "url": job.url},
        "contact": {"name": contact.name, "role": contact.role, "channel": contact.channel},
        "match_analysis": {"score": match.score, "strengths": match.strengths, "gaps": match.gaps, "evidence": match.evidence},
        "drafts": {},
        "critique": {"status": "pending", "errors": [], "retries": 0, "log": []},
    }
    final = await graph.ainvoke(initial_state)
    
    existing = (await db.execute(select(Outreach).where(Outreach.match_id == match_id, Outreach.contact_id == contact_id, Outreach.channel == contact.channel))).scalar_one_or_none()
    if existing:
        existing.subject = final["drafts"].get("email_subject")
        existing.body = final["drafts"].get("email_body") if contact.channel == "email" else final["drafts"].get("linkedin_note")
        existing.critique_log = final["critique"].get("log", [])
        existing.status = "draft"
        outreach = existing
    else:
        outreach = Outreach(match_id=match_id, contact_id=contact_id, channel=contact.channel, subject=final["drafts"].get("email_subject"), body=final["drafts"].get("email_body") if contact.channel == "email" else final["drafts"].get("linkedin_note"), critique_log=final["critique"].get("log", []))
        db.add(outreach)
    await db.commit()
    await db.refresh(outreach)
    return outreach

async def approve(db: AsyncSession, outreach_id: str, subject: str | None, body: str) -> Outreach:
    o = (await db.execute(select(Outreach).where(Outreach.id == outreach_id))).scalar_one()
    o.subject, o.body, o.status = subject or o.subject, body, "approved"
    await db.commit()
    await db.refresh(o)
    return o