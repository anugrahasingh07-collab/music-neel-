"""Recommendation engine — ListenBrainz + local fallback."""

from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Recommendation, User
from app.schemas.schemas import RecommendationOut

router = APIRouter()


@router.get("", response_model=List[RecommendationOut])
async def get_recommendations(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = (
        select(Recommendation)
        .where(Recommendation.user_id == current_user.id, Recommendation.is_dismissed == False)  # noqa: E712
        .order_by(Recommendation.score.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(q)
    return result.scalars().all()


@router.post("/refresh", status_code=202)
async def refresh_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Fetch fresh recommendations from ListenBrainz."""
    if not current_user.lb_connected or not current_user.lb_username:
        return {"status": "skipped", "reason": "ListenBrainz not connected"}

    added = await _fetch_lb_recommendations(current_user, db)
    return {"status": "ok", "added": added}


@router.post("/{rec_id}/dismiss", status_code=204)
async def dismiss_recommendation(
    rec_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    r = await db.execute(
        select(Recommendation).where(
            Recommendation.id == rec_id,
            Recommendation.user_id == current_user.id,
        )
    )
    rec = r.scalar_one_or_none()
    if rec:
        rec.is_dismissed = True


async def _fetch_lb_recommendations(user: User, db: AsyncSession) -> int:
    """Pull recommendations from ListenBrainz API and upsert into DB."""
    import httpx
    from datetime import datetime

    endpoints = [
        f"https://api.listenbrainz.org/1/cf/recommendation/user/{user.lb_username}/recording",
    ]

    added = 0
    async with httpx.AsyncClient(timeout=30) as client:
        for url in endpoints:
            try:
                resp = await client.get(
                    url,
                    params={"count": 100},
                    headers={"Authorization": f"Token {user.lb_user_token}"},
                )
                if resp.status_code != 200:
                    continue

                data = resp.json()
                recordings = data.get("payload", {}).get("mbids", [])

                for item in recordings:
                    mbid = item.get("recording_mbid")
                    score = float(item.get("score", 0.5))

                    # Fetch metadata from MusicBrainz
                    meta = await _fetch_mb_metadata(mbid, client)
                    if not meta:
                        continue

                    # Check duplicate
                    exists = await db.execute(
                        select(Recommendation).where(
                            Recommendation.user_id == user.id,
                            Recommendation.musicbrainz_recording_id == mbid,
                        )
                    )
                    if exists.scalar_one_or_none():
                        continue

                    rec = Recommendation(
                        user_id=user.id,
                        track_title=meta.get("title", "Unknown"),
                        artist_name=meta.get("artist", "Unknown"),
                        album_name=meta.get("album"),
                        genre=meta.get("genre"),
                        score=score,
                        musicbrainz_recording_id=mbid,
                        source="listenbrainz",
                        date_added=datetime.utcnow(),
                    )
                    db.add(rec)
                    added += 1
            except Exception:
                continue

    if added:
        await db.flush()
    return added


async def _fetch_mb_metadata(mbid: str, client) -> dict:
    try:
        resp = await client.get(
            f"https://musicbrainz.org/ws/2/recording/{mbid}",
            params={"inc": "artists+releases+genres", "fmt": "json"},
            headers={"User-Agent": "OpenMusicBrainz/1.0.0 (https://github.com/your-org/ome)"},
        )
        if resp.status_code != 200:
            return {}
        data = resp.json()
        artist = ""
        if data.get("artist-credit"):
            artist = data["artist-credit"][0].get("artist", {}).get("name", "")
        album = ""
        if data.get("releases"):
            album = data["releases"][0].get("title", "")
        genre = ""
        if data.get("genres"):
            genre = data["genres"][0].get("name", "")
        return {"title": data.get("title", ""), "artist": artist, "album": album, "genre": genre}
    except Exception:
        return {}
