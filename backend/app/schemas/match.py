from pydantic import BaseModel
class MatchOut(BaseModel):
    id: str; job_id: str; score: float; strengths: list[str]; gaps: list[str]; evidence: str | None; job_title: str; job_company: str | None; job_url: str | None
class RunMatchesResponse(BaseModel):
    evaluated: int; above_threshold: int