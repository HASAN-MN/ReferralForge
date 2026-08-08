from pydantic import BaseModel
from app.config import settings
class ContactCreate(BaseModel):
    company: str | None = None; name: str | None = None; role: str | None = None; channel: str = "email"; email: str | None = None; linkedin_handle: str | None = None; source: str = "manual"; consent_basis: str = settings.CONSENT_BASIS_DEFAULT
class ContactOut(BaseModel):
    id: str; company: str | None; name: str | None; role: str | None; channel: str; email: str | None; linkedin_handle: str | None; consent_basis: str