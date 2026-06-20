"""Albums endpoint."""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Album, User
from app.schemas.schemas import AlbumOut

router = APIRouter()

@router.get("", response_model=List[AlbumOut])
async def list_albums(
    skip: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200),
    search: Optional[str] = None, artist_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user),
):
    q = select(Album).options(selectinload(Album.artist))
    if search:
        q = q.where(Album.title.ilike(f"%{search}%"))
    if artist_id:
        q = q.where(Album.artist_id == artist_id)
    result = await db.execute(q.offset(skip).limit(limit))
    return result.scalars().all()
