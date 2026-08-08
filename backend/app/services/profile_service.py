from __future__ import annotations
import re
import pdfplumber
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Candidate
from app.db.vectors import vector_store
from app.schemas.profile import CandidateProfile

# Keep your existing SKILL_KEYWORDS list here...
SKILL_KEYWORDS = [
    "LangGraph", "LangChain", "FastAPI", "FAISS", "RAG", "PyTorch", "TensorFlow",
    "AWS", "Docker", "Kubernetes", "PostgreSQL", "MongoDB", "scikit-learn",
    "OpenAI", "Gemini", "Ollama", "NLP", "MLOps", "CI/CD", "pytest",
    "Project Management", "HR", "Human Resources", "Agile", "Scrum", "Jira",
    "Sales", "Marketing", "Finance", "Accounting", "Customer Success"
]

def extract_text_from_pdf(path: str) -> str:
    with pdfplumber.open(path) as pdf:
        return "\n".join(p.extract_text() or "" for p in pdf.pages)

def parse_profile(text: str) -> CandidateProfile:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    name = lines[0] if lines else "Unknown"
    headline = lines[1] if len(lines) > 1 else ""
    
    # DYNAMIC ROLE EXTRACTION: Split headline by | or , to get target roles
    target_roles = []
    if "|" in headline:
        target_roles = [r.strip() for r in headline.split("|") if r.strip()]
    elif "," in headline:
        target_roles = [r.strip() for r in headline.split(",") if r.strip()]
    else:
        target_roles = [headline] if headline else []

    summary = ""
    if "PROFESSIONAL SUMMARY" in text:
        m = re.search(r"PROFESSIONAL SUMMARY\s*(.*?)\s*(?:SKILLS|TECHNOLOGIES|WORK EXPERIENCE)", text, re.DOTALL | re.IGNORECASE)
        if m: summary = m.group(1).strip()
        
    found = [s for s in SKILL_KEYWORDS if s.lower() in text.lower()]
    loc = None
    m = re.search(r"([A-Z][a-z]+,\s*(?:Germany|Pakistan|Austria|Switzerland|USA|UK|Remote))", text)
    if m: loc = m.group(1)
    
    return CandidateProfile(
        name=name, headline=headline, summary=summary, 
        skills=found, location=loc, 
        # Note: We need to pass target_roles through. For now, we'll handle it in import_cv
    )

# We will modify the import function to handle roles directly
async def import_cv(db: AsyncSession, pdf_path: str) -> Candidate:
    text = extract_text_from_pdf(pdf_path)
    profile = parse_profile(text)
    
    # Extract roles again here for DB saving
    headline = profile.headline
    target_roles = []
    if "|" in headline: target_roles = [r.strip() for r in headline.split("|") if r.strip()]
    elif "," in headline: target_roles = [r.strip() for r in headline.split(",") if r.strip()]
    else: target_roles = [headline] if headline else []

    stmt = select(Candidate).limit(1)
    result = await db.execute(stmt)
    candidate = result.scalar_one_or_none()
    
    if not candidate:
        candidate = Candidate(
            name=profile.name, headline=profile.headline, summary=profile.summary,
            skills=profile.skills, target_roles=target_roles, location=profile.location or "Remote"
        )
        db.add(candidate)
        await db.flush()
    else:
        candidate.name, candidate.headline, candidate.summary = profile.name, profile.headline, profile.summary
        candidate.skills, candidate.target_roles = profile.skills, target_roles

    embed_text = f"{candidate.name}. {candidate.headline}. {candidate.summary}. Skills: {', '.join(candidate.skills)}. Roles: {', '.join(target_roles)}"
    vector_store.upsert(id=candidate.id, kind="candidate", text=embed_text)
    candidate.embedding_ref = candidate.id
    await db.commit()
    return candidate