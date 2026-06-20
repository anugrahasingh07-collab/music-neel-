"""Playlists endpoint."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Playlist, PlaylistTrack, User
from app.schemas.schemas import PlaylistCreate, PlaylistOut, PlaylistAddTrack

router = APIRouter()

@router.get("", response_model=List[PlaylistOut])
async def list_playlists(
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user),
):
    q = select(Playlist).where(Playlist.user_id == current_user.id)
    result = await db.execute(q)
    playlists = result.scalars().all()
    out = []
    for p in playlists:
        count_r = await db.execute(select(func.count(PlaylistTrack.id)).where(PlaylistTrack.playlist_id == p.id))
        count = count_r.scalar() or 0
        po = PlaylistOut.model_validate(p)
        po.track_count = count
        out.append(po)
    return out

@router.post("", response_model=PlaylistOut, status_code=201)
async def create_playlist(
    payload: PlaylistCreate,
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user),
):
    pl = Playlist(name=payload.name, description=payload.description, user_id=current_user.id)
    db.add(pl)
    await db.flush()
    po = PlaylistOut.model_validate(pl)
    po.track_count = 0
    return po

@router.post("/{playlist_id}/tracks", status_code=204)
async def add_track_to_playlist(
    playlist_id: str, payload: PlaylistAddTrack,
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user),
):
    r = await db.execute(select(Playlist).where(Playlist.id == playlist_id, Playlist.user_id == current_user.id))
    if not r.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Playlist not found")
    count_r = await db.execute(select(func.count(PlaylistTrack.id)).where(PlaylistTrack.playlist_id == playlist_id))
    position = payload.position if payload.position is not None else (count_r.scalar() or 0)
    pt = PlaylistTrack(playlist_id=playlist_id, track_id=payload.track_id, position=position)
    db.add(pt)

@router.delete("/{playlist_id}", status_code=204)
async def delete_playlist(
    playlist_id: str,
    db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user),
):
    r = await db.execute(select(Playlist).where(Playlist.id == playlist_id, Playlist.user_id == current_user.id))
    pl = r.scalar_one_or_none()
    if not pl:
        raise HTTPException(status_code=404, detail="Playlist not found")
    await db.delete(pl)
