"""Artists endpoint."""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Artist, User
from app.schemas.schemas import ArtistOut

router = APIRouter()

@router.get("", response_model=List[ArtistOut])
async def list_artists(
    skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user),
):
    q = select(Artist)
    if search:
        q = q.where(Artist.name.ilike(f"%{search}%"))
    result = await db.execute(q.offset(skip).limit(limit))
    return result.scalars().all()
