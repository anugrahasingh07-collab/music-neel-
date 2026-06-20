"""Pydantic v2 schemas for all API endpoints."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ── Shared base ───────────────────────────────────────────────────────────────

class OrmBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ── Auth ──────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    email: Optional[EmailStr] = None
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(OrmBase):
    id: str
    username: str
    email: Optional[str]
    lb_username: Optional[str]
    lb_connected: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ListenBrainzConnectRequest(BaseModel):
    user_token: str


# ── Artist ───────────────────────────────────────────────────────────────────

class ArtistOut(OrmBase):
    id: str
    name: str
    sort_name: Optional[str]
    musicbrainz_id: Optional[str]
    image_url: Optional[str]


# ── Album ────────────────────────────────────────────────────────────────────

class AlbumOut(OrmBase):
    id: str
    title: str
    artist_id: Optional[str]
    year: Optional[int]
    genre: Optional[str]
    artwork_url: Optional[str]
    total_tracks: Optional[int]
    artist: Optional[ArtistOut]


# ── Track ────────────────────────────────────────────────────────────────────

class TrackOut(OrmBase):
    id: str
    title: str
    artist_id: Optional[str]
    album_id: Optional[str]
    track_number: Optional[int]
    duration_ms: Optional[int]
    file_format: Optional[str]
    bitrate_kbps: Optional[int]
    genre: Optional[str]
    year: Optional[int]
    play_count: int
    is_loved: bool
    artist: Optional[ArtistOut]
    album: Optional[AlbumOut]


class TrackUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[str] = None
    year: Optional[int] = None
    track_number: Optional[int] = None
    lyrics: Optional[str] = None
    is_loved: Optional[bool] = None


# ── Playlist ─────────────────────────────────────────────────────────────────

class PlaylistCreate(BaseModel):
    name: str = Field(min_length=1, max_length=256)
    description: Optional[str] = None


class PlaylistOut(OrmBase):
    id: str
    name: str
    description: Optional[str]
    created_at: datetime
    track_count: int = 0


class PlaylistAddTrack(BaseModel):
    track_id: str
    position: Optional[int] = None


# ── Scrobble ─────────────────────────────────────────────────────────────────

class ScrobbleCreate(BaseModel):
    track_id: str
    listened_at: Optional[datetime] = None


class ScrobbleOut(OrmBase):
    id: str
    track_id: str
    listened_at: datetime
    submitted_to_lb: bool


# ── Recommendation ───────────────────────────────────────────────────────────

class RecommendationOut(OrmBase):
    id: str
    track_title: str
    artist_name: str
    album_name: Optional[str]
    genre: Optional[str]
    score: float
    music_video_url: Optional[str]
    source: str
    date_added: datetime


# ── Library ──────────────────────────────────────────────────────────────────

class LibraryFolderAdd(BaseModel):
    path: str


class LibraryFolderOut(OrmBase):
    id: str
    path: str
    last_scanned_at: Optional[datetime]
    track_count: int
    is_active: bool


class LibraryScanResult(BaseModel):
    folder_path: str
    tracks_found: int
    tracks_added: int
    tracks_updated: int
    errors: List[str] = []


# ── Statistics ───────────────────────────────────────────────────────────────

class TopItem(BaseModel):
    name: str
    count: int
    artwork_url: Optional[str] = None


class UserStats(BaseModel):
    total_plays: int
    total_tracks: int
    total_albums: int
    total_artists: int
    total_listening_time_ms: int
    top_artists: List[TopItem]
    top_albums: List[TopItem]
    top_tracks: List[TopItem]


# ── Equalizer ────────────────────────────────────────────────────────────────

class EqualizerPresetOut(OrmBase):
    id: str
    name: str
    is_default: bool
    bands_json: str
    preamp_db: float


class EqualizerPresetCreate(BaseModel):
    name: str
    bands_json: str = "[0,0,0,0,0,0,0,0,0,0]"
    preamp_db: float = 0.0
