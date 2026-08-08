from __future__ import annotations
import httpx
from app.core.retry import http_retry

@http_retry()
async def search_local_companies(query: str = "AI startup Leipzig") -> list[dict]:
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get("https://nominatim.openstreetmap.org/search", params={"q": query, "format": "json", "limit": 10}, headers={"User-Agent": "ReferralForge/1.0"})
        r.raise_for_status()
        return [{"name": x.get("display_name"), "lat": x.get("lat"), "lon": x.get("lon")} for x in r.json()]