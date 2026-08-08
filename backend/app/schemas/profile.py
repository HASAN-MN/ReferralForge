from pydantic import BaseModel, Field
class CandidateProfile(BaseModel):
    id: str | None = None; name: str; headline: str; summary: str; skills: list[str] = Field(default_factory=list); location: str | None = None
class ProfileImportResponse(BaseModel):
    id: str; name: str; skills: list[str]; embedding_stored: bool