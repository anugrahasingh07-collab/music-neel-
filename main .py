"""OpenMusicBrainz FastAPI Backend — Main Application"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.api.endpoints import (
    auth,
    tracks,
    albums,
    artists,
    playlists,
    scrobbles,
    recommendations,
    statistics,
    library,
    export,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="OpenMusicBrainz API",
    description="Open-source music player backend with ListenBrainz integration",
    version="1.0.0",
    license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# ── Routers ───────────────────────────────────────────────────────────────────
PREFIX = "/api/v1"

app.include_router(auth.router,            prefix=f"{PREFIX}/auth",            tags=["Auth"])
app.include_router(tracks.router,          prefix=f"{PREFIX}/tracks",          tags=["Tracks"])
app.include_router(albums.router,          prefix=f"{PREFIX}/albums",          tags=["Albums"])
app.include_router(artists.router,         prefix=f"{PREFIX}/artists",         tags=["Artists"])
app.include_router(playlists.router,       prefix=f"{PREFIX}/playlists",       tags=["Playlists"])
app.include_router(scrobbles.router,       prefix=f"{PREFIX}/scrobbles",       tags=["Scrobbles"])
app.include_router(recommendations.router, prefix=f"{PREFIX}/recommendations",  tags=["Recommendations"])
app.include_router(statistics.router,      prefix=f"{PREFIX}/statistics",       tags=["Statistics"])
app.include_router(library.router,         prefix=f"{PREFIX}/library",          tags=["Library"])
app.include_router(export.router,          prefix=f"{PREFIX}/export",           tags=["Export"])


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "version": "1.0.0"}
