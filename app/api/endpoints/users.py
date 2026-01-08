import jwt

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import HTTPException, Depends, APIRouter, Response, Cookie
from fastapi.security import HTTPBasicCredentials

from app.api.models.user import UserCreate, UserOut
from app.db.database import get_db
from app.db.models import User
from app.core.security import (
    hash_password,
    verify_password,
    security,
    create_access_token,
    create_refresh_token,
    refresh_access_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where((User.login == user.login) | (User.email == user.email))
    )
    existing_user = result.scalars().first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Such user already exist")

    hashed_password = hash_password(user.password)

    user_obj = User(
        login=user.login,
        password=hashed_password,
        email=user.email,
    )

    db.add(user_obj)
    await db.commit()
    await db.refresh(user_obj)

    return {"message": f"User {user.login} registered!"}


@router.get("/login")
async def login(
    credentials: HTTPBasicCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.login == credentials.username))

    existing_user = result.scalars().first()

    if not existing_user:
        raise HTTPException(status_code=404, detail="No such user")

    if not verify_password(credentials.password, existing_user.password):
        raise HTTPException(
            status_code=401,
            detail="Wrong password",
            headers={"WWW-Authenticate": "Basic"},
        )

    access_token = create_access_token(existing_user.id)
    refresh_token = create_refresh_token(existing_user.id)

    message = f'{{"message": "Welcome back {credentials.username}!"}}'
    response = Response(content=message, media_type="application/json")

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=15 * 60,
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=60 * 60,
    )

    return response


@router.post("/refresh")
async def refresh(refresh_token: str | None = Cookie(default=None)):
    new_access = refresh_access_token(refresh_token)
    response = Response(
        content='{"message":"refreshed"}', media_type="application/json"
    )
    response.set_cookie(
        key="access_token", value=new_access, httponly=True, samesite="lax"
    )
    return response


@router.get("/myprofile")
async def get_my_info(current_user=Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)
