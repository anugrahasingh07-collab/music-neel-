"""Library folder scanner — metadata extraction via mutagen."""

import os
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Album, Artist, LibraryFolder, Track, User
from app.schemas.schemas import LibraryFolderAdd, LibraryFolderOut, LibraryScanResult

router = APIRouter()

SUPPORTED_FORMATS = {".mp3", ".flac", ".wav", ".ogg", ".m4a", ".aac", ".opus"}


@router.get("/folders", response_model=List[LibraryFolderOut])
async def list_folders(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(LibraryFolder).where(LibraryFolder.is_active == True))  # noqa: E712
    return result.scalars().all()


@router.post("/folders", response_model=LibraryFolderOut, status_code=201)
async def add_folder(
    payload: LibraryFolderAdd,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if not os.path.isdir(payload.path):
        raise HTTPException(status_code=400, detail="Path does not exist or is not a directory")

    existing = await db.execute(select(LibraryFolder).where(LibraryFolder.path == payload.path))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Folder already in library")

    folder = LibraryFolder(path=payload.path)
    db.add(folder)
    await db.flush()
    return folder


@router.post("/folders/{folder_id}/scan", response_model=LibraryScanResult)
async def scan_folder(
    folder_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(LibraryFolder).where(LibraryFolder.id == folder_id))
    folder = result.scalar_one_or_none()
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    scan_result = await _scan_directory(folder.path, db)

    from datetime import datetime
    folder.last_scanned_at = datetime.utcnow()
    folder.track_count = scan_result.tracks_added + scan_result.tracks_updated

    return scan_result


@router.delete("/folders/{folder_id}", status_code=204)
async def remove_folder(
    folder_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(LibraryFolder).where(LibraryFolder.id == folder_id))
    folder = result.scalar_one_or_none()
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    folder.is_active = False


async def _scan_directory(folder_path: str, db: AsyncSession) -> LibraryScanResult:
    """Walk directory tree and import/update audio files."""
    tracks_found = 0
    tracks_added = 0
    tracks_updated = 0
    errors: List[str] = []

    for root, _, files in os.walk(folder_path):
        for filename in files:
            ext = Path(filename).suffix.lower()
            if ext not in SUPPORTED_FORMATS:
                continue

            file_path = os.path.join(root, filename)
            tracks_found += 1

            try:
                meta = _extract_metadata(file_path)
                existing = await db.execute(select(Track).where(Track.file_path == file_path))
                track = existing.scalar_one_or_none()

                # Resolve or create artist
                artist_id = None
                if meta.get("artist"):
                    ar = await db.execute(select(Artist).where(Artist.name == meta["artist"]))
                    artist = ar.scalar_one_or_none()
                    if not artist:
                        artist = Artist(name=meta["artist"])
                        db.add(artist)
                        await db.flush()
                    artist_id = artist.id

                # Resolve or create album
                album_id = None
                if meta.get("album"):
                    al = await db.execute(
                        select(Album).where(Album.title == meta["album"], Album.artist_id == artist_id)
                    )
                    album = al.scalar_one_or_none()
                    if not album:
                        album = Album(
                            title=meta["album"],
                            artist_id=artist_id,
                            year=meta.get("year"),
                            genre=meta.get("genre"),
                        )
                        db.add(album)
                        await db.flush()
                    album_id = album.id

                if track:
                    # Update metadata
                    track.title = meta.get("title") or track.title
                    track.artist_id = artist_id or track.artist_id
                    track.album_id = album_id or track.album_id
                    track.duration_ms = meta.get("duration_ms") or track.duration_ms
                    track.bitrate_kbps = meta.get("bitrate_kbps") or track.bitrate_kbps
                    track.genre = meta.get("genre") or track.genre
                    tracks_updated += 1
                else:
                    track = Track(
                        title=meta.get("title") or Path(filename).stem,
                        artist_id=artist_id,
                        album_id=album_id,
                        track_number=meta.get("track_number"),
                        duration_ms=meta.get("duration_ms"),
                        file_path=file_path,
                        file_format=ext.lstrip("."),
                        file_size_bytes=os.path.getsize(file_path),
                        bitrate_kbps=meta.get("bitrate_kbps"),
                        sample_rate_hz=meta.get("sample_rate_hz"),
                        genre=meta.get("genre"),
                        year=meta.get("year"),
                    )
                    db.add(track)
                    tracks_added += 1

            except Exception as e:
                errors.append(f"{file_path}: {str(e)}")

    await db.flush()
    return LibraryScanResult(
        folder_path=folder_path,
        tracks_found=tracks_found,
        tracks_added=tracks_added,
        tracks_updated=tracks_updated,
        errors=errors[:50],  # cap error list
    )


def _extract_metadata(file_path: str) -> dict:
    """Use mutagen to read audio tags."""
    try:
        from mutagen import File as MutagenFile
        from mutagen.id3 import ID3NoHeaderError

        audio = MutagenFile(file_path, easy=True)
        if not audio:
            return {}

        def _tag(key: str) -> str | None:
            val = audio.get(key)
            if val:
                return str(val[0]) if isinstance(val, list) else str(val)
            return None

        track_num = None
        raw_tn = _tag("tracknumber")
        if raw_tn:
            track_num = int(raw_tn.split("/")[0]) if "/" in raw_tn else int(raw_tn)

        year = None
        raw_year = _tag("date") or _tag("year")
        if raw_year:
            try:
                year = int(raw_year[:4])
            except ValueError:
                pass

        duration_ms = None
        bitrate_kbps = None
        sample_rate_hz = None
        if hasattr(audio, "info") and audio.info:
            info = audio.info
            if hasattr(info, "length"):
                duration_ms = int(info.length * 1000)
            if hasattr(info, "bitrate"):
                bitrate_kbps = info.bitrate // 1000
            if hasattr(info, "sample_rate"):
                sample_rate_hz = info.sample_rate

        return {
            "title": _tag("title"),
            "artist": _tag("artist") or _tag("albumartist"),
            "album": _tag("album"),
            "genre": _tag("genre"),
            "track_number": track_num,
            "year": year,
            "duration_ms": duration_ms,
            "bitrate_kbps": bitrate_kbps,
            "sample_rate_hz": sample_rate_hz,
        }
    except Exception:
        return {}
