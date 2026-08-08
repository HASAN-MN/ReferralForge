import os, tempfile
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.deps import get_db
from app.services import profile_service
from app.schemas.profile import ProfileImportResponse

router = APIRouter()

@router.post("/import", response_model=ProfileImportResponse)
async def import_cv(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        candidate = await profile_service.import_cv(db, tmp_path)
        return ProfileImportResponse(
            id=candidate.id, name=candidate.name,
            skills=candidate.skills, embedding_stored=True,
        )
    finally:
        os.unlink(tmp_path)