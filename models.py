"""SQLAlchemy ORM models — full music ecosystem schema."""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.utcnow()


# ─────────────────────────────────────────────────────────────────────────────
# User
# ─────────────────────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(256), unique=True, nullable=True)
    hashed_password: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_now, onupdate=_now)

    # ListenBrainz OAuth
    lb_user_token: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    lb_username: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    lb_connected: Mapped[bool] = mapped_column(Boolean, default=False)

    playlists: Mapped[List["Playlist"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    scrobbles: Mapped[List["Scrobble"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    recommendations: Mapped[List["Recommendation"]] = relationship(back_populates="user", cascade="all, delete-orphan")


# ─────────────────────────────────────────────────────────────────────────────
# Music Library
# ─────────────────────────────────────────────────────────────────────────────

class Artist(Base):
    __tablename__ = "artists"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(512), nullable=False)
    sort_name: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    musicbrainz_id: Mapped[Optional[str]] = mapped_column(String(36), unique=True, nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)

    albums: Mapped[List["Album"]] = relationship(back_populates="artist", cascade="all, delete-orphan")
    tracks: Mapped[List["Track"]] = relationship(back_populates="artist")


class Album(Base):
    __tablename__ = "albums"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    artist_id: Mapped[Optional[str]] = mapped_column(ForeignKey("artists.id"), nullable=True)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    genre: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    musicbrainz_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    artwork_path: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    artwork_url: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    total_tracks: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)

    artist: Mapped[Optional["Artist"]] = relationship(back_populates="albums")
    tracks: Mapped[List["Track"]] = relationship(back_populates="album", cascade="all, delete-orphan")


class Track(Base):
    __tablename__ = "tracks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    artist_id: Mapped[Optional[str]] = mapped_column(ForeignKey("artists.id"), nullable=True)
    album_id: Mapped[Optional[str]] = mapped_column(ForeignKey("albums.id"), nullable=True)
    track_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    disc_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    file_path: Mapped[Optional[str]] = mapped_column(String(4096), nullable=True)
    file_format: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)  # mp3, flac, wav, ogg, m4a, aac
    file_size_bytes: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    bitrate_kbps: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sample_rate_hz: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    genre: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    lyrics: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    lyrics_lrc: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    musicbrainz_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    play_count: Mapped[int] = mapped_column(Integer, default=0)
    last_played_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_loved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_now, onupdate=_now)

    artist: Mapped[Optional["Artist"]] = relationship(back_populates="tracks")
    album: Mapped[Optional["Album"]] = relationship(back_populates="tracks")
    scrobbles: Mapped[List["Scrobble"]] = relationship(back_populates="track")
    playlist_tracks: Mapped[List["PlaylistTrack"]] = relationship(back_populates="track")


# ─────────────────────────────────────────────────────────────────────────────
# Playlists
# ─────────────────────────────────────────────────────────────────────────────

class Playlist(Base):
    __tablename__ = "playlists"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    artwork_path: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    is_smart: Mapped[bool] = mapped_column(Boolean, default=False)
    smart_rule_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=_now, onupdate=_now)

    user: Mapped["User"] = relationship(back_populates="playlists")
    playlist_tracks: Mapped[List["PlaylistTrack"]] = relationship(
        back_populates="playlist", cascade="all, delete-orphan", order_by="PlaylistTrack.position"
    )


class PlaylistTrack(Base):
    __tablename__ = "playlist_tracks"
    __table_args__ = (UniqueConstraint("playlist_id", "track_id", name="uq_playlist_track"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    playlist_id: Mapped[str] = mapped_column(ForeignKey("playlists.id"), nullable=False)
    track_id: Mapped[str] = mapped_column(ForeignKey("tracks.id"), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    added_at: Mapped[datetime] = mapped_column(DateTime, default=_now)

    playlist: Mapped["Playlist"] = relationship(back_populates="playlist_tracks")
    track: Mapped["Track"] = relationship(back_populates="playlist_tracks")


# ─────────────────────────────────────────────────────────────────────────────
# Scrobbles / Play History
# ─────────────────────────────────────────────────────────────────────────────

class Scrobble(Base):
    __tablename__ = "scrobbles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    track_id: Mapped[str] = mapped_column(ForeignKey("tracks.id"), nullable=False)
    listened_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=_now)
    submitted_to_lb: Mapped[bool] = mapped_column(Boolean, default=False)
    lb_submission_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    user: Mapped["User"] = relationship(back_populates="scrobbles")
    track: Mapped["Track"] = relationship(back_populates="scrobbles")


# ─────────────────────────────────────────────────────────────────────────────
# Recommendations
# ─────────────────────────────────────────────────────────────────────────────

class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    track_title: Mapped[str] = mapped_column(String(512), nullable=False)
    artist_name: Mapped[str] = mapped_column(String(512), nullable=False)
    album_name: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    genre: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    music_video_url: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    musicbrainz_recording_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    source: Mapped[str] = mapped_column(String(64), default="listenbrainz")  # listenbrainz | local
    is_dismissed: Mapped[bool] = mapped_column(Boolean, default=False)
    date_added: Mapped[datetime] = mapped_column(DateTime, default=_now)

    user: Mapped["User"] = relationship(back_populates="recommendations")


# ─────────────────────────────────────────────────────────────────────────────
# Library Folders (for scanning)
# ─────────────────────────────────────────────────────────────────────────────

class LibraryFolder(Base):
    __tablename__ = "library_folders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    path: Mapped[str] = mapped_column(String(4096), unique=True, nullable=False)
    last_scanned_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    track_count: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


# ─────────────────────────────────────────────────────────────────────────────
# Equalizer Presets
# ─────────────────────────────────────────────────────────────────────────────

class EqualizerPreset(Base):
    __tablename__ = "equalizer_presets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    # 10 bands as JSON: [32, 64, 125, 250, 500, 1k, 2k, 4k, 8k, 16k] Hz gain values (-12 to +12 dB)
    bands_json: Mapped[str] = mapped_column(Text, nullable=False, default="[0,0,0,0,0,0,0,0,0,0]")
    preamp_db: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)
