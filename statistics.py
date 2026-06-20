"""Statistics endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Album, Artist, Scrobble, Track, User
from app.schemas.schemas import TopItem, UserStats

router = APIRouter()


@router.get("", response_model=UserStats)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    total_plays_r = await db.execute(
        select(func.count(Scrobble.id)).where(Scrobble.user_id == current_user.id)
    )
    total_plays = total_plays_r.scalar() or 0

    total_tracks_r = await db.execute(select(func.count(Track.id)))
    total_tracks = total_tracks_r.scalar() or 0

    total_albums_r = await db.execute(select(func.count(Album.id)))
    total_albums = total_albums_r.scalar() or 0

    total_artists_r = await db.execute(select(func.count(Artist.id)))
    total_artists = total_artists_r.scalar() or 0

    # Top artists by scrobble count
    top_artists_q = (
        select(Artist.name, func.count(Scrobble.id).label("cnt"))
        .join(Track, Track.artist_id == Artist.id)
        .join(Scrobble, Scrobble.track_id == Track.id)
        .where(Scrobble.user_id == current_user.id)
        .group_by(Artist.name)
        .order_by(func.count(Scrobble.id).desc())
        .limit(10)
    )
    ta_result = await db.execute(top_artists_q)
    top_artists = [TopItem(name=row[0], count=row[1]) for row in ta_result.all()]

    # Top tracks
    top_tracks_q = (
        select(Track.title, func.count(Scrobble.id).label("cnt"))
        .join(Scrobble, Scrobble.track_id == Track.id)
        .where(Scrobble.user_id == current_user.id)
        .group_by(Track.title)
        .order_by(func.count(Scrobble.id).desc())
        .limit(10)
    )
    tt_result = await db.execute(top_tracks_q)
    top_tracks = [TopItem(name=row[0], count=row[1]) for row in tt_result.all()]

    return UserStats(
        total_plays=total_plays,
        total_tracks=total_tracks,
        total_albums=total_albums,
        total_artists=total_artists,
        total_listening_time_ms=0,
        top_artists=top_artists,
        top_albums=[],
        top_tracks=top_tracks,
    )
