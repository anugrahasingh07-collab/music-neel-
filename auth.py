"""Authentication endpoints — local + ListenBrainz OAuth."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.db.models import User
from app.schemas.schemas import ListenBrainzConnectRequest, Token, UserCreate, UserLogin, UserOut

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == payload.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    await db.flush()
    return user


@router.post("/login", response_model=Token)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == payload.username))
    user: User | None = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password or ""):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.id})
    return Token(access_token=token)


@router.post("/listenbrainz/connect", response_model=UserOut)
async def connect_listenbrainz(
    payload: ListenBrainzConnectRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Connect a ListenBrainz user token to the local account."""
    import httpx

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://api.listenbrainz.org/1/validate-token",
            headers={"Authorization": f"Token {payload.user_token}"},
        )

    if resp.status_code != 200 or not resp.json().get("valid"):
        raise HTTPException(status_code=400, detail="Invalid ListenBrainz token")

    lb_data = resp.json()
    result = await db.execute(select(User).where(User.id == current_user.id))
    user = result.scalar_one()
    user.lb_user_token = payload.user_token
    user.lb_username = lb_data.get("user_name")
    user.lb_connected = True
    return user


@router.delete("/listenbrainz/disconnect", response_model=UserOut)
async def disconnect_listenbrainz(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == current_user.id))
    user = result.scalar_one()
    user.lb_user_token = None
    user.lb_username = None
    user.lb_connected = False
    return user


@router.get("/me", response_model=UserOut)
async def me(current_user: User = Depends(get_current_user)):
    return current_user
