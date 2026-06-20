"""Scrobble / play-history endpoints."""

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Scrobble, Track, User
from app.schemas.schemas import ScrobbleCreate, ScrobbleOut

router = APIRouter()


@router.post("", response_model=ScrobbleOut, status_code=201)
async def submit_scrobble(
    payload: ScrobbleCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    scrobble = Scrobble(
        user_id=current_user.id,
        track_id=payload.track_id,
        listened_at=payload.listened_at or datetime.utcnow(),
    )
    db.add(scrobble)
    await db.flush()

    # Update track play count
    r = await db.execute(select(Track).where(Track.id == payload.track_id))
    track = r.scalar_one_or_none()
    if track:
        track.play_count += 1
        track.last_played_at = scrobble.listened_at

    # Async submit to ListenBrainz if connected
    if current_user.lb_connected and current_user.lb_user_token:
        try:
            await _submit_to_listenbrainz(track, scrobble, current_user.lb_user_token)
            scrobble.submitted_to_lb = True
            scrobble.lb_submission_at = datetime.utcnow()
        except Exception:
            pass  # Will retry on next sync

    return scrobble


@router.get("", response_model=List[ScrobbleOut])
async def list_scrobbles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = (
        select(Scrobble)
        .where(Scrobble.user_id == current_user.id)
        .order_by(Scrobble.listened_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(q)
    return result.scalars().all()


@router.post("/sync-pending", status_code=202)
async def sync_pending_scrobbles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retry submitting all un-synced scrobbles to ListenBrainz."""
    if not current_user.lb_connected:
        return {"synced": 0, "message": "ListenBrainz not connected"}

    q = (
        select(Scrobble)
        .options(selectinload(Scrobble.track).selectinload(Track.artist))
        .where(Scrobble.user_id == current_user.id, Scrobble.submitted_to_lb == False)  # noqa: E712
        .limit(200)
    )
    result = await db.execute(q)
    pending = result.scalars().all()
    synced = 0
    for scrobble in pending:
        try:
            await _submit_to_listenbrainz(scrobble.track, scrobble, current_user.lb_user_token)
            scrobble.submitted_to_lb = True
            scrobble.lb_submission_at = datetime.utcnow()
            synced += 1
        except Exception:
            continue
    return {"synced": synced, "total_pending": len(pending)}


async def _submit_to_listenbrainz(track: Track, scrobble: Scrobble, token: str) -> None:
    import httpx

    if not track:
        return

    payload = {
        "listen_type": "single",
        "payload": [
            {
                "listened_at": int(scrobble.listened_at.timestamp()),
                "track_metadata": {
                    "artist_name": track.artist.name if track.artist else "Unknown",
                    "track_name": track.title,
                    "release_name": track.album.title if track.album else None,
                    "additional_info": {
                        "media_player": "OpenMusicBrainz",
                        "submission_client": "OpenMusicBrainz/1.0.0",
                        "duration_ms": track.duration_ms,
                        "tracknumber": track.track_number,
                    },
                },
            }
        ],
    }

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            "https://api.listenbrainz.org/1/submit-listens",
            json=payload,
            headers={"Authorization": f"Token {token}", "Content-Type": "application/json"},
        )
        resp.raise_for_status()
