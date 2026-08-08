from datetime import datetime
from pydantic import BaseModel
class JobOut(BaseModel):
    id: str; source: str; external_id: str; title: str; company: str | None; location: str | None; url: str | None; tech_tags: list[str]; english_required: bool; posted_at: datetime | None
class SyncResponse(BaseModel):
    added: int; skipped_duplicates: int; sources: list[str]