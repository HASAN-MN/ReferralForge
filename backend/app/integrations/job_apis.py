from __future__ import annotations
import httpx, logging
from datetime import datetime
from app.config import settings
from app.core.retry import http_retry

logger = logging.getLogger("referralforge")

GERMAN_LOCATIONS = {"germany", "deutschland", " de ", ".de", " de", "berlin", "munich", "münchen", "hamburg", "frankfurt", "stuttgart", "cologne", "köln", "düsseldorf", "leipzig", "bremen", "dresden", "hanover", "hannover", "nuremberg", "nürnberg", "bonn", "münster", "karlsruhe", "mannheim", "augsburg", "wiesbaden", "freiburg", "lübeck", "erfurt", "mainz", "rostock", "kassel", "heidelberg", "darmstadt", "paderborn", "regensburg", "ingolstadt", "würzburg", "ulm", "göttingen", "trier", "jena", "erlangen", "hildesheim"}

class RawJob(dict): pass

# Dynamic fetchers that accept search queries from the CV
@http_retry()
async def fetch_arbeitnow(search_queries: list[str]) -> list[RawJob]:
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(settings.ARBEITNOW_API_URL, params={"page": 1})
        r.raise_for_status()
        data = r.json()
    jobs = []
    for j in data.get("data", []):
        tags = j.get("tags") or []
        blob = " ".join([j.get("title", ""), " ".join(tags), j.get("description", "")]).lower()
        
        # DYNAMIC FILTER: Check if ANY of the user's target roles or skills match the job
        query_match = any(q.lower() in blob for q in search_queries if len(q) > 3)
        if not query_match: continue
            
        loc = (j.get("location") or "").lower()
        is_german = any(city in loc for city in GERMAN_LOCATIONS)
        remote_ok = j.get("remote", False) or is_german or "europe" in loc or "eu" in loc or "remote" in loc
        if not remote_ok: continue
        
        jobs.append(RawJob(source="arbeitnow", external_id=str(j.get("id")), title=j.get("title", ""), company=j.get("company_name"), location=j.get("location"), url=j.get("url"), description=(j.get("description") or "")[:8000], tech_tags=tags, english_required=True, posted_at=datetime.utcfromtimestamp(j["created_at"]) if j.get("created_at") else None))
    return jobs

@http_retry()
async def fetch_remotive(search_queries: list[str]) -> list[RawJob]:
    async with httpx.AsyncClient(timeout=30) as client:
        # Use the first query for the API search param
        search_term = search_queries[0] if search_queries else "software"
        r = await client.get(settings.REMOTIVE_API_URL, params={"category": "software-dev", "search": search_term})
        r.raise_for_status()
        data = r.json()
    jobs = []
    for j in data.get("jobs", []):
        blob = " ".join([j.get("title", ""), j.get("description", "")]).lower()
        query_match = any(q.lower() in blob for q in search_queries if len(q) > 3)
        if not query_match: continue
        
        loc = (j.get("candidate_required_location") or "").lower()
        is_german = any(city in loc for city in GERMAN_LOCATIONS)
        remote_ok = "germany" in loc or "europe" in loc or "eu" in loc or "remote" in loc or is_german
        if not remote_ok: continue
        
        jobs.append(RawJob(source="remotive", external_id=str(j.get("id")), title=j.get("title", ""), company=j.get("company_name"), location=j.get("candidate_required_location"), url=j.get("url"), description=(j.get("description") or "")[:8000], tech_tags=j.get("tags") or [], english_required=True, posted_at=datetime.fromisoformat(j["publication_date"].replace("Z", "+00:00")) if j.get("publication_date") else None))
    return jobs

async def fetch_all(search_queries: list[str]) -> list[RawJob]:
    """Fetch jobs dynamically based on the candidate's extracted roles and skills."""
    # Fallback if no queries extracted
    if not search_queries: search_queries = ["Manager", "Engineer", "Specialist"]
    
    sources = [
        lambda: fetch_arbeitnow(search_queries), 
        lambda: fetch_remotive(search_queries)
    ]
    results = []
    for fn in sources:
        try:
            jobs = await fn()
            results.extend(jobs)
            logger.info(f"Fetched {len(jobs)} jobs using queries: {search_queries}")
        except Exception as e:
            logger.warning(f"job source failed: {str(e)}")
    return results