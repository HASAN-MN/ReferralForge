from __future__ import annotations
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Float, DateTime, JSON, ForeignKey, Boolean, Index
from sqlalchemy.orm import DeclarativeBase, relationship

class Base(DeclarativeBase): pass
def _uuid() -> str: return str(uuid.uuid4())

class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String, nullable=False)
    headline = Column(String)
    summary = Column(Text)
    skills = Column(JSON, default=list)
    target_roles = Column(JSON, default=list) # NEW: Extracted job titles/roles
    embedding_ref = Column(String)
    location = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

# ... (Keep Job, Match, Contact, Outreach, Event models exactly as they were) ...
class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=_uuid)
    source = Column(String, nullable=False)
    external_id = Column(String, nullable=False)
    title = Column(String, nullable=False)
    company = Column(String)
    location = Column(String)
    url = Column(String)
    description = Column(Text)
    tech_tags = Column(JSON, default=list)
    english_required = Column(Boolean, default=True)
    posted_at = Column(DateTime)
    embedding_ref = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    __table_args__ = (Index("uq_job_source_ext", "source", "external_id", unique=True),)

class Match(Base):
    __tablename__ = "matches"
    id = Column(String, primary_key=True, default=_uuid)
    candidate_id = Column(String, ForeignKey("candidates.id"), nullable=False)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False)
    score = Column(Float, nullable=False)
    strengths = Column(JSON, default=list)
    gaps = Column(JSON, default=list)
    evidence = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    candidate_rel = relationship("Candidate")
    job_rel = relationship("Job")

class Contact(Base):
    __tablename__ = "contacts"
    id = Column(String, primary_key=True, default=_uuid)
    company = Column(String)
    name = Column(String)
    role = Column(String)
    channel = Column(String)
    email = Column(String)
    linkedin_handle = Column(String)
    source = Column(String)
    consent_basis = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Outreach(Base):
    __tablename__ = "outreach"
    id = Column(String, primary_key=True, default=_uuid)
    match_id = Column(String, ForeignKey("matches.id"), nullable=False)
    contact_id = Column(String, ForeignKey("contacts.id"), nullable=False)
    channel = Column(String, nullable=False)
    subject = Column(String)
    body = Column(Text, nullable=False)
    status = Column(String, default="draft")
    sent_at = Column(DateTime)
    thread_ref = Column(String)
    critique_log = Column(JSON, default=list)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    match_rel = relationship("Match")
    contact_rel = relationship("Contact")

class Event(Base):
    __tablename__ = "events"
    id = Column(String, primary_key=True, default=_uuid)
    outreach_id = Column(String, ForeignKey("outreach.id"))
    type = Column(String, nullable=False)
    payload = Column(JSON, default=dict)
    ts = Column(DateTime, default=lambda: datetime.now(timezone.utc))