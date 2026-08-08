from pydantic import BaseModel
class DraftRequest(BaseModel): match_id: str; contact_id: str
class DraftOut(BaseModel): id: str; channel: str; subject: str | None; body: str; status: str; critique_log: list[dict]
class ApproveRequest(BaseModel): subject: str | None = None; body: str