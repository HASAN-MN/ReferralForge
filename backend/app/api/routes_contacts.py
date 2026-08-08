from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.deps import get_db
from app.db.models import Contact
from app.schemas.contact import ContactCreate, ContactOut

router = APIRouter()

@router.post("", response_model=ContactOut)
async def create(c: ContactCreate, db: AsyncSession = Depends(get_db)):
    contact = Contact(**c.model_dump())
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return ContactOut(**{k: getattr(contact, k) for k in ContactOut.model_fields})

@router.get("", response_model=list[ContactOut])
async def list_contacts(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Contact))).scalars().all()
    return [ContactOut(**{k: getattr(c, k) for k in ContactOut.model_fields}) for c in rows]

@router.delete("/{contact_id}")
async def delete(contact_id: str, db: AsyncSession = Depends(get_db)):
    c = (await db.execute(select(Contact).where(Contact.id == contact_id))).scalar_one_or_none()
    if c:
        await db.delete(c)
        await db.commit()
    return {"deleted": bool(c)}