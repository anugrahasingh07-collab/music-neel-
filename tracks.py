"""Track CRUD endpoints."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Track, User
from app.schemas.schemas import TrackOut, TrackUpdate

router = APIRouter()


@router.get("", response_model=List[TrackOut])
async def list_tracks(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: Optional[str] = Query(None),
    artist_id: Optional[str] = None,
    album_id: Optional[str] = None,
    genre: Optional[str] = None,
    loved: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = select(Track).options(selectinload(Track.artist), selectinload(Track.album))

    if search:
        q = q.where(Track.title.ilike(f"%{search}%"))
    if artist_id:
        q = q.where(Track.artist_id == artist_id)
    if album_id:
        q = q.where(Track.album_id == album_id)
    if genre:
        q = q.where(Track.genre == genre)
    if loved is not None:
        q = q.where(Track.is_loved == loved)

    q = q.offset(skip).limit(limit)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/{track_id}", response_model=TrackOut)
async def get_track(
    track_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Track)
        .options(selectinload(Track.artist), selectinload(Track.album))
        .where(Track.id == track_id)
    )
    track = result.scalar_one_or_none()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    return track


@router.patch("/{track_id}", response_model=TrackOut)
async def update_track(
    track_id: str,
    payload: TrackUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Track).where(Track.id == track_id))
    track = result.scalar_one_or_none()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(track, field, value)
    return track


@router.delete("/{track_id}", status_code=204)
async def delete_track(
    track_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Track).where(Track.id == track_id))
    track = result.scalar_one_or_none()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    await db.delete(track)


@router.post("/{track_id}/play", status_code=204)
async def record_play(
    track_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Increment play count (call after 50% or 4 min of track)."""
    result = await db.execute(select(Track).where(Track.id == track_id))
    track = result.scalar_one_or_none()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    from datetime import datetime
    track.play_count += 1
    track.last_played_at = datetime.utcnow()


@router.get("/{track_id}/lyrics")
async def get_lyrics(
    track_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Track).where(Track.id == track_id))
    track = result.scalar_one_or_none()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    return {"lyrics": track.lyrics, "lyrics_lrc": track.lyrics_lrc}
